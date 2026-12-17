#!/usr/bin/env python3
"""Extract an independent editable frontend from the saved SkateStopper.ca responses."""
import argparse
import csv
import hashlib
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = ROOT / 'site'
ARCHIVE = ROOT / 'archive'
SCRIPTS = re.compile(r'<script\b([^>]*)>(.*?)</script>', re.S)
OPTIMIZER = re.compile(r'/_next/image\?url=[a-zA-Z0-9._%~-]+(?:&amp;|&)w=\d+(?:&amp;|&)q=\d+')
COMMENTS = re.compile(r'<!--.*?-->', re.S)


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, indent=2)
    path.write_text(value.rstrip() + '\n', encoding='utf-8')


def table(name):
    with (ROOT / 'docs' / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def media(folder):
    """Replace the image optimizer with ordinary static URLs for all captured sizes."""
    lookup = {}
    records = (ARCHIVE / 'responses.jsonl').read_text(encoding='utf-8').splitlines()
    for item in map(json.loads, records):
        url = urlsplit(item['url'])
        file, _, member = item['path'].partition('!')
        if member:
            params = parse_qs(url.query)
            name, width = params['url'][0], params['w'][0]
            if not re.fullmatch(r'/images/[a-z0-9/-]+\.webp', name) or not width.isdigit() or params['q'] != ['75']:
                raise ValueError(url)
            href = '/resized/' + width + name
            lookup[url.path + '?' + url.query] = href
            with ZipFile(ROOT / file) as z:
                data = z.read(member)
        elif file.startswith('site/') and not file.endswith(('.html', '.js')):
            href = url.path.replace('/_next/static/', '/recovered/')
            data = (ROOT / file).read_bytes()
        else:
            continue
        target = folder / href.lstrip('/')
        if folder not in target.resolve().parents or hashlib.sha256(data).hexdigest() != item['sha256']:
            raise ValueError(file)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return lookup


def switches():
    result = {}
    for row in table('language-pairs.csv'):
        for lang, other in [('en', 'fr'), ('fr', 'en')]:
            for route in [row[lang + '_path'], *row[lang + '_secondary'].split()]:
                if route in result:
                    raise ValueError(route)
                result[route] = row[other + '_path']
    return result


def break_blocks(body):
    # Limit formatting changes to block boundaries. Keep inline phrasing and SVG together.
    return re.sub(r'(?<=</section>)(?=<)|(?<=</article>)(?=<)|(?<=</table>)(?=<)|(?<=</p>)(?=<)', '\n', body)


def split_page(text, lookup):
    schemas = []

    def script(m):
        if 'application/ld+json' in m[1]:
            schemas.append(json.loads(m[2]))
        return ''

    text = COMMENTS.sub('', SCRIPTS.sub(script, text)).replace('<div hidden=""></div>', '')
    text = re.sub(r'<link\b[^>]*\bas="script"[^>]*>|<meta name="next-size-adjust"[^>]*>', '', text)
    text = text.replace(' data-precedence="next"', '').replace('/_next/static/', '/recovered/')
    text = OPTIMIZER.sub(lambda m: lookup[html.unescape(m[0])], text)
    if any(s in text for s in ('/_next/', '<script', 'app.wtf.ca', '__next_f')):
        raise ValueError('A script or dependency was not converted')
    start, after = text.split('<head>', 1)
    head, body = after.split('</head>', 1)
    before, rest = body.split('<header ', 1)
    header, rest = rest.split('</header>', 1)
    content, rest = rest.rsplit('<footer ', 1)
    footer, after = rest.split('</footer>', 1)
    header, n = re.subn(r'href="(?:/fr|/)">((?:FR|EN))</a>', r'href="{{switch}}">\1</a>', header)
    if n != 1:
        raise ValueError('Expected one language switch')
    content = content.replace('<main id="main-content">', '<main>')
    if content.count('id="main-content"') != 1:
        raise ValueError('Unexpected main container')
    head = head.replace('<meta charSet="utf-8"/>', '')
    head = re.sub(r'>(?=<(?:link|title|meta)\b)', '>\n', head)
    template = start + '''<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{{policy}}">
{{head}}
<link rel="stylesheet" href="/recovered/interface.css">
<link rel="stylesheet" href="/recovered/overrides.css">
<script src="/recovered/interface.js" defer></script>
<script src="/recovered/forms.js" defer></script>
{{schema}}
</head>
''' + before + '{{header}}\n{{content}}\n{{footer}}' + after
    shared = {'page': template, 'header': '<header ' + header + '</header>', 'footer': '<footer ' + footer + '</footer>'}
    return shared, head, break_blocks(content), schemas


def extract(target):
    if target.exists() and any(target.iterdir()):
        raise SystemExit('Use a new empty folder so existing edits are preserved.')
    target.mkdir(parents=True, exist_ok=True)
    assets = target / 'assets'
    lookup = media(assets)
    links = switches()
    templates, body_hashes, routes = {}, {}, {}
    inventory = table('pages.csv')
    # Emit primary content first. A local alias may then share its proven identical body.
    schemas = 0
    for row in sorted(inventory, key=lambda r: (r['canonical_ok'] != 'True', r['path'])):
        path, lang = row['path'], row['lang'][:2]
        source = SITE / path[1:] / 'index.html'
        try:
            shared, head, body, structured = split_page(source.read_text(encoding='utf-8'), lookup)
        except Exception as e:
            raise ValueError(f'Unexpected page at {path}') from e
        for name, markup in shared.items():
            key = f'{lang}-{name}.html'
            if templates.setdefault(key, markup) != markup:
                raise ValueError(f'Inconsistent {key} at {path}')
        folder = target / 'pages' / path[1:]
        save(folder / 'head.html', head)
        save(folder / 'structured.json', structured)
        schemas += len(structured)
        primary = urlsplit(row['canonical']).path or '/'
        digest = hashlib.sha256(body.encode()).digest()
        if path != primary and body_hashes.get(primary) == digest:
            content = primary
        else:
            content = path
            save(folder / 'content.html', body)
            body_hashes[path] = digest
        routes[path] = {'language': lang, 'switch': links[path], 'body': content}
    if routes.keys() != links.keys() or len(routes) != 2720 or schemas != 10713 or len(lookup) != 609:
        raise ValueError('The capture is incomplete')
    for name, markup in templates.items():
        save(target / 'templates' / name, markup)
    save(target / 'routes.json', dict(sorted(routes.items())))
    moves = {r['path']: r['location'] for r in table('legacy-redirects.csv') if r['matches'] == 'True'}
    save(target / 'redirects.json', moves)
    for name, lang, back, title, label in [
        ('404.html', 'en-CA', '/', 'Page not found', 'Return to the homepage'),
        ('404-fr.html', 'fr-CA', '/fr', 'Page introuvable', 'Retour à l’accueil')]:
        save(assets / name, f'''<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="robots" content="noindex"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | SkateStopper.ca</title>
<style>body{{background:#0f1014;color:#fff;font:1.15rem/1.6 system-ui;margin:12vh 8vw}}a{{color:#fff}}b{{color:#ff5570}}</style>
<main><b>SKATESTOPPER.CA / 404</b><h1>{title}</h1><a href="{back}">{label}</a></main></html>''')
    save(assets / 'recovered/overrides.css', '/* Place custom site-wide styles here. This file loads last. */')
    for name in ['forms.js', 'interface.js', 'interface.css']:
        shutil.copyfile(HERE / name, assets / 'recovered' / name)
    shutil.copyfile(HERE / 'project.py', target / 'project.py')
    shutil.copyfile(HERE / 'PROJECT.md.in', target / 'README.md')
    shutil.copyfile(HERE / 'FORMS.md', target / 'FORMS.md')
    print(f'Created {len(routes):,} pages, {len(body_hashes):,} editable bodies, {schemas:,} structured data blocks, '
          f'{len(lookup)} responsive URLs, {len(moves)} redirects and {len(templates)} shared templates.')
    print(f'Run python3 project.py in {target}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='New or empty output folder')
    extract(parser.parse_args().directory.resolve())
