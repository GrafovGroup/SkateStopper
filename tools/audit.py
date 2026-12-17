#!/usr/bin/env python3
"""Rebuild the SkateStopper.ca SEO, link, alias and FAQ inventories. No network access."""
import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, deque
from functools import lru_cache
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE, DOCS = ROOT / "site", ROOT / "docs"
ORIGIN = "https://skatestopper.ca"
# URL order in the saved sitemap groups translations by topic.
LISTED = [urlsplit(loc.text).path or "/" for loc in ET.parse(SITE / "sitemap.xml").iterfind(".//{*}loc")]
PRODUCTS = {p.split("/")[-1] for p in LISTED[20:32]}
INDUSTRIES = {p.split("/")[-1] for p in LISTED[32:46]}
REGIONS = {p.split("/")[-1] for p in LISTED[46:68]} | {"nunavut", "northwest-territories"}
PREFERRED = {}
for en, fr in zip(LISTED[20:46:2], LISTED[21:46:2]):
    PREFERRED["/fr" + en] = fr
    PREFERRED[fr[3:]] = en
ALIAS_FIELDS = ("path", "canonical", "section", "lang", "same_title", "same_description",
                "same_main_text", "same_faq", "same_robots", "noindex", "canonical_noindex",
                "inbound_same_language", "clicks")


def compact(text):
    return " ".join(text.split())


def normalized(text):
    return re.sub(r"[^\w-]+", "", text.casefold())


def answer_text(value):
    return normalized(unescape(re.sub(r"</?[A-Za-z][^>]*>", "", value)))


def is_fr(path):
    return path == "/fr" or path.startswith("/fr/")


@lru_cache(maxsize=16384)
def local(url):
    if not url:
        return None
    u = urlsplit(url)
    if not u.netloc or u.hostname in ("skatestopper.ca", "www.skatestopper.ca"):
        if u.scheme in ("", "http", "https"):
            return unquote(u.path).rstrip("/") or "/"
    return None


def section(key, cities):
    if key in ("/", "/about", "/products", "/cities", "/industries", "/contact", "/faq", "/blog"):
        return "Home, hubs and company"
    if key in ("/terms", "/privacy"):
        return "Legal"
    if key.startswith("/blog/"):
        return "Blog articles"
    if key in cities:
        return "City hubs"
    city, slug = key.rsplit("/", 1)
    if slug in REGIONS:
        return "Provinces and territories"
    prefix = "City and " if city in cities else "National "
    if slug in PRODUCTS:
        return prefix + "product"
    if slug in INDUSTRIES:
        return prefix + "industry"
    return "Specialty guides"


def clean(fragment):
    return compact(unescape(re.sub(r"<[^>]*>", "", re.sub(r"</p>|<br/?>", " ", fragment))))


def visible_answers(source):
    """Read the three FAQ layouts in the original HTML, excluding script content."""
    body = re.sub(r"<script[^>]*>.*?</script>", "", source, flags=re.S)
    article = re.search(r'<h2 id="faq">.*?</h2>(.*?)(?:</div>|</article>|<h2)', body, re.S)
    editorial = []
    if article:
        editorial = [(clean(q), clean(a)) for q, a in re.findall(
            r"<p><strong>(.*?)</strong>\s*<br[^>]*>(.*?)</p>", article[1], re.S)]
    panels = []
    for match in re.finditer(
        r'<button[^>]*aria-expanded="(?:false|true)"[^>]*><h3[^>]*>(.*?)</h3>.*?</button>'
        r'<div[^>]*><div[^>]*><div[^>]*>(.*?)</div>', body, re.S
    ):
        panels.append(tuple(clean(part) for part in match.groups()))
    for q, a in re.findall(r"<details[^>]*><summary[^>]*><h3[^>]*>(.*?)</h3>.*?</summary>(.*?)</details>", body, re.S):
        panels.append((clean(q), clean(a)))
    return editorial, panels


def as_list(o):
    return o if isinstance(o, list) else [o]


def entities(data):
    for obj in as_list(data):
        if isinstance(obj, dict):
            if "@graph" in obj:
                yield from entities(obj["@graph"])
            else:
                yield obj


class Page(HTMLParser):
    def __init__(self, path, file):
        super().__init__()
        self.path, self.lang, self.title = path, "", ""
        self.meta, self.alts = {}, {}
        self.canonicals, self.schemas, self.h1, self.images = [], [], [], []
        self.links, self.query_links, self.ids, self.switches = set(), set(), set(), set()
        self.next_redirect = self.next_status = ""
        self.soft_404 = False
        self.main_ids = self.verifications = self.hidden_alt = 0
        self.tel = set()
        self.bad_json = self.h2 = self.forms = self.speakable = 0
        self.mode, self.in_main = None, False
        self.parts, self.body = [], []
        self.anchor = None
        source = file.read_text(encoding="utf-8")
        self.editorial, self.accordion = visible_answers(source)
        self.main_depth = 0
        self.feed(source)
        self.close()
        self.kind = "Next.js redirect" if self.next_redirect else "soft 404" if self.soft_404 else "content"
        self.canonical = " ".join(self.canonicals)
        self.target = local(self.canonical)
        self.canonical_ok = len(self.canonicals) == 1 and self.canonical.rstrip("/") == ORIGIN + path.rstrip("/")
        self.noindex = "noindex" in self.meta.get("robots", "").casefold()
        self.types = Counter(t for s in self.schemas for t in as_list(s.get("@type", [])))
        self.phones = sorted({str(cp["telephone"]) for s in self.schemas
                              for cp in as_list(s.get("contactPoint", [])) if cp.get("telephone")})
        self.org_count = self.types["Organization"]
        self.unique_orgs = len({json.dumps(obj, sort_keys=True) for obj in self.schemas
                                if obj.get("@type") == "Organization"})
        self.posts = [s for s in self.schemas if s.get("@type") in ("Article", "BlogPosting")]
        self.services = [s for s in self.schemas if s.get("@type") == "Service"]
        self.crumbs = [local(it["item"]) for s in self.schemas if s.get("@type") == "BreadcrumbList"
                       for it in s.get("itemListElement", []) if it.get("item")]
        self.crumbs = [c for c in self.crumbs if c]
        body = compact(" ".join(self.body))
        self.text_hash = hashlib.sha256(body.encode()).hexdigest()
        self.words = len(body.split())
        text = normalized(body)
        self.faqs = []
        for schema in self.schemas:
            if schema.get("@type") == "FAQPage":
                for entry in as_list(schema.get("mainEntity", [])):
                    q = entry.get("name", "")
                    a = entry.get("acceptedAnswer", {}).get("text", "")
                    self.faqs.append((q, a, bool(q and answer_text(q) in text), bool(a and answer_text(a) in text)))
        self.selectors = [selector for schema in self.schemas if "speakable" in schema
                          for selector in as_list(schema["speakable"].get("cssSelector", []))]
        self.editorial_matches = [(q, a, answer_text(q) in text, answer_text(a) in text)
                                  for q, a in self.editorial]
        del self.body, self.schemas, self.parts

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
            self.main_ids += int(a["id"] == "main-content")
        if a.get("data-speakable") == "true":
            self.speakable += 1
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "template":
            digest = a.get("data-dgst", "")
            if digest.startswith("NEXT_REDIRECT;"):
                self.next_redirect, self.next_status = digest.split(";")[2:4]
            if digest == "NEXT_HTTP_ERROR_FALLBACK;404":
                self.soft_404 = True
        elif tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            value = a.get("content", "")
            self.verifications += int(name == "google-site-verification" and bool(value))
            if name == "robots" and name in self.meta:
                value = self.meta[name] + " | " + value
            self.meta[name] = value
        elif tag == "link" and a.get("href"):
            if a.get("rel") == "alternate" and a.get("hreflang"):
                self.alts[a["hreflang"].lower()] = a["href"]
            elif a.get("rel") == "canonical":
                self.canonicals.append(a["href"])
        elif tag == "a" and a.get("href"):
            href = a["href"]
            if href.startswith("tel:"):
                self.tel.add(href[4:])
            if not href.startswith("/") or href.startswith("//"):
                href = urljoin(ORIGIN + self.path, href)
            dest = local(href)
            if dest:
                u = urlsplit(href)
                self.links.add((dest, unquote(u.fragment)))
                if u.query:
                    self.query_links.add(dest + "?" + u.query)
            self.anchor = dest
        elif tag == "img":
            src = a.get("src", "")
            if src.startswith("/_next/image?"):
                src = parse_qs(urlsplit(src).query).get("url", [src])[0]
            self.images.append((src, a.get("alt")))
            if a.get("aria-hidden") == "true" and a.get("alt") == "":
                self.hidden_alt += 1
        elif tag == "form":
            self.forms += 1
        elif tag == "main":
            self.main_depth += 1
            self.in_main = True
        elif tag == "h2" and self.in_main:
            self.h2 += 1
        elif tag in ("script", "style", "h1", "title"):
            self.mode = "json" if a.get("type") == "application/ld+json" else tag
            self.parts = []
        elif self.mode == "h1" and (tag == "br" or "block" in a.get("class", "").split()):
            self.parts.append(" ")

    def handle_data(self, data):
        if self.anchor and data.strip() in ("FR", "EN"):
            self.switches.add(self.anchor)
        if self.mode in ("script", "style"):
            return
        if self.mode:
            self.parts.append(data)
        if self.in_main and self.mode != "json":
            self.body.append(data)

    def handle_endtag(self, tag):
        if tag == "main":
            self.main_depth -= 1
            self.in_main = self.main_depth > 0
        elif tag == "a":
            self.anchor = None
        if tag == "script" and self.mode == "json":
            try:
                self.schemas.extend(entities(json.loads("".join(self.parts))))
            except json.JSONDecodeError:
                self.bad_json += 1
        elif self.mode != tag:
            return
        elif tag == "title":
            self.title = compact("".join(self.parts))
        elif tag == "h1":
            self.h1.append(compact("".join(self.parts)))
        self.mode = None
        self.parts = []

    def reciprocal(self, pages):
        en, fr = (local(self.alts.get(key)) for key in ("en-ca", "fr-ca"))
        if en not in pages or fr not in pages or is_fr(en) or not is_fr(fr):
            return False
        return self.path in (en, fr) and all(
            pages[path].alts.get(lang, "").rstrip("/") == ORIGIN + target.rstrip("/")
            for path in (en, fr) for lang, target in (("en-ca", en), ("fr-ca", fr))
        )


def distances(pages, same_language=False):
    """Shortest HTML anchor path from either homepage. Do not infer clicks from metadata."""
    hops = {"/": 0, "/fr": 0}
    queue = deque(hops)
    while queue:
        source = queue.popleft()
        for target, _ in pages[source].links:
            if target in hops or target not in pages:
                continue
            if same_language and is_fr(source) != is_fr(target):
                continue
            hops[target] = hops[source] + 1
            queue.append(target)
    return hops


def write_csv(filename, rows, fields=None):
    with (DOCS / filename).open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields or rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def pair(question, answer):
    return compact(question.replace("**", "")), compact(answer.replace("**", ""))


def answers(p):
    common = dict(path=p.path, lang=p.lang, canonical=p.canonical, canonical_ok=p.canonical_ok,
                  noindex=p.noindex)
    structured = {pair(q, a) for q, a, _, _ in p.faqs}
    headings = {pair(q, a) for q, a in p.editorial}
    dynamic = {pair(q, a) for q, a in p.accordion}
    displayed = dict(p.accordion + p.editorial)

    def row(source, pos, q, a, qm, am):
        key = pair(q, a)
        return dict(**common, source=source, position=pos, question=q, answer=a,
                    question_in_main=qm, answer_in_main=am,
                    different_displayed_answer=displayed.get(q, "") if source == "FAQPage" and
                    key not in dynamic | headings else "",
                    html_pair=key in dynamic or (key in headings and qm and am),
                    accordion_pair=key in dynamic, markdown_in_answer="**" in a)

    for pos, (q, a, qm, am) in enumerate(p.faqs, 1):
        yield row("FAQPage", pos, q, a, qm, am)
    for pos, (q, a, qm, am) in enumerate(p.editorial_matches, 1):
        if pair(q, a) not in structured:
            yield row("Article inline FAQ", pos, q, a, qm, am)
    for pos, (q, a) in enumerate(p.accordion, 1):
        if pair(q, a) not in structured | headings:
            yield row("HTML accordion", pos, q, a, True, True)


def offer_fields(obj):
    offer = obj.get("offers", {})
    seller = offer.get("seller", {})
    return dict(offer_type=offer.get("@type", ""), currency=offer.get("priceCurrency", ""),
                low_price=offer.get("lowPrice", ""), high_price=offer.get("highPrice", ""),
                offer_count=offer.get("offerCount", ""),
                availability=offer.get("availability", ""), seller=seller.get("name", seller.get("@id", "")))


def service_records(p):
    for pos, obj in enumerate(p.services, 1):
        area = obj.get("areaServed", {})
        provider = obj.get("provider", {})
        desc = obj.get("description", "")
        yield dict(path=p.path, lang=p.lang, canonical=p.canonical, canonical_ok=p.canonical_ok,
                   noindex=p.noindex, position=pos, name=obj["name"], description=desc,
                   service_type=obj.get("serviceType", ""), category=obj.get("category", ""),
                   audience=obj.get("audience", {}).get("audienceType", ""),
                   markdown_in_description="**" in desc or "## " in desc,
                   image=obj.get("image", ""), provider=provider.get("name", provider.get("@id", "")),
                   provider_url=provider.get("url", ""), area_type=area.get("@type", ""),
                   area=area.get("name", ""), catalog=obj.get("hasOfferCatalog", {}).get("name", ""),
                   **offer_fields(obj))


def legacy_routes(routes):
    source = next(f.read_text(encoding="utf-8") for f in sorted((SITE / "_next/static/chunks").glob("*.js"))
                  if b"legacySlugFr:" in f.read_bytes())
    slugs = re.findall(r'legacySlug(?:Fr)?:"([^"]+)"', source)
    assert len(slugs) == 12
    for i, slug in enumerate(slugs):
        path = ("/fr/" if i % 2 else "/") + slug
        row = routes[ORIGIN + path]
        location = row["headers"].get("location", "")
        target = LISTED[20 + i]
        yield dict(path=path, status=row["status"], location=location, product_path=target,
                   product_status=routes[ORIGIN + target]["status"], matches=local(location) == target)


def inventory(pages, sitemap, dimensions):
    cities = {p.rsplit("/", 1)[0] for p in pages if p.count("/") == 2
              and not p.startswith(("/fr/", "/blog/"))}
    same_text = {}
    for path, page in pages.items():
        if page.canonical_ok and page.kind == "content":
            same_text.setdefault(page.text_hash, set()).add(path)
    inbound = Counter()
    for page in pages.values():
        inbound.update({t for t, _ in page.links if t != page.path and is_fr(t) == is_fr(page.path)})
    hops, same_hops = distances(pages), distances(pages, True)
    rows, questions, services, aliases = [], [], [], []
    for path, p in pages.items():
        meta = p.meta
        title, desc = p.title, meta.get("description", "")
        img = meta.get("og:image", "")
        og_size = "x".join(meta.get("og:image:" + key, "") for key in ("width", "height")).strip("x")
        switch = local(p.alts.get("en-ca" if is_fr(path) else "fr-ca"))
        group = section(local(p.alts.get("en-ca")) or path, cities)
        targets = {t for t, _ in p.links if t != path}
        missing = sorted(t for t in targets if t not in pages or pages[t].soft_404)
        broken = sorted({t + "#" + f for t, f in p.links if f and t in pages and f not in pages[t].ids})
        indirect = sorted(t for t in targets if t in pages and t != pages[t].target)
        if p.target in pages and p.target != path:
            c = pages[p.target]
            aliases.append(dict(path=path, canonical=p.canonical, section=group, lang=p.lang,
                                same_title=title == c.title, same_description=desc == c.meta.get("description"),
                                same_main_text=p.text_hash == c.text_hash, same_faq=p.faqs == c.faqs,
                                same_robots=meta.get("robots") == c.meta.get("robots"),
                                noindex=p.noindex, canonical_noindex=c.noindex,
                                inbound_same_language=inbound[path], clicks=hops.get(path)))
        questions.extend(answers(p))
        services.extend(service_records(p))
        post = p.posts[0] if p.posts else {}
        rows.append(dict(
            path=path, page_kind=p.kind, soft_404=p.soft_404, next_redirect=p.next_redirect,
            next_status=p.next_status, section=group, lang=p.lang, route_locale="fr-CA" if is_fr(path) else "en-CA",
            lang_ok=p.lang == ("fr-CA" if is_fr(path) else "en-CA"), in_sitemap=path in sitemap,
            lastmod=sitemap.get(path, ""), title=title, description=desc, h1=" | ".join(p.h1),
            h1_count=len(p.h1), h2_count=p.h2, main_words=p.words, main_text_sha256=p.text_hash, canonical=p.canonical,
            suggested_path=PREFERRED.get(path, p.target), canonical_ok=p.canonical_ok, canonical_captured=p.target in pages,
            other_canonicals_with_same_text=" ".join(sorted(same_text.get(p.text_hash, set()) - {path})),
            en_ca=p.alts.get("en-ca", ""), fr_ca=p.alts.get("fr-ca", ""),
            x_default=p.alts.get("x-default", ""), reciprocal=p.reciprocal(pages),
            language_switch=" ".join(sorted(p.switches)), switch_matches=p.switches == {switch},
            robots=meta.get("robots", ""), noindex=p.noindex, googlebot=meta.get("googlebot", ""),
            og_url=meta.get("og:url", ""), og_locale=meta.get("og:locale", ""), og_image=img,
            og_declared_size=og_size, og_actual_size=dimensions.get(local(img), ""),
            og_type=meta.get("og:type", ""), og_title=meta.get("og:title", ""),
            og_description=meta.get("og:description", ""), og_image_alt=meta.get("og:image:alt", ""),
            twitter_card=meta.get("twitter:card", ""), twitter_title=meta.get("twitter:title", ""),
            twitter_description=meta.get("twitter:description", ""), twitter_image=meta.get("twitter:image", ""),
            schema_types=" ".join(sorted(p.types)), json_errors=p.bad_json, service_count=len(p.services),
            speakable_selectors=" | ".join(p.selectors), speakable_elements=p.speakable,
            accordion_count=len(p.accordion), article_faq_pairs=len(p.editorial),
            organization_count=p.org_count, distinct_organizations=p.unique_orgs, post_title=post.get("headline", ""),
            post_author=post.get("author", {}).get("name", ""), post_date=post.get("datePublished", ""),
            post_modified=post.get("dateModified", ""), post_language=post.get("inLanguage", ""),
            breadcrumb_path=" > ".join(p.crumbs),
            missing_breadcrumbs=" | ".join(c for c in p.crumbs if c not in pages),
            duplicate_main_id=p.main_ids > 1,
            final_breadcrumb_mismatch=bool(p.crumbs and p.crumbs[-1] != p.target),
            faq_count=len(p.faqs), faq_text_matches=sum(qm and am for _, _, qm, am in p.faqs),
            visible_faq_pairs=len(p.accordion) + len(p.editorial), image_count=len(p.images), missing_alt=sum(a is None for _, a in p.images),
            blank_alt=sum(a is not None and not a.strip() for _, a in p.images),
            hidden_blank_alt=p.hidden_alt, forms=p.forms, tel_links=" | ".join(sorted(p.tel)),
            schema_phones=" | ".join(p.phones), verification_tags=p.verifications,
            query_links=" | ".join(sorted(p.query_links)),
            inbound_same_language=inbound[path], other_internal_paths=len(targets), clicks=hops.get(path),
            same_language_clicks=same_hops.get(path), linked_aliases=" ".join(indirect),
            outbound_paths=" ".join(sorted(targets)),
            missing_link_targets=" ".join(missing), missing_fragments=" ".join(broken)
        ))
    return rows, questions, services, aliases


def suggested_target(path, pages):
    """Derive a candidate only from a saved, self-canonical page or reciprocal translation."""
    if path.startswith("/cities/"):
        city = path.removeprefix("/cities")
        return city if city in pages and pages[city].canonical_ok else ""
    if path.startswith("/fr/"):
        en = path.removeprefix("/fr").replace("/blogue/", "/blog/", 1)
        if en in pages and pages[en].reciprocal(pages):
            target = local(pages[en].alts["fr-ca"])
            return target if pages[target].canonical_ok else ""
    return ""


def link_issues(pages, sitemap, routes):
    """Keep each link finding traceable to a page and to the original target."""
    issues = []
    for path, p in sorted(pages.items()):
        def flag(kind, target, expected=""):
            dest = target.partition("#")[0]
            observation = routes.get(ORIGIN + quote(dest), {})
            issues.append(dict(source=path, source_in_sitemap=path in sitemap, issue=kind, target=target,
                               http_status=observation.get("status", ""),
                               target_canonical=pages[dest].canonical if dest in pages else "",
                               expected_target=expected,
                               expected_status=routes.get(ORIGIN + quote(expected), {}).get("status", "")
                               if expected else ""))

        for dest, fragment in sorted(p.links):
            if dest not in pages or pages[dest].kind != "content":
                row = routes.get(ORIGIN + quote(dest), {})
                redirect = row.get("headers", {}).get("location", "")
                flag("anchor redirect" if redirect else "anchor destination", dest,
                     local(redirect) or suggested_target(dest, pages))
            elif dest in PREFERRED:
                flag("link to secondary national URL", dest, PREFERRED[dest])
            elif fragment and fragment not in pages[dest].ids:
                flag("missing fragment ID", dest + "#" + fragment)
        for dest in sorted(set(p.crumbs)):
            if dest not in pages:
                flag("breadcrumb destination", dest)
        if p.crumbs and p.crumbs[-1] != p.target:
            flag("last breadcrumb differs from canonical", p.crumbs[-1], p.target)
        if p.target and p.target not in pages:
            flag("canonical destination", p.target)
        if path in sitemap and not p.canonical_ok:
            flag("sitemap alternate path", path, p.target)
        if p.target in pages and p.noindex != pages[p.target].noindex:
            flag("robots differ from canonical", path, p.target)
        opposite = local(p.alts.get("en-ca" if is_fr(path) else "fr-ca"))
        if path in PREFERRED:
            flag("national URL outside sitemap", path, PREFERRED[path])
        if opposite in pages and not pages[opposite].canonical_ok:
            flag("alternate points to secondary URL", opposite, pages[opposite].target)
        if p.switches != {opposite}:
            flag("language switch differs from alternate", " ".join(sorted(p.switches)),
                 pages[opposite].target if opposite in pages else opposite)
        if p.canonical_ok and opposite in pages and not p.reciprocal(pages):
            flag("nonreciprocal hreflang", opposite)
        if opposite and opposite not in pages:
            flag("alternate destination", opposite)
    for path in sorted(set(sitemap) - set(pages)):
        record = routes.get(ORIGIN + quote(path), {})
        target = local(record.get("headers", {}).get("location")) or ""
        issues.append(dict(source="/sitemap.xml", source_in_sitemap=False, issue="sitemap destination",
                           target=path, http_status=record.get("status", ""), target_canonical="",
                           expected_target=target, expected_status=routes.get(ORIGIN + target, {}).get("status", "")))
    return issues


def main():
    DOCS.mkdir(exist_ok=True)
    sitemap = {local(node.findtext("{*}loc")): node.findtext("{*}lastmod", "")
               for node in ET.parse(SITE / "sitemap.xml").iterfind("{*}url")}
    pages = {}
    for file in sorted(SITE.rglob("index.html")):
        path = "/" + "/".join(file.relative_to(SITE).parts[:-1])
        pages[path] = Page(path, file)
    dimensions = {}
    if (DOCS / "images.csv").exists():
        with (DOCS / "images.csv").open(encoding="utf-8", newline="") as f:
            dimensions = {r["path"]: r["width"] + "x" + r["height"] for r in csv.DictReader(f)
                          if r["width"] and r["height"]}
    result = inventory(dict(sorted(pages.items())), sitemap, dimensions)
    for name, records in zip(("pages", "questions", "services", "aliases"), result):
        write_csv(name + ".csv", records, ALIAS_FIELDS if name == "aliases" else None)
        print(f"Exported {len(records):,} rows to docs/{name}.csv")
    with (ROOT / "archive/responses.jsonl").open(encoding="utf-8") as f:
        routes = {r["url"]: r for r in map(json.loads, f)}
    write_csv("legacy-redirects.csv", list(legacy_routes(routes)))
    issues = link_issues(pages, sitemap, routes)
    if issues:
        write_csv("link-issues.csv", issues)
    print(f"Exported {len(issues):,} rows to docs/link-issues.csv")
    report(pages, issues, result[0], result[1])


def report(pages, issues, rows, questions):
    listed = [r for r in rows if r["in_sitemap"]]
    groups = []
    for name in sorted({r["section"] for r in rows}):
        sub = [r for r in rows if r["section"] == name]
        en = sum(not is_fr(r["path"]) for r in sub)
        sm = sum(r["in_sitemap"] for r in sub)
        hidden = sum(r["noindex"] for r in sub)
        isolated = sum(r["clicks"] is None for r in sub)
        groups.append(f"| {name} | {en:,} | {len(sub)-en:,} | {sm:,} | {hidden:,} | {isolated:,} |")
    broken = [i for i in issues if i["issue"] == "anchor destination"]
    failed = {i["target"] for i in broken}
    replacements = {i["expected_target"] for i in broken if i["expected_status"] == 200}
    social = ("og_title", "og_description", "og_image", "og_image_alt", "twitter_card",
              "twitter_title", "twitter_description", "twitter_image")
    checks = [
        ("Nonempty title and description", lambda r: r["title"] and r["description"]),
        ("One nonempty H1", lambda r: r["h1_count"] == 1 and r["h1"]),
        ("One canonical URL matching the page", lambda r: r["canonical_ok"]),
        ("Reciprocal English and French alternates including self", lambda r: r["reciprocal"]),
        ("`x-default` matches English", lambda r: r["en_ca"] and r["x_default"] == r["en_ca"]),
        ("Language switch matches the opposite alternate", lambda r: r["switch_matches"]),
        ("HTML language and Open Graph locale match the URL language",
         lambda r: r["lang_ok"] and r["og_locale"] == r["route_locale"].replace("-", "_")),
        ("Open Graph URL matches canonical", lambda r: r["og_url"] and r["og_url"] == r["canonical"]),
        ("Open Graph and Twitter titles, descriptions and images, Open Graph image alt and Twitter card",
         lambda r: all(r[k] for k in social)),
        ("Open Graph image dimensions match file", lambda r: r["og_actual_size"] and r["og_actual_size"] == r["og_declared_size"]),
        ("Google site verification tag", lambda r: r["verification_tags"]),
    ]
    table = []
    for label, test in checks:
        counts = [sum(bool(test(r)) for r in scope) for scope in (listed, rows)]
        table.append(f"| {label} | {counts[0]:,} | {counts[1]:,} |")
    types = Counter(t for page in pages.values() for t in page.types.elements())
    schema_list = " · ".join(f"`{t}` {n:,}" for t, n in sorted(types.items(), key=lambda pair: (-pair[1], pair[0])))
    faq = [q for q in questions if q["source"] == "FAQPage"]

    print(f"\n{len(rows):,} pages, including {len(listed)} direct sitemap pages")
    print("| Section | English | French | In sitemap | Noindex | Unreachable |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    print(*groups, sep="\n")
    print(f"\n| Check | Sitemap pages ({len(listed)}) | All pages ({len(rows):,}) |")
    print("| --- | ---: | ---: |")
    print(*table, sep="\n")
    print("\n" + schema_list)
    print(f"{len(faq):,} structured answers, {sum(not q['html_pair'] for q in faq)} without a matching FAQ control or article pair")
    print(f"{len(broken)} broken links to {len(failed)} destinations, {len(replacements)} working alternatives")


if __name__ == "__main__":
    main()
