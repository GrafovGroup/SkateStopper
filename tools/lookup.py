#!/usr/bin/env python3
"""Generate the self-contained route finder from the audit and URL map."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
ORIGIN = 'https://skatestopper.ca'


def relative(url):
    return (url[len(ORIGIN):] or '/') if url == ORIGIN or url.startswith(ORIGIN + '/') else url


def build():
    with (DOCS / 'pages.csv').open(encoding='utf-8', newline='') as f:
        pages = {r['path']: r for r in csv.DictReader(f)}
    with (DOCS / 'legacy-redirects.csv').open(encoding='utf-8', newline='') as f:
        legacy = {r['path']: r['product_path'] for r in csv.DictReader(f)}
    rows = []
    with (DOCS / 'url-map.csv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            path = relative(r['url'])
            dest = relative(r['redirect_to'] or r['canonical'])
            rule = r['robots'].split(',')[0]
            page = pages.get(path, {})
            label = page.get('title', '').removesuffix(' | Skatestopper.ca')
            if r['kind'] == 'quote option':
                label = r['service']
            other = legacy.get(path, '') if r['http_status'] == '404' else ''
            if page:
                other = relative(r['en_ca'] if path == '/fr' or path.startswith('/fr/') else r['fr_ca'])
            flags = []
            if path in legacy:
                flags.append('legacy')
            if page:
                flags.append('en' if page['lang'] == 'en-CA' else 'fr')
                flags.append('listed' if r['in_sitemap'] == 'True' else 'extra')
                flags.append(rule)
                if not page['clicks']:
                    flags.append('unlinked')
                if page['reciprocal'] != 'True' and page['canonical_ok'] == 'True':
                    flags.append('hreflang')
                if page['og_declared_size'] != page['og_actual_size']:
                    flags.append('size')
                if page['suggested_path'] != path and page['canonical_ok'] == 'True':
                    flags.append('national')
            if page.get('switch_matches') == 'False':
                flags.append('switch')
            rows.append([path, r['kind'], int(r['http_status']), rule, int(r['in_sitemap'] == 'True'),
                         dest if dest != path else '', label, other, flags,
                         page['suggested_path'] if 'national' in flags else ''])
    rows.sort(key=lambda r: (r[2], -r[4], len(r[0].split('/')), r[0]))
    data = json.dumps(rows, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    return (ROOT / 'tools/lookup-template.html').read_text(encoding='utf-8').replace('/* ROWS */[]', data)


if __name__ == '__main__':
    (DOCS / 'lookup.html').write_text(build(), encoding='utf-8')
