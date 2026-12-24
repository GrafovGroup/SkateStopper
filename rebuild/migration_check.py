#!/usr/bin/env python3
"""Offline post-build check of the HTML migration against the captured route inventory."""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit, unquote, parse_qs
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://skatestopper.ca'


def inventory(name):
    with (ROOT / 'docs' / name).open(encoding='utf-8', newline='') as f:
        yield from csv.DictReader(f)


def locs(file):
    return [node.text for node in ET.parse(file).findall('.//{*}loc')]


def normalized(value):
    return ' '.join(value.split())


def visible(tag):
    return normalized(tag.get_text(' ', strip=True))


def route(url):
    return unquote(urlsplit(url).path) or '/'


@lru_cache(maxsize=None)
def image_size(file):
    """Dimensions for the project's actual PNG and WebP social images."""
    with file.open('rb') as stream:
        b = stream.read(32)
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return tuple(int.from_bytes(b[i:i+4], 'big') for i in (16, 20))
    if b[8:16] == b'WEBPVP8 ':
        return tuple(int.from_bytes(b[i:i+2], 'little') & 0x3fff for i in (26, 28))
    if b[8:16] == b'WEBPVP8X':
        return tuple(int.from_bytes(b[i:i+3], 'little') + 1 for i in (24, 27))
    if b[8:16] == b'WEBPVP8L':
        bits = int.from_bytes(b[21:25], 'little')
        return (bits & 16383) + 1, ((bits >> 14) & 16383) + 1
    raise ValueError(f'Unsupported social image format {file.name}')


def audit(output):
    out = Path(output)
    pages = {p['path']: p for p in inventory('pages.csv') if p['page_kind'] == 'content'}
    pairs = {}
    for row in inventory('language-pairs.csv'):
        for field in ('en_path', 'fr_path', 'en_secondary', 'fr_secondary'):
            if row[field]:
                pairs[row[field]] = row
    if set(pages) != set(pairs) or len(pages) != 2720:
        raise ValueError('Route inventory or language pairs changed')
    canonical_set = {p[k] for p in pairs.values() for k in ('en_path','fr_path')}
    issues = Counter()
    first = {}
    metrics = Counter()
    ids = {}
    fragments = set()
    graph = defaultdict(set)
    body_copy, quote_products, observed_selections = {}, {}, set()

    def require(ok, problem, path):
        if not ok:
            issues[problem] += 1
            first.setdefault(problem, path)

    # Check every rendered page, including localized errors and accessible text.
    image_notice = re.compile(
        r"\billustrat(?:e[ds]?|ion[s]?|ive)\b|à titre indicatif|"
        r"(?:photos?|images?|renders?) (?:are )?for (?:reference|display) only|"
        r"(?:confirm|confirmez) (?:les )?d[ée]tails (?:before|avant)|"
        r"(?:ai[- ]generated (?:image|photo)|(?:image|photo) générée par (?:l[’'])?ia)",
        re.I,
    )
    for page in out.rglob('*.html'):
        content = page.read_text(encoding='utf-8')
        require(not image_notice.search(content), 'Public image disclaimer', str(page.relative_to(out)))
        require('<div class="fine"><span>© SkateStopper.ca</span><span>' not in content,
                'Extra footer notice', str(page.relative_to(out)))

    sitemap = locs(out/'sitemap.xml')
    require(set(locs(ROOT/'site'/'sitemap.xml')) <= set(sitemap), 'Missing archived URL', 'sitemap.xml')
    expected = {DOMAIN + (p if p != '/' else '') for p in canonical_set if pages[p]['noindex'] == 'False'}
    require(set(sitemap) == expected and len(sitemap) == len(expected), 'Incomplete or duplicate sitemap', 'sitemap.xml')
    require(all(route(u) in canonical_set and pages[route(u)]['noindex'] == 'False' for u in sitemap),
            'Non-primary or noindex paths listed', 'sitemap.xml')
    metrics['sitemap entries'] = len(sitemap)
    rules = (out / 'robots.txt').read_text(encoding='utf-8')
    require('Sitemap: ' + DOMAIN + '/sitemap.xml' in rules, 'Missing sitemap directive', 'robots.txt')
    llms = (out/'llms.txt').read_text(encoding='utf-8')
    require('info@skatestopper.ca' in llms and '+18557075283' in llms, 'Discovery contact mismatch', 'llms.txt')
    for target in re.findall(r'https://skatestopper\.ca(/[^)]+)\)', llms):
        require(target in canonical_set or target == '/sitemap.xml', 'Unknown discovery link', target)

    for path, before in pages.items():
        file = out / ('index.html' if path == '/' else path[1:] + '.html')
        if not file.is_file():
            require(False, 'Missing HTML file', path)
            continue
        markup = file.read_text(encoding='utf-8')
        doc = BeautifulSoup(markup, 'lxml')
        metrics['pages'] += 1
        if not doc.main or not doc.head or not doc.html:
            require(False, 'Missing head or main', path)
            continue
        pair = pairs[path]
        locale = before['lang']
        fr = locale == 'fr-CA'
        canonical = pair['fr_path' if fr else 'en_path']
        body_copy[path] = visible(doc.main)
        if path in ('/contact','/fr/nous-joindre'):
            quote_products[path] = {o['value'] for s in doc.main.find_all('select',attrs={'name':'service'})
                                    for o in s.find_all('option',value=True) if o['value']}
        translated = pair['en_path' if fr else 'fr_path']
        if path == canonical:
            metrics['canonical pages'] += 1
        require(doc.html.get('lang') == locale, 'Document language mismatch', path)
        require(doc.title and visible(doc.title), 'Missing title', path)
        h1 = doc.find_all('h1')
        require(len(h1) == 1 and visible(h1[0]), 'Missing or repeated H1', path)
        meta = {t.get('property', t.get('name')): t.get('content', '').strip() for t in doc.head.find_all('meta')}
        for field in ('description', 'og:title', 'og:description', 'og:locale', 'og:image', 'og:image:alt',
                      'twitter:title', 'twitter:description', 'twitter:image'):
            require(meta.get(field), f'Missing {field}', path)
        if path in ('/', '/fr'):
            require(meta.get('google-site-verification'), 'Missing Google verification', path)
        require(meta.get('og:locale') == locale.replace('-', '_'), 'Open Graph locale mismatch', path)
        require(meta.get('robots') == before['robots'], 'Robots policy changed', path)
        if 'noindex' in meta.get('robots',''):
            metrics['noindex pages'] += 1
        cans = doc.head.find_all('link', rel='canonical')
        require(len(cans) == 1 and cans[0].get('href','').rstrip('/') == (DOMAIN + canonical).rstrip('/'),
                'Wrong canonical', path)
        require(meta.get('og:url','').rstrip('/') == (DOMAIN + canonical).rstrip('/'), 'Wrong og:url', path)
        alternates = doc.head.find_all('link', rel='alternate', hreflang=True)
        alternate_map = {n['hreflang'].lower(): n.get('href','').rstrip('/') for n in alternates}
        require(len(alternates) == 3 and alternate_map == {
            'en-ca': (DOMAIN + pair['en_path']).rstrip('/'),
            'fr-ca': (DOMAIN + pair['fr_path']).rstrip('/'),
            'x-default': (DOMAIN + pair['en_path']).rstrip('/'),
        }, 'Incorrect or incomplete language cluster', path)
        for field in ('og:image', 'twitter:image'):
            url = meta.get(field, '')
            target = out / route(url).lstrip('/')
            require(url.startswith(DOMAIN + '/') and target.is_file(), 'Missing social image', path)
            if field == 'og:image' and target.is_file():
                declared = (meta.get('og:image:width'), meta.get('og:image:height'))
                require(tuple(map(str,image_size(target))) == declared, 'Incorrect social image dimensions', path)
        require(not re.search(r'(?:\+118557075283|1-800-SKT-STOP|quotes@skatestopper\.ca|Ã©|�)', markup),
                'Conflicting contact details or encoding', path)
        anchors = [el['id'] for el in doc.find_all(id=True)]
        ids[path] = set(anchors)
        require(len(anchors) == len(ids[path]), 'Duplicate HTML ids', path)
        for a in doc.find_all('a',href=True):
            href = a['href']
            url = urlsplit(urljoin(DOMAIN + path, href))
            if url.scheme == 'tel':
                require(re.sub(r'\D','',href) == '18557075283', 'Telephone link mismatch', path)
            if url.hostname != 'skatestopper.ca':
                continue
            target = unquote(url.path) or '/'
            if 'service' in parse_qs(url.query):
                selection = parse_qs(url.query)['service'][0]
                observed_selections.add((target, selection))
                require(target == ('/fr/nous-joindre' if fr else '/contact'), 'Wrong quote language', path)
            if url.fragment:
                fragments.add((path, target, unquote(url.fragment)))
            if target in pages:
                graph[path].add(target)
                require(target in canonical_set or href.startswith('#'), 'Link to secondary URL', path + ' → ' + href)
            else:
                require((out / target.lstrip('/')).is_file(), 'Unknown internal URL', path + ' → ' + href)
            metrics['internal links'] += 1
        switches = [node for node in doc.find_all('a', href=True) if node.has_attr('data-lang')]
        require(len(switches) == 1 and route(switches[0]['href']) == translated, 'Missing link to translated page', path)
        for img in doc.find_all('img'):
            require(img.get('alt', '').strip(), 'Image without alternative text', path)
            require(img.get('src'), 'Image without src', path)
            for target in [img.get('src','')] + [part.strip().split()[0] for part in img.get('srcset','').split(',') if part.strip()]:
                if target.startswith('data:'):
                    continue
                dest = route(urljoin(DOMAIN + path, target))
                require((out / dest[1:]).is_file(), 'Missing image', path + ' → ' + dest)
            metrics['image elements'] += 1
        data = []
        for script in doc.find_all('script',type='application/ld+json'):
            try:
                result = json.loads(script.string)
                data.extend(result if isinstance(result, list) else [result])
            except (ValueError, TypeError):
                require(False, 'Unreadable JSON-LD', path)
        kinds = {item.get('@type'):item for item in data}
        require(len(kinds) == len(data), 'Duplicate schema type', path)
        company = kinds.get('Organization',{})
        require(company.get('logo') == DOMAIN + '/assets/logo.png' and (out/'assets/logo.png').is_file(),
                'Missing organization mark', path)
        org = company.get('contactPoint',{})
        require(org.get('telephone') == '+18557075283' and org.get('email') == 'info@skatestopper.ca',
                'Inconsistent structured contacts',path)
        if 'BreadcrumbList' in kinds:
            crumbs = kinds['BreadcrumbList']['itemListElement']
            require(route(crumbs[-1]['item']) == canonical and all(route(c['item']) in canonical_set for c in crumbs),
                    'Incorrect schema breadcrumb', path)
            metrics['breadcrumbs'] += 1
        if pair['section'].startswith('National '):
            service = kinds.get('Service',{})
            require(route(service.get('url','')) == canonical, 'Missing service or wrong service URL', path)
            require(service.get('image') == meta.get('og:image') and (out / route(service.get('image','')).lstrip('/')).is_file(),
                    'Missing or stale service image', path)
            metrics['service pages'] += 1
        if pair['section'] == 'Blog articles':
            article = kinds.get('Article',{})
            require(route(article.get('mainEntityOfPage','')) == canonical and article.get('inLanguage') == locale,
                    'Missing article metadata', path)
            metrics['articles'] += 1
        faq = kinds.get('FAQPage',{}).get('mainEntity',[])
        expected = [d for d in doc.main.find_all('details') if d.summary and '?' in visible(d.summary)]
        require(len(faq) == len(expected), 'FAQ count mismatch', path)
        if pair['section'].startswith('City and '):
            require(len(faq) == 3, 'Missing local FAQ', path)
        for item, shown in zip(faq, expected):
            q, a = normalized(item['name']), normalized(item['acceptedAnswer']['text'])
            require(q in visible(shown.summary) and a and a in visible(shown), 'Invisible FAQ schema text', path)
            require(not re.search(r'\b(?:skateboard-deterrents-for-|skate-stoppers\b|transit-authorities\b)', a),
                    'Slug in FAQ answer', path)
            metrics['FAQ pairs'] += 1
    for path,pair in pairs.items():
        canonical = pair['fr_path' if pages[path]['lang'] == 'fr-CA' else 'en_path']
        require(body_copy.get(path) == body_copy.get(canonical), 'Alias differs from primary page', path)
    required_selections = set()
    for path, item in pairs.items():
        if path == item['en_path'] and item['section'] == 'National product':
            for key in ('en_path', 'fr_path'):
                required_selections.add((pairs['/contact'][key], item[key].rsplit('/', 1)[-1]))
    require(required_selections == observed_selections,
            'Incorrect product quote links', str(sorted(required_selections ^ observed_selections)))
    for path,selection in required_selections:
        require(selection in quote_products.get(path, set()), 'Unavailable product selection', path + '?service=' + selection)
    metrics['localized quote choices'] = len(observed_selections)
    for path, target, anchor in fragments:
        require(anchor in ids.get(target, set()), 'Missing fragment target', path + ' → ' + target + '#' + anchor)
    metrics['fragment links'] = len(fragments)
    reached = set()
    todo = {'/', '/fr'}
    while todo:
        page = todo.pop()
        reached.add(page)
        todo.update(graph[page] - reached)
    for path in canonical_set - reached:
        require(False, 'Unreachable primary page', path)
    metrics['reachable primary pages'] = len(reached & canonical_set)
    print(', '.join(f'{count:,} {label}' for label,count in metrics.items()))
    if issues:
        for issue, count in issues.most_common():
            print(f'{count:,} × {issue} ({first[issue]})')
        raise SystemExit(1)
    print('Migration checks passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Generated publication folder with index.html and fr.html')
    audit(parser.parse_args().output)
