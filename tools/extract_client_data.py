#!/usr/bin/env python3
"""Extract SkateStopper.ca's public data, form settings and page copy from the saved build.

Requires Python 3.9+. Does not run browser scripts, fetch data or submit forms.
"""
import argparse
import html
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://skatestopper.ca"
LANGUAGES = ("en", "fr")


# Skip over quoted strings so punctuation in Markdown is never interpreted as code.
TOKEN = re.compile(
    r'''"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|'''
    r'[a-zA-Z_$][\w$]*(?=:)|[{}\[\]]'
)


def unique(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("Duplicate property in browser data")
    return record


def literal(code, start):
    """Convert one bracketed literal to JSON, rejecting nonliteral expressions."""
    depth, cursor, parts = 0, start, []
    for match in TOKEN.finditer(code, start):
        parts.append(code[cursor:match.start()])
        token = match.group()
        if token in ("[", "{"):
            depth += 1
        elif token in ("]", "}"):
            depth -= 1
        elif token.startswith("'"):
            # Convert the single-quoted Markdown strings to JSON strings.
            value = token[1:-1].replace("\\'", "'").replace('"', '\\"')
            token = '"' + value + '"'
        elif not token.startswith('"'):
            token = json.dumps(token)
        parts.append(token)
        cursor = match.end()
        if not depth:
            return json.loads("".join(parts), object_pairs_hook=unique)
    raise ValueError("Unterminated browser literal")


def nodes(markup, tag):
    return re.findall(fr"<{tag}\b[^>]*>(.*?)</{tag}>", markup, re.S)


def clean(markup):
    return re.sub(r'<(script|style|svg)\b.*?</\1>|<!--.*?-->', "", markup, flags=re.S)


def text(markup):
    markup = re.sub(r'<br\s*/?>|</(?:div|p|li|td|th|dt|dd|h[1-6]|button|label|option)>|</span>(?=<span\b)', " ", markup)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", markup)).split())


def attributes(markup, names):
    return {k: html.unescape(v) for k, v in re.findall(r' ([\w-]+)="([^"]*)"', markup) if k in names}


def form_fields(markup):
    labels = {}
    for key, label in re.findall(r'<label [^>]*for="(.*?)"[^>]*>(.*?)</label>', markup, re.S):
        labels[key] = text(label).removesuffix(" *")
    fields = []
    selects = iter(nodes(markup, "select"))
    keys = {"id", "name", "type", "placeholder", "minLength", "rows", "autoComplete", "inputMode"}
    for tag, attrs in re.findall(r"<(input|select|textarea)\b([^>]+)>", markup):
        field = attributes(attrs, keys)
        field.setdefault("type", "text" if tag == "input" else tag)
        field["label"] = labels[field["id"]]
        field["required"] = ' required=""' in attrs
        if tag == "select":
            field["options"] = [{"value": html.unescape(v), "label": text(label)}
                                for v, label in re.findall(r'<option value="([^"]*)"[^>]*>(.*?)</option>',
                                                           next(selects), re.S)]
        fields.append(field)
    return fields


def bundled(chunks):
    sources = [file.read_text(encoding="utf-8") for file in sorted(chunks.glob("*.js"))]

    def take(anchor):
        values = [literal(code, m.start()) for code in sources for m in re.finditer(re.escape(anchor), code)]
        if not values or any(obj != values[0] for obj in values):
            raise ValueError(f"Missing or inconsistent data at {anchor}")
        return values[0]

    data = {
        "site-config": take('{domain:"skatestopper.ca"'),
        "products": take('[{nameEn:"Skate Stoppers"'),
        "industries": take('[{nameEn:"Municipalities & Parks"'),
        "translations": take('{en:{"form.productInterest":'),
    }
    code, = [s for s in sources if 'fetch("/api/quote"' in s and '?service=' in s]
    endpoint, method, encoding, payload = re.search(
        r'fetch\("(/api/quote)",\{method:"(\w+)",headers:\{"Content-Type":"([^"]+)"\},'
        r'body:JSON.stringify\(\{(.*?)\}\)', code).groups()
    param = re.search(r'URLSearchParams\(window.location.search\).get\("(\w+)"\)', code)[1]
    if "e===r||e.toLowerCase()===n.toLowerCase()" not in code or param != "service":
        raise ValueError("Unexpected query selection logic")
    fields = re.findall(r'(?:^|,)(\w+):', payload)
    quote = data["quote-form"] = {
        "endpoint": endpoint, "method": method, "encoding": encoding, "keys": fields,
        "queryParameter": param, "attributionParameters": take('["utm_source","utm_medium"'),
    }
    shortcuts = take('[{slug:"skateboard-deterrents-for-ledges"')
    messages = re.findall(r'(\w+):b\?"([^"]+)":"([^"]+)"', code)
    for i, lang in enumerate(LANGUAGES):
        hero = take('{step:"Étape 1' if i else '{step:"Step 1')
        hero["options"] = [{"slug": row["slugFr" if i else "slug"], "label": row[lang],
                            "shortLabel": row["short" + lang.title()]} for row in shortcuts]
        labels = {key: (fr if i else en) for key, en, fr in messages}
        thanks = re.search(r'thanksSub:.*?\(b\?"([^"]+)":"([^"]+)"', code)
        labels["thanksSub"] = thanks[i + 1]
        quote[lang] = {"path": data["site-config"]["routes"]["contact"][lang],
                       "home": "/fr" if i else "/", "hero": hero, "messages": labels}
    return data


def form(page, path, lang, data):
    quote = data["quote-form"]
    item = quote[lang]
    markup, = nodes(clean(page), "form")
    fields = form_fields(markup)
    submit, = map(text, nodes(markup, "button"))
    if (quote["keys"] != ["attribution"] + [f["name"] for f in fields] + ["locale", "page"]
            or [f["name"] for f in fields if f["required"]] != ["name", "email", "city", "message"]
            or path not in (item["path"], item["home"])):
        raise ValueError(f"Unexpected form at {path}")
    options = fields[4]["options"][1:]
    if len(options) != len(data["products"]):
        raise ValueError(f"Missing product choices at {path}")
    for option, product in zip(options, data["products"]):
        if option["value"] != product["name" + lang.title()]:
            raise ValueError(f"Unexpected selection in {path}")
        option["slug"] = product["slugFr" if lang == "fr" else "slug"]
    if item.setdefault("fields", fields) != fields or item.setdefault("submit", submit) != submit:
        raise ValueError(f"Inconsistent contact form at {path}")
    if path == item["home"]:
        buttons = [text(m) for m in re.findall('<button [^>]*data-hq-surface="[^"]+"[^>]*>(.*?)</button>', page)]
        if buttons != [row["shortLabel"] for row in item["hero"]["options"]]:
            raise ValueError(f"Unexpected hero choices at {path}")


# Keep paragraphs and list items intact. Text without semantic markup is split
# at layout boundaries. Tables, headings and FAQ pairs stay in reading order.
BLOCK = re.compile(r"<(h[1-6]|p|li|table|details|button|dt|dd|legend)\b[^>]*>(.*?)</\1>", re.S)
BOUNDARY = re.compile(r'<br\s*/?>|</?(?:div|li|a|label|option|nav|footer)\b[^>]*>|</span>(?=<span\b)')


def blocks(markup):
    def lines(fragment):
        for part in BOUNDARY.split(fragment):
            line = text(part)
            if line:
                yield line

    cursor = 0
    for match in BLOCK.finditer(markup):
        yield from lines(markup[cursor:match.start()])
        tag, content = match.groups()
        if tag == "table":
            yield {"table": [[text(cell) for cell in nodes(row, "t[hd]")] for row in nodes(content, "tr")]}
        elif tag == "p" and re.match(r"<strong>[^<]+\?</strong><br>", content):
            question, answer = content.split("<br>", 1)
            yield {"question": text(question), "answer": text(answer)}
        elif tag == "details":
            title, answer = content.split("</summary>", 1)
            yield {"question": text(title), "answer": text(answer)}
        elif tag == "li" and 'aria-expanded="' in content:
            button, answer = content.split("</button>", 1)
            title, = nodes(button, "h3")
            yield {"question": text(title), "answer": text(answer)}
        else:
            value = text(content)
            if value:
                yield {tag: value}
        cursor = match.end()
    yield from lines(markup[cursor:])


def section(markup):
    links = [{"label": text(label), "href": html.unescape(href)}
             for href, label in re.findall(r'<a\b[^>]* href="([^"]*)"[^>]*>(.*?)</a>', markup, re.S)]
    images = []
    for attrs in re.findall(r"<img\b([^>]*)>", markup):
        fields = attributes(attrs, {"src", "alt"})
        url = urlsplit(fields["src"])
        if url.path == "/_next/image":
            fields["src"] = parse_qs(url.query)["url"][0]
        images.append(fields)
    result = {}
    if links:
        result["links"] = links
    if images:
        result["images"] = images
    if "<form" in markup:
        result["form"] = "quote-form.json"
    if "<iframe" in markup:
        result["embeds"] = [attributes(attrs, {"src", "title"}) for attrs in re.findall(r"<iframe\b([^>]*)>", markup)]
    copy = list(blocks(markup))
    if copy:
        result["blocks"] = copy
    return result


def content_text(value):
    """Flatten editable text for comparison with the original main element."""
    if isinstance(value, str):
        return value
    return "".join(map(content_text, value.values() if isinstance(value, dict) else value))


def page_sections(main, path):
    # The accordion's plus sign is a control, separate from its question.
    main = re.sub(r'<span[^>]*>\+</span></button>', '</button>', main)
    sections = []
    for part in re.split(r"</?section\b[^>]*>", main):
        if part and (item := section(part)):
            sections.append(item)
    copy = [block for entry in sections for block in entry.get("blocks", [])]
    if ("".join(content_text(copy).split()) != "".join(text(main).split())
            or sum("question" in b for b in copy if isinstance(b, dict))
            != (main.count("<details") + main.count('aria-expanded="')
                + len(re.findall(r"<p><strong>[^<]+\?</strong><br>", main)))
            or sum(len(s.get("images", [])) for s in sections) != main.count("<img ")
            or sum(len(s.get("links", [])) for s in sections) != main.count("<a ")
            or sum("table" in b for b in copy if isinstance(b, dict)) != main.count("<table")):
        raise ValueError(f"Incomplete rendered copy at {path}")
    return sections


def metadata(page, lang):
    title, = nodes(page, "title")
    meta = {key: html.unescape(value) for key, value in
            re.findall(r'<meta name="(description|robots|keywords)" content="([^"]*)"', page)}
    canonical, = re.findall(r'<link rel="canonical" href="([^"]+)"', page)
    other = "fr" if lang == "en" else "en"
    alternate, = re.findall(fr'<link rel="alternate" hrefLang="{other}-CA" href="([^"]+)"', page)
    return {"title": text(title), **meta, "canonical": canonical.removeprefix(ORIGIN) or "/",
            "otherLanguage": alternate.removeprefix(ORIGIN) or "/"}


def schemas(page):
    return [json.loads(raw) for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]


def page_record(page, path, lang, listed, files, local):
    main, = nodes(page, "main")
    heading, = [text(clean(h)) for h in nodes(main, "h1")]
    meta = metadata(page, lang)
    canonical = meta["canonical"]
    item = {"path": path, "language": lang, "heading": heading, "inSitemap": listed, **meta}
    structured = schemas(page)
    if path in local and canonical != path:
        # The last breadcrumb uses the actual requested URL even on aliases.
        # Require equivalent HTML, search metadata and all remaining schemas.
        if canonical not in local or path.rpartition("/")[0] != canonical.rpartition("/")[0]:
            raise ValueError(f"Unexpected local canonical at {path}")
        original = files[canonical].read_text(encoding="utf-8")
        canonical_data = schemas(original)
        breadcrumb, = [x for x in structured if isinstance(x, dict) and x["@type"] == "BreadcrumbList"]
        item["breadcrumb"] = breadcrumb["itemListElement"]
        item["sameContentAs"] = canonical
        last = item["breadcrumb"][-1]
        if last["item"] != ORIGIN + path:
            raise ValueError(f"Unexpected final breadcrumb at {path}")
        last["item"] = ORIGIN + canonical
        if (nodes(original, "main") != [main] or metadata(original, lang) != meta
                or canonical_data != structured):
            raise ValueError(f"Unexpected local variation at {path}")
        last["item"] = ORIGIN + path
        return item
    item["sections"] = page_sections(clean(main), path)
    for schema in structured:
        if not isinstance(schema, dict):
            continue
        kind = schema["@type"]
        if kind == "FAQPage":
            item["structuredFAQ"] = [{"question": q["name"], "answer": q["acceptedAnswer"]["text"]}
                                     for q in schema["mainEntity"]]
        elif kind in {"Article", "Service"}:
            item[kind.lower()] = schema
        elif kind == "BreadcrumbList":
            item["breadcrumb"] = schema["itemListElement"]
    return item


def city_directory(files):
    # The region directory has two extra territories without listed cities.
    cities, provinces = {}, {}
    for path, file in sorted(files.items()):
        if path.count("/") != 1:
            continue
        main, = nodes(clean(file.read_text(encoding="utf-8")), "main")
        if "<h2" not in main or not text(nodes(main, "h2")[-1]).startswith("Cities in "):
            continue
        region = path[1:]
        name = text(nodes(main, "h2")[-1]).removeprefix("Cities in ")
        fr_path = "/fr" + path
        fr, = nodes(clean(files[fr_path].read_text(encoding="utf-8")), "main")
        name_fr = text(nodes(fr, "h2")[-1]).removeprefix("Villes en ")
        record = provinces[region] = {"name": name, "nameFr": name_fr,
                                      "paths": {"en": path, "fr": fr_path}, "cities": []}
        cards = nodes(main, "section")[-1]
        for slug, card in re.findall(r'<a\b[^>]* href="/([^"]+)"[^>]*>(.*?)</a>', cards, re.S):
            label = text(nodes(card, "p")[0])
            city_name, code = label.rsplit(", ", 1)
            record["cities"].append(slug)
            if slug in cities or record.setdefault("code", code) != code:
                raise ValueError(f"Inconsistent region for {slug}")
            paths = {}
            city = cities[slug] = {"name": city_name, "province": region, "code": code, "paths": paths}
            for lang, prefix in (("en", "/"), ("fr", "/fr/")):
                address = paths[lang] = prefix + slug
                source, = nodes(clean(files[address].read_text(encoding="utf-8")), "main")
                spec = nodes(source, "section")[2]
                keys, values = (list(map(text, nodes(spec, tag))) for tag in ("dt", "dd"))
                if not keys or len(keys) != len(values):
                    raise ValueError(f"Missing city specification at {address}")
                city[lang] = {
                    "specs": unique(list(zip(keys, values))),
                    "locations": [text(li).removeprefix("→").strip() for li in nodes(spec, "li")],
                    "note": text(nodes(spec, "p")[-1]),
                }
                population = text(re.findall(r'</section>.*?<span\b[^>]*>(.*?)</span>', source, re.S)[0])
                if city.setdefault("populationLabel", population) != population:
                    raise ValueError(f"Conflicting city population at {address}")
    if len(cities) != 48 or len(provinces) != 13:
        raise ValueError("Incomplete city or province directory")
    return cities, provinces


def extract(chunks):
    site = chunks.parents[2]
    files = {"/" + "/".join(f.parent.relative_to(site).parts): f for f in site.rglob("index.html")}
    sitemap = {node.text.removeprefix(ORIGIN) or "/" for node in
               ElementTree.parse(site / "sitemap.xml").findall(".//{*}loc")}
    if not sitemap <= files.keys():
        raise ValueError(f"Missing sitemap pages {sorted(sitemap - files.keys())}")
    data = bundled(chunks)
    cities, regions = city_directory(files)
    data["cities"], data["provinces"] = cities, regions
    topics = {row[key]: row["slug"] for group in ("products", "industries")
              for row in data[group] for key in ("slug", "slugFr")}
    if len(topics) != 26:
        raise ValueError("Unexpected topic slugs")
    core = {"/", "/fr"}
    for pair in data["site-config"]["routes"].values():
        core.update(pair.values())
    local = {f"{prefix}/{city}/{topic}" for prefix in ("", "/fr")
             for city in cities for topic in topics}
    if not (core | local) <= files.keys():
        raise ValueError("Missing core or local pages")

    shared, nav, index = {}, {}, {}
    for path, file in sorted(files.items()):
        page = file.read_text(encoding="utf-8")
        lang, = re.findall(r'<html lang="(en|fr)-CA"', page)
        item = page_record(page, path, lang, path in sitemap, files, local)
        slug = path.rsplit("/", 1)[-1]
        if path in local:
            city = path.split("/")[-2]
            topic = topics[slug]
            item.update(city=city, topic=topic)
            if "sameContentAs" in item:
                target = "local-aliases"
            else:
                source, = nodes(page, "article")
                if shared.setdefault(topic, {}).setdefault(lang, source) != source:
                    raise ValueError(f"Unexpected article variation at {path}")
                questions = [b for sec in item["sections"] for b in sec.get("blocks", [])
                             if isinstance(b, dict) and "question" in b]
                if (len(questions) != 3 or [q["question"] for q in questions]
                        != [q["question"] for q in item["structuredFAQ"]]):
                    raise ValueError(f"Unexpected local questions at {path}")
                target = f"local-{cities[city]['code'].lower()}-{lang}"
        else:
            if "<article" in page:
                item["articleHtml"], = nodes(page, "article")
            if "<form" in page:
                form(page, path, lang, data)
            if path in ("/", "/fr"):
                header = clean(nodes(page, "header")[0])
                footer = clean(nodes(page, "footer")[-1])
                nav[lang] = {"header": section(header), "footer": section(footer)}
            if path in core:
                target = "core-pages"
            elif slug in regions or slug in cities:
                target = "location-pages"
            elif slug in topics:
                item["topic"] = topics[slug]
                target = "category-pages"
            elif "article" in item:
                target = "articles"
            else:
                target = "landing-pages"
        group = data.setdefault(target, [])
        index[path] = {"file": target + ".json", "index": len(group)}
        group.append(item)
    if len(shared) != 13 or any(set(pair) != set(LANGUAGES) for pair in shared.values()):
        raise ValueError("Missing shared local articles")
    aliases = data["local-aliases"]
    if (len(aliases) * 2 != len(local)
            or any(index[row["sameContentAs"]]["file"] == "local-aliases.json" for row in aliases)):
        raise ValueError("Unexpected local aliases")
    data["local-copy"] = shared
    data["navigation"] = nav
    data["page-index"] = index
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chunks", type=Path, nargs="?", default=ROOT / "site/_next/static/chunks")
    parser.add_argument("output", type=Path, nargs="?", default=ROOT / "archive/content")
    parser.add_argument("--check", action="store_true", help="Compare the saved exports without writing.")
    args = parser.parse_args()
    exports = extract(args.chunks)
    if args.check:
        if {p.stem for p in args.output.glob("*.json")} != exports.keys():
            raise SystemExit("Unexpected or missing JSON files in the content folder")
    else:
        args.output.mkdir(parents=True, exist_ok=True)
    for name, payload in sorted(exports.items()):
        target = args.output / f"{name}.json"
        body = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        if args.check:
            if target.read_bytes() != body:
                raise SystemExit(f"Content mismatch at {target}")
        else:
            target.write_bytes(body)
    print(f"{'Verified' if args.check else 'Wrote'} {len(exports)} JSON files in {args.output}")
