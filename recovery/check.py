#!/usr/bin/env python3
"""Recreate the independent site, export it, and compare it with the original archive."""
import csv
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = re.compile(r'<script\b([^>]*)>(.*?)</script>', re.S)
OPTIMIZED = re.compile(r'/_next/image\?url=[a-zA-Z0-9._%~-]+(?:&amp;|&)w=\d+(?:&amp;|&)q=\d+')
HEAD_TAG = re.compile(r'<(?:title>.*?</title|meta [^>]+|link rel="(?:alternate|canonical|icon|manifest)"[^>]+)>', re.S)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def normalized_main(text, variants):
    main = re.search(r'<main\b.*?</main>', text, re.S)[0]
    main = re.sub(r'<!--.*?-->', '', SCRIPT.sub('', main), flags=re.S)
    main = OPTIMIZED.sub(lambda m: variants[html.unescape(m[0])], main)
    main = main.replace('<main id="main-content">', '<main>')
    return re.sub(r'>\s+<', '><', main).strip()


def head(text):
    return [tag for tag in HEAD_TAG.findall(text) if not tag.startswith(
        ('<meta char', '<meta http-equiv=', '<meta name="next-size-adjust"'))]


def structured(text):
    return [json.loads(s) for attrs, s in SCRIPT.findall(text) if 'application/ld+json' in attrs]


def test_assets(folder):
    variants = {}
    count = 0
    for r in map(json.loads, (ROOT / 'archive/responses.jsonl').read_text(encoding='utf-8').splitlines()):
        u = urlsplit(r['url'])
        if u.path == '/_next/image':
            params = parse_qs(u.query)
            url = '/resized/' + params['w'][0] + params['url'][0]
            variants[u.path + '?' + u.query] = url
        elif r['path'].startswith('site/') and not r['path'].endswith(('.html', '.js')):
            url = u.path.replace('/_next/static/', '/recovered/')
        else:
            continue
        file = folder / url[1:]
        check(hashlib.sha256(file.read_bytes()).hexdigest() == r['sha256'], url)
        count += 1
    check(count == 693 and len(variants) == 609, 'Asset count')
    print(f'Matched all {count} original non-JavaScript assets and discovery files.', flush=True)
    return variants


def compare(folder):
    variants = test_assets(folder)
    with (ROOT / 'docs/pages.csv').open(encoding='utf-8', newline='') as f:
        paths = {r['path'] for r in csv.DictReader(f)}
    switches = {}
    with (ROOT / 'docs/language-pairs.csv').open(encoding='utf-8', newline='') as f:
        for pair in csv.DictReader(f):
            for lang, opposite in [('en', 'fr'), ('fr', 'en')]:
                for route in [pair[lang + '_path']] + pair[lang + '_secondary'].split():
                    switches[route] = pair[opposite + '_path']
    check(paths == switches.keys() and len(paths) == 2720, 'Route pairs')
    check(len(list(folder.rglob('index.html'))) == len(paths), 'Export count')
    blocks = 0
    for path in sorted(paths):
        relative = Path(path[1:]) / 'index.html'
        source = (ROOT / 'site' / relative).read_text(encoding='utf-8')
        page = (folder / relative).read_text(encoding='utf-8')
        check(normalized_main(source, variants) == normalized_main(page, variants), 'Main HTML ' + path)
        check(head(page) == head(source), 'Head tags ' + path)
        data = structured(page)
        check(data == structured(source), 'Structured data ' + path)
        blocks += len(data)
        check('href="' + switches[path] + '">' + ('EN' if path == '/fr' or path.startswith('/fr/')
                                                 else 'FR') + '</a>' in page, 'Language link ' + path)
        check(all(k not in page for k in ('/_next/', 'app.wtf.ca', '__next_f')), 'Dependency ' + path)
        check(page.count('id="main-content"') == 1 and "form-action 'none'" in page, 'Page shell ' + path)
        scripts = [attrs for attrs, _ in SCRIPT.findall(page) if 'application/ld+json' not in attrs]
        check(scripts == [' src="/recovered/interface.js" defer', ' src="/recovered/forms.js" defer'],
              'Executable scripts ' + path)
    check(blocks == 10713, 'Structured data count')
    print(f'Matched {len(paths):,} page bodies, head tags, language destinations and {blocks:,} JSON-LD blocks.')


if __name__ == '__main__':
    with TemporaryDirectory(prefix='skatestopper-test-') as d:
        standalone, output = Path(d) / 'project', Path(d) / 'static'
        subprocess.run([sys.executable, '-I', str(ROOT / 'recovery/rebuild.py'), str(standalone)], check=True)
        subprocess.run([sys.executable, '-I', 'project.py', '--export', str(output)], cwd=standalone, check=True)
        compare(output)
