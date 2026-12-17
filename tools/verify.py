#!/usr/bin/env python3
"""Verify the SkateStopper.ca archive and exercise its local server without internet access."""
import csv
import hashlib
import html
import json
import re
import threading
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from email.utils import parsedate_to_datetime
from http.client import HTTPConnection
from urllib.parse import urljoin, urlsplit
from zipfile import ZipFile

from extract_client_data import extract
from images import image_rows
from lookup import build as build_lookup
from preview import (ARCHIVE, RECORDS, ROOT, ROUTES, SITE, VARIANTS, ORIGIN,
                     Replay, Server, component_payload, read_record)
from url_map import language_pairs, make_rows

STREAM = re.compile(rb'<script[^>]*>\s*self\.__next_f\.push\(.*?</script>', re.S)


def strip_markers(body):
    """Remove only empty Next.js boundary pairs and their empty hidden container."""
    return body.replace(b'<div hidden=""><!--$--><!--/$--></div>', b'').replace(b'<!--$--><!--/$-->', b'')


def check(condition, name):
    if not condition:
        raise ValueError('Verification failed for ' + str(name))


def inventory(name):
    with (ROOT / 'docs' / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_rechecks():
    with (ARCHIVE / 'recheck.csv').open(encoding='utf-8', newline='') as f:
        later = list(csv.DictReader(f))
    check(len(later) == len(RECORDS), 'repeat comparison count')
    modes, names = Counter(), set()
    with ZipFile(ARCHIVE / 'changed-responses.zip') as z:
        for a, b in zip(RECORDS, later):
            check(a['url'] == b['url'] and a['status'] == int(b['status']), b['url'])
            check(parsedate_to_datetime(a['headers']['date']) < datetime.fromisoformat(b['checked_utc']),
                  'capture order ' + b['url'])
            mode = 'identical'
            name = b['repeat_member']
            if name:
                check(name == a['path'] and name not in names, name)
                names.add(name)
                original, repeat = read_record(a), z.read(name)
                check(sha(repeat) == b['sha256'] and original != repeat, name)
                first, second = (STREAM.sub(b'', data) for data in (original, repeat))
                if first == second:
                    mode = 'Next.js stream only'
                else:
                    check(strip_markers(first) == strip_markers(second), 'HTML comparison ' + name)
                    mode = 'Next.js stream and empty markers'
            else:
                check(a['sha256'] == b['sha256'], b['url'])
            check(mode == b['comparison'], b['url'])
            modes[mode] += 1
        check(sorted(names) == sorted(z.namelist()), 'repeat ZIP members')
    check(modes == {'identical': 3627, 'Next.js stream only': 2, 'Next.js stream and empty markers': 26},
          'live comparison totals')
    with (ROOT / 'recovery/third-read.csv').open(encoding='utf-8', newline='') as f:
        final = list(csv.DictReader(f))
    check(len(final) == len(later), 'third read count')
    for first, second, third in zip(RECORDS, later, final):
        same = first['sha256'] == second['sha256']
        check(all(second[k] == third[k] for k in ('url', 'status', 'sha256')) and
              datetime.fromisoformat(third['checked_utc']) > datetime.fromisoformat(second['checked_utc'])
              and third['matches_saved_body'] == ('first and second' if same else 'second')
              and third['differences_from_first'] == ('' if same else 'body'), third['url'])
    gallery = ROOT / 'recovery/reference'
    capture = json.loads((gallery / 'measurements.json').read_text(encoding='utf-8'))
    photos = {r['file']: r['sha256'] for r in capture['captures']}
    check(len(photos) == 100 and all(sha((gallery / name).read_bytes()) == digest
                                    for name, digest in photos.items()), 'design screenshots')


def verify_capture():
    urls = {r['url'] for r in RECORDS}
    check(len(urls) == len(RECORDS) == 3655, 'response count')
    check(Counter(r['status'] for r in RECORDS) == {200: 3440, 301: 21, 308: 40, 404: 154},
          'response status codes')
    routing, pages, files, assets, responsive = {}, set(), set(), set(), set()
    for row in RECORDS:
        url, name = row['url'], row['path']
        u = urlsplit(url)
        check(u.hostname in ('skatestopper.ca', 'www.skatestopper.ca'), url)
        data = read_record(row)
        check(len(data) == row['bytes'] and sha(data) == row['sha256'], name)
        files.add(name.partition('!')[0])
        if row['status'] != 200 or not url.startswith(ORIGIN + '/'):
            dest = row['headers'].get('location')
            if dest:
                check(urljoin(url, dest) in urls, 'redirect target ' + url)
            routing[url] = dict(status=row['status'], location=urljoin(url, dest) if dest else '')
        if name.startswith('site/') and name.endswith('/index.html'):
            pages.add(u.path)
            check(SITE / u.path[1:] / 'index.html' == ROOT / name, name)
            check(data.endswith(b'</html>') and b'<title>' in data, name)
        if name.endswith('.html'):
            assets.update(s.decode() for s in re.findall(rb'/_next/static/(?:chunks|media)/[\w.~-]+\.(?:js|css|woff2)', data))
            assets.update(s.decode() for s in re.findall(rb'/images/[a-z0-9./-]+\.(?:webp|png|jpg|svg)', data))
            responsive.update(html.unescape(s.decode()) for s in re.findall(
                rb'/_next/image\?url=[A-Za-z0-9_.%~-]+&amp;w=\d+&amp;q=\d+', data))
        elif name.endswith('.css'):
            for dep in re.findall(rb"""url\(['"]?(\.\./media/[^)'"]+)""", data):
                assets.add(urljoin(u.path, dep.decode()))
    check(routing == json.loads((ARCHIVE / 'routing.json').read_text(encoding='utf-8')), 'routing table')
    for folder in (SITE, ARCHIVE / 'queries', ARCHIVE / 'observations', ARCHIVE / 'variants'):
        actual = {p.relative_to(ROOT).as_posix() for p in folder.rglob('*')
                  if p.is_file() and p.name != '.DS_Store'}
        prefix = folder.relative_to(ROOT).as_posix() + '/'
        check(actual == {f for f in files if f.startswith(prefix)}, prefix)
    check(assets and all(ROUTES[k]['status'] == 200 for k in assets), 'script, style, image and font links')
    check(len(responsive) == len(VARIANTS) == 609 and
          responsive == {path for path in ROUTES if path.startswith('/_next/image?')}, 'responsive URLs')
    check(len({row['path'] for row in VARIANTS.values()}) == 484, 'distinct responsive payloads')
    check(all(ROUTES[src]['status'] == 200 for src, _, _ in VARIANTS), 'source files')
    verify_rechecks()
    print(f'Checked {len(urls):,} original responses, routes, asset dependencies and second reads.')
    return pages


def verify_inventories(pages):
    rows = inventory('pages')
    by_path = {r['path']: r for r in rows}
    check(len(rows) == len(pages) == 2720 and by_path.keys() == pages, 'page inventory')
    check(Counter(r['lang'] for r in rows) == {'en-CA': 1358, 'fr-CA': 1362}, 'language counts')
    check(all(r['page_kind'] == 'content' and r['canonical_captured'] == 'True'
              and r['json_errors'] == '0' and r['h1_count'] == '1' for r in rows),
          'canonical URLs, JSON-LD and headings')
    locs = [urlsplit(loc.text).path or '/' for loc in ET.parse(SITE / 'sitemap.xml').iterfind('.//{*}loc')]
    check(len(locs) == len(set(locs)) == 190, 'sitemap URLs')
    check(set(locs) == {r['path'] for r in rows if r['in_sitemap'] == 'True'}, 'sitemap coverage')
    primary = {r['path'] for r in rows if r['canonical_ok'] == 'True'}
    check(len(primary) == 1468 and set(locs) <= primary, 'self-canonical paths')
    check({r['path']: r['canonical'] for r in inventory('aliases')} ==
          {path: by_path[path]['canonical'] for path in pages - primary}, 'alternate paths')
    for row in rows:
        targets = row['outbound_paths'].split()
        targets.extend(urlsplit(row[k]).path or '/' for k in ('canonical', 'en_ca', 'fr_ca', 'x_default'))
        check(all(target in pages for target in targets), row['path'])
        check(not row['missing_link_targets'] and not row['missing_fragments'], row['path'])
    for key, table, count in [('faq_count', 'questions', 7622), ('service_count', 'services', 40)]:
        records = inventory(table)
        if table == 'questions':
            records = [r for r in records if r['source'] == 'FAQPage']
            check(sum(bool(r['different_displayed_answer']) for r in records) == 4992,
                  'local FAQ display differences')
            check(sum(r['question_in_main'] == 'False' for r in records) == 100, 'FAQ visibility')
        check(len(records) == count and Counter(r['path'] for r in records) ==
              Counter({r['path']: int(r[key]) for r in rows if int(r[key])}), table)
    issues = inventory('link-issues')
    counts = Counter(r['issue'] for r in issues)
    check(counts['language switch differs from alternate'] == 2718 and
          counts['nonreciprocal hreflang'] == 34 and counts['national URL outside sitemap'] == 26,
          'language and route audit')
    for row in issues:
        check(row['source'] in pages and row['target'] in pages and
              (not row['expected_target'] or row['expected_target'] in pages), row['source'])
    legacy = inventory('legacy-redirects')
    check(len(legacy) == 12 and sum(r['matches'] == 'True' for r in legacy) == 11, 'legacy slugs')
    for item in legacy:
        row = ROUTES[item['path']]
        check(row['status'] == int(item['status']) and row['headers'].get('location', '') == item['location']
              and item['product_path'] in primary, item['path'])
    images = [{k: str(v) for k, v in row.items()} for row in image_rows()]
    check(len(images) == 66 and images == inventory('images'), 'image inventory')
    urls = list(make_rows())
    check(len(urls) == 2951 and urls == inventory('url-map'), 'URL inventory')
    pairs = list(language_pairs())
    check(len(pairs) == 721 and pairs == inventory('language-pairs'), 'translation inventory')
    mapped = [p for pair in pairs for lang in ('en', 'fr') for field in ('_path', '_secondary')
              for p in pair[lang + field].split()]
    check(len(mapped) == len(pages) and set(mapped) == pages, 'one translation pair for each route')
    check(sum(r['kind'] == 'quote option' for r in urls) == 12, 'form options')
    check((ROOT / 'docs/lookup.html').read_text(encoding='utf-8') == build_lookup(), 'search index')
    exports = extract(SITE / '_next/static/chunks')
    folder = ARCHIVE / 'content'
    check(len(exports) == 38 and set(exports) == {p.stem for p in folder.glob('*.json')}, 'content list')
    for key, obj in exports.items():
        body = (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        check((folder / (key + '.json')).read_bytes() == body, key)
    index = exports['page-index']
    check(index.keys() == pages, 'content coverage')
    for path, pointer in index.items():
        item = exports[pointer['file'].removesuffix('.json')][pointer['index']]
        check(item['path'] == path and item['robots'] == by_path[path]['robots'] and
              item['canonical'] == (urlsplit(by_path[path]['canonical']).path or '/'), path)
    local, aliases, query = set(), set(), set()
    for lang, key, opposite in [('en', 'slug', 'slugFr'), ('fr', 'slugFr', 'slug')]:
        for city in exports['cities'].values():
            prefix = city['paths'][lang] + '/'
            for topic in exports['products'] + exports['industries']:
                base, alias = prefix + topic[key], prefix + topic[opposite]
                local.add(base)
                aliases.add(alias)
                check(by_path[alias]['canonical'] == ORIGIN + base, alias)
        form = exports['quote-form'][lang]
        options = next(field['options'] for field in form['fields'] if field['name'] == 'service')
        query.update(form['path'] + '?service=' + opt['slug'] for opt in options if opt.get('slug'))
    check(len(local) == len(aliases) == 1248 and local <= primary and aliases <= pages - primary,
          'city and topic paths')
    check(local | aliases == {r['path'] for r in rows if r['noindex'] == 'True'}, 'local robots rules')
    check(len(query) == 12 and query == {path for path, row in ROUTES.items()
                                        if row['path'].startswith('archive/queries/')}, 'quote selections')
    print(f'Matched {len(pages):,} pages, the sitemap, {len(urls):,} URL records, images and {len(exports)} editable exports.')


def verify_replay(pages):
    with Server(('127.0.0.1', 0), Replay) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def request(path, status=200, method='GET', **headers):
            conn = HTTPConnection('127.0.0.1', server.server_port, timeout=20)
            try:
                conn.request(method, path, headers=headers)
                res = conn.getresponse()
                data = res.read()
                check(res.status == status, f'{method} {path} expected {status}, got {res.status}')
                check(res.getheader('X-Robots-Tag') == 'noindex, nofollow' and
                      ("connect-src 'self'" in res.getheader('Content-Security-Policy') or
                       "default-src 'none'" in res.getheader('Content-Security-Policy')), 'preview policy')
                return res, data
            finally:
                conn.close()

        try:
            for path, row in ROUTES.items():
                res, data = request(path, row['status'])
                check(sha(data) == row['sha256'], path)
                if row['status'] == 308:
                    check(res.getheader('Location') == row['headers']['location'], path)
                if path in pages or row['path'].startswith('archive/queries/'):
                    res, payload = request(path, RSC='1')
                    check(res.getheader('Content-Type').startswith('text/x-component') and
                          payload and payload == component_payload(data), path)

            for path in ('/', '/fr', '/contact', '/fr/nous-joindre'):
                _, data = request(path, Accept='text/html')
                check(b'https://app.wtf.ca' not in data and b'/_offline/stub.js#' in data, path)
            for path in ROUTES:
                if path.endswith('.css') and path.startswith('/_next/static/'):
                    _, style = request(path, **{'Sec-Fetch-Dest': 'style'})
                    check(b'article.prose table{' in style and b'overflow-x:auto' in style, 'mobile table')
                if path.endswith('.js') and path.startswith('/_next/static/'):
                    _, script = request(path, **{'Sec-Fetch-Dest': 'script'})
                    check(b'fetch("/api/' not in script, 'offline script ' + path)
            _, img = request('/_next/image?url=%2Fimages%2Fhero%2Fhero.webp&w=999&q=75')
            check(sha(img) == ROUTES['/images/hero/hero.webp']['sha256'], 'unlisted width fallback')
            res, _ = request('/fr', **{'RSC': '1', 'Next-Url': '/'})
            check(res.getheader('Content-Type').startswith('text/html'), 'language switch')
            _, lookup = request('/_offline/urls')
            check(lookup == (ROOT / 'docs/lookup.html').read_bytes(), 'local URL lookup')
            for bad in ('/../README.md', '/archive/responses.jsonl', '/missing', '/fr/absent',
                        '/_next/image?url=https://example.org/image&w=256&q=75'):
                request(bad, 404)
            res, _ = request('/contact/?test=1', 308)
            check(res.getheader('Location') == '/contact?test=1', 'query preservation')
            for method in ('GET', 'POST', 'PUT', 'PATCH', 'DELETE'):
                request('/api/quote', 503, method)
            request('/api/track', 503, 'POST')
        finally:
            server.shutdown()
            thread.join()
    print(f'Replayed {len(ROUTES):,} responses on loopback. Navigation and submission controls passed.')


if __name__ == '__main__':
    with (ROOT / 'SHA256SUMS').open(encoding='utf-8') as index:
        files = {}
        for line in index:
            digest, name = line.rstrip('\n').split('  ', 1)
            path = (ROOT / name).resolve()
            check(ROOT in path.parents and name not in files, name)
            check(sha(path.read_bytes()) == digest, name)
            files[name] = digest
        check(set(files) == {p.relative_to(ROOT).as_posix()
                             for folder in ['site', 'archive', 'docs', 'tools', 'recovery']
                             for p in (ROOT / folder).rglob('*')
                             if p.is_file() and '__pycache__' not in p.parts and p.name != '.DS_Store'}
              | {'README.md', '.gitignore', '.gitattributes'}, 'file checksum list')
    print(f'Checked {len(files):,} files against SHA256SUMS.')
    captured = verify_capture()
    verify_inventories(captured)
    verify_replay(captured)
