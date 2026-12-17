#!/usr/bin/env python3
"""Build the SkateStopper.ca URL handoff from archived responses and the page audit."""
import csv
import json
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from urllib.parse import parse_qs, urljoin, urlsplit

from audit import DOCS, ROOT, SITE, Page

META = ["canonical", "en_ca", "fr_ca", "x_default", "robots", "in_sitemap", "section"]
FIELDS = ["url", "kind", "http_status", "next_status", "redirect_to", *META, "service", "archive_path"]


def make_rows():
    sitemap = {loc.text.rstrip("/") for loc in ET.parse(SITE / "sitemap.xml").iterfind(".//{*}loc")}
    with (DOCS / "pages.csv").open(encoding="utf-8", newline="") as f:
        inventory = {r["path"]: r for r in csv.DictReader(f)}
    with (ROOT / "archive/responses.jsonl").open(encoding="utf-8") as f:
        for r in map(json.loads, f):
            url, dest, status = r["url"], r["path"], r["status"]
            parts = urlsplit(url)
            path, query = parts.path or "/", parse_qs(parts.query)
            row = dict.fromkeys(FIELDS, "")
            row.update(url=url, http_status=str(status), archive_path=dest,
                       in_sitemap=str(url.rstrip("/") in sitemap and (path == "/" or not path.endswith("/"))),
                       service=query.get("service", [""])[0])
            if dest.startswith("site/") and dest.endswith("/index.html"):
                page = inventory[path]
                row.update({key: page[key] for key in META})
                if page["page_kind"] == "content":
                    row["kind"] = "canonical page" if page["canonical_ok"] == "True" else "alternate path"
                else:
                    row["kind"] = page["page_kind"]
                if page["next_redirect"]:
                    row["next_status"] = page["next_status"]
                    row["redirect_to"] = urljoin(url, page["next_redirect"])
            elif 300 <= status < 400:
                row.update(kind="HTTP redirect", redirect_to=urljoin(url, r["headers"]["location"]))
            elif status >= 400:
                row["kind"] = "missing at source" if status == 404 else "HTTP error"
            elif path in ("/robots.txt", "/llms.txt", "/sitemap.xml", "/manifest.webmanifest"):
                row["kind"] = "discovery file"
            elif dest.startswith(("archive/queries/", "archive/observations/www/")) and dest.endswith(".html"):
                # Read the response's own tags, even when its base page is also in the inventory.
                page = Page(path, ROOT / dest)
                row.update(kind="quote option" if dest.startswith("archive/queries/") else "www sample",
                           canonical=page.canonical, en_ca=page.alts.get("en-ca", ""),
                           fr_ca=page.alts.get("fr-ca", ""), x_default=page.alts.get("x-default", ""),
                           robots=page.meta.get("robots", ""), in_sitemap="False",
                           section=inventory.get(path, {}).get("section", ""))
            else:
                continue  # Binary assets, styles, fonts and client code are in responses.jsonl.
            yield row


def language_pairs():
    """Propose a reciprocal EN/FR mapping without changing captured URL metadata."""
    with (DOCS / "pages.csv").open(encoding="utf-8", newline="") as f:
        pages = {r["path"]: r for r in csv.DictReader(f)}
    secondary = defaultdict(list)
    for path, row in pages.items():
        if path != row["suggested_path"]:
            secondary[row["suggested_path"]].append(path)

    def preferred(url):
        return pages[urlsplit(url).path or "/"]["suggested_path"]

    for en, row in pages.items():
        if row["lang"] != "en-CA" or en != row["suggested_path"]:
            continue
        fr = preferred(row["fr_ca"])
        translation = pages[fr]
        if translation["lang"] != "fr-CA" or preferred(translation["en_ca"]) != en:
            raise ValueError(f"No reciprocal assignment for {en}")
        yield dict(section=row["section"], en_path=en, fr_path=fr,
                   en_secondary=" ".join(sorted(secondary[en])),
                   fr_secondary=" ".join(sorted(secondary[fr])),
                   en_robots=row["robots"], fr_robots=translation["robots"],
                   en_in_sitemap=row["in_sitemap"], fr_in_sitemap=translation["in_sitemap"],
                   original_en_switch=row["language_switch"], original_fr_switch=translation["language_switch"],
                   original_fr_alternate=row["fr_ca"], original_en_alternate=translation["en_ca"])


if __name__ == "__main__":
    rows = list(make_rows())
    with (DOCS / "url-map.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "URLs", dict(Counter(r["kind"] for r in rows)))
    pairs = list(language_pairs())
    with (DOCS / "language-pairs.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(pairs[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(pairs)
    print(len(pairs), "suggested language pairs")
