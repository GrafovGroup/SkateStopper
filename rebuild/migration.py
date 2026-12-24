"""Repair the captured search graph and recurring bilingual template mistakes.

Only the generated pages are changed. The original paths, data, and sitemap
remain in the archive. Run after page assembly, before serializing the soup.
"""
import csv
import json
from pathlib import Path
import re
from urllib.parse import urlsplit, urlunsplit

if __package__:
    from .migration_notes import CITY_NOTES, exposure
else:
    from migration_notes import CITY_NOTES, exposure

BASE = Path(__file__).resolve().parents[1]
CONTENT = BASE / 'archive' / 'content'


def _read(name):
    return json.loads((CONTENT / (name + '.json')).read_text(encoding='utf-8'))


CONFIG = _read('site-config')
HOST = CONFIG['domain']
ORIGIN = 'https://' + HOST
CONTACT = {'telephone': '+' + CONFIG['phoneRaw'], 'email': CONFIG['email']}
PHONE = CONTACT['telephone']
EMAIL = CONTACT['email']
BRAND = 'SkateStopper.ca'
ID = ORIGIN + '/#organization'
CITIES = _read('cities')
REGIONS = _read('provinces')
ITEMS = {v['slug']: v for v in _read('products') + _read('industries')}
FRENCH = {'Quebec City': 'Québec', 'Greater Sudbury': 'Grand Sudbury', 'Quebec': 'Québec'}
FRENCH.update({v['name']: v['nameFr'] for v in REGIONS.values() if v['name'] != v['nameFr']})
PAIRS, PRIMARY = {}, {}
with (BASE / 'docs/language-pairs.csv').open(encoding='utf-8') as handle:
    for row in csv.DictReader(handle):
        for key in ('en', 'fr'):
            target = row[key + '_path']
            for address in (target, row[key + '_secondary']):
                if address:
                    PAIRS[address] = (row['en_path'], row['fr_path'], row['section'])
                    PRIMARY[address] = target

# Discovery data and archived images use absolute URLs without a slash on the root.
with (BASE / 'docs/images.csv').open(encoding='utf-8') as handle:
    IMAGES = {i['path']: (i['width'], i['height']) for i in csv.DictReader(handle)}
for scene in ('ledge', 'rail', 'bench'):
    IMAGES[f'/assets/{scene}.webp'] = ('1920', '800')
    IMAGES[f'/assets/{scene}-sm.webp'] = ('840', '350')
with (BASE / 'docs/legacy-redirects.csv').open(encoding='utf-8') as handle:
    LEGACY = {i['path']: i['product_path'] for i in csv.DictReader(handle)}

FR_PHRASES = {
    'low': 'faible', 'moderate': 'modéré', 'high': 'élevé', 'very high': 'très élevé',
    'Key takeaways': 'Points clés', 'Key Takeaways': 'Points clés',
    'Industries': 'Secteurs', 'Nearby cities': 'Autres villes',
    'Villes voisines': 'Autres villes', 'Également dans ces villes.': 'Explorer une autre ville',
}
EN_PHRASES = {'Nearby cities': 'Other cities', 'Also serving these cities.': 'Explore another city'}
FR_UNITS = {'stud': 'plot', 'clamp': 'bride', 'anchor': 'ancrage', 'metre': 'mètre'}
PRICE = re.compile(r'\$(\d+)–\$(\d+) per (stud|clamp|anchor|metre) installed')
FRENCH_NAMES = re.compile(r'\b(' + '|'.join(map(re.escape, FRENCH)) + r')\b')
OLD_PHONE = re.compile(r'(?:\+?1?8557075283|\+118557075283|\+?1800SKTSTOP)', re.I)
OLD_DISPLAY = re.compile(r'\(855\) 70 - SKATE \(75283\)|1-800-SKT-STOP|\+118557075283')


def _url(path):
    return ORIGIN + (path if path != '/' else '')


def _text(tag):
    return ' '.join(tag.get_text(' ', strip=True).split())


def _french(text):
    text = FRENCH_NAMES.sub(lambda m: FRENCH[m[0]], text)
    text = PRICE.sub(lambda m: f'{m[1]} à {m[2]} $ CA par {FR_UNITS[m[3]]}, pose comprise', text)
    return text.replace('Key takeaways ', '')


def _links(soup):
    for link in soup.find_all('a', href=True):
        href = link['href']
        if href.startswith('tel:'):
            if OLD_PHONE.fullmatch(re.sub(r'[\s.()\-]', '', href[4:])):
                link['href'] = 'tel:' + PHONE
        elif href.startswith('mailto:quotes@skatestopper.ca'):
            link['href'] = href.replace('quotes@skatestopper.ca', EMAIL)
        elif href.startswith('/') or href.startswith(ORIGIN):
            ref = urlsplit(href)
            if ref.netloc and ref.netloc != HOST:
                continue
            clean = ref.path.rstrip('/') or '/'
            path = PRIMARY.get(clean) or LEGACY.get(clean)
            if path and path != ref.path:
                link['href'] = urlunsplit(ref._replace(path=path))


def _region_title(prov, fr):
    if fr:
        name = prov['nameFr']
        prefix = {
            'Manitoba': 'au ', 'Nouveau-Brunswick': 'au ', 'Nunavut': 'au ', 'Québec': 'au ',
            'Territoires du Nord-Ouest': 'aux ', 'Île-du-Prince-Édouard': 'à l’',
            'Terre-Neuve-et-Labrador': 'à ', 'Yukon': 'au ',
        }.get(name, 'en ')
        return 'Bloque-skate ' + prefix + name
    return 'Skate Stoppers in ' + ('the ' if prov['name'] == 'Northwest Territories' else '') + prov['name']


def city_example(city_key, fr):
    """A site-specific example for the 48 primary city guides in both languages."""
    return CITY_NOTES[city_key][bool(fr)]


def topic_faq(city_key, slug, fr):
    """Local project advice keyed by the English catalogue slug."""
    city = CITIES[city_key]
    city_name = _french(city['name']) if fr else city['name']
    topic = ITEMS[slug]['nameFr' if fr else 'nameEn']
    if fr:
        pairs = (
            (f'Quel acier inoxydable choisir à {city_name} ?', exposure(city, fr)),
            (f'Quel délai prévoir à {city_name} ?',
             f'Pour votre projet « {topic} », indiquez la quantité, le fini, la date visée et les heures d’accès. Demandez un délai distinct pour la livraison et la pose.'),
            (f'Que faut-il vérifier avant la pose à {city_name} ?',
             'Faites vérifier les dégagements, les zones de préhension et les parcours accessibles sur le plan du site. Le gestionnaire peut préciser les approbations et les documents requis.'),
        )
    else:
        pairs = (
            (f'Which stainless grade should I consider in {city_name}?', exposure(city, fr)),
            (f'How long does installation take in {city_name}?',
             f'When requesting a quote for “{topic}”, include quantities, finish, target date and access hours. Ask for separate delivery and installation dates.'),
            (f'What should I check before installation in {city_name}?',
             'Have the layout reviewed for clearances, hand grips and accessible routes. Ask the property manager which approvals and documents the site requires.'),
        )
    return pairs


def _language_copy(main, fr):
    if not main:
        return
    translations = FR_PHRASES if fr else EN_PHRASES
    for text in list(main.strings):
        if text.parent.name in ('script', 'style', 'code'):
            continue
        raw = text.strip()
        if not raw:
            continue
        fixed = translations.get(raw, raw)
        if fr:
            fixed = _french(fixed)
            if text.parent.name in ('dd', 'td', 'span'):
                fixed = re.sub(r'(?<=\d)\.(?=\d+(?:\s?(?:°C|m|M))$)', ',', fixed)
        fixed = OLD_DISPLAY.sub('1 855 707-5283' if fr else '1-855-707-5283', fixed)
        fixed = fixed.replace('quotes@skatestopper.ca', EMAIL)
        if fixed != raw:
            text.replace_with(text.replace(raw, fixed))
    if fr:
        for image in main.find_all('img',alt=True):
            image['alt'] = _french(image['alt'])


def _head(soup, path, fr, title, description):
    head = soup.head
    if not head:
        return
    en, french, _ = PAIRS[path]
    canonical = _url(PRIMARY[path])
    hrefs = {'en-ca': _url(en), 'fr-ca': _url(french), 'x-default': _url(en)}
    if head.title:
        if title:
            head.title.string = title + ' | ' + BRAND
        elif fr:
            head.title.string = _french(head.title.get_text())
    for link in head.find_all('link'):
        if 'canonical' in link.get('rel', ()):
            link['href'] = canonical
        elif 'alternate' in link.get('rel', ()):
            lang = link.get('hreflang', '').lower()
            if lang in hrefs:
                link['href'] = hrefs[lang]
    og = head.find('meta',property='og:image')
    size = IMAGES.get(urlsplit(og['content']).path) if og and og.has_attr('content') else None
    for meta in head.find_all('meta',content=True):
        field = meta.get('property', meta.get('name'))
        if field == 'og:url':
            meta['content'] = canonical
        if field in ('description','og:description','twitter:description'):
            if description:
                meta['content'] = description
            elif fr:
                meta['content'] = _french(meta['content'])
        if field in ('og:title','og:image:alt','twitter:title'):
            if title:
                meta['content'] = title
            elif fr:
                meta['content'] = _french(meta['content'])
        if size and field in ('og:image:width','og:image:height'):
            meta['content'] = size[field == 'og:image:height']


def _visible_faq(main):
    """Read visible disclosure text and ignore menus, filters and selectors."""
    if not main:
        return []
    questions = []
    for toggle in main.find_all('summary'):
        question = _text(toggle).rstrip(' +−')
        if '?' not in question or toggle.parent.name != 'details':
            continue
        fragments = []
        for sibling in toggle.next_siblings:
            if sibling.name in ('script', 'style', 'svg'):
                continue
            text = _text(sibling) if sibling.name else str(sibling).strip()
            if text:
                fragments.append(text)
        if fragments:
            questions.append({'@type': 'Question', 'name': question,
                              'acceptedAnswer': {'@type': 'Answer', 'text': ' '.join(fragments)}})
    return questions


def _service(path, fr, description, image):
    en, _, section = PAIRS[path]
    slug = en.strip('/')
    item = ITEMS[slug]
    name = item['nameFr' if fr else 'nameEn']
    if section == 'National industry':
        name = ('Bloque-skate – ' if fr else 'Skate stoppers for ') + name
    return {
        '@context': 'https://schema.org', '@type': 'Service',
        'name': name, 'description': description,
        'image': image,
        'provider': {'@id': ID}, 'areaServed': {'@type': 'Country', 'name': 'Canada'},
        'url': _url(PRIMARY[path]),
    }


def _schema(soup, path, fr, description):
    scripts = soup.find_all('script',type='application/ld+json')
    data = []
    for node in scripts:
        js = json.loads(node.string)
        data.extend(js if isinstance(js,list) else [js])
        node.decompose()
    org = {
        '@context': 'https://schema.org', '@type': 'Organization', '@id': ID,
        'name': BRAND, 'url': ORIGIN, 'logo': ORIGIN + '/assets/logo.png',
        'contactPoint': {
            '@type': 'ContactPoint', 'contactType': 'customer service', **CONTACT,
            'areaServed': 'CA', 'availableLanguage': ['English', 'French'],
        },
    }
    out = [org]
    main = soup.main
    section = PAIRS[path][2]
    for item in data:
        kind = item.get('@type')
        if kind in ('Organization','FAQPage','Service'):
            continue
        if kind == 'WebPage':
            if main and main.find('h1'):
                item['speakable'] = {'@type': 'SpeakableSpecification', 'cssSelector': ['h1']}
            else:
                item.pop('speakable', None)
            item['url'] = _url(PRIMARY[path])
        if kind == 'Article':
            item['inLanguage'] = 'fr-CA' if fr else 'en-CA'
            item['mainEntityOfPage'] = _url(PRIMARY[path])
            item['publisher'] = {'@id': ID}
            if fr and isinstance(item.get('author'), dict) and item['author'].get('jobTitle') == 'Engineering team':
                item['author']['jobTitle'] = 'Équipe technique'
        if kind == 'BreadcrumbList':
            for crumb in item['itemListElement']:
                if 'item' in crumb:
                    target = urlsplit(crumb['item']).path or '/'
                    crumb['item'] = _url(PRIMARY.get(target, target))
                if fr:
                    crumb['name'] = _french(crumb['name'])
            item['itemListElement'][-1]['item'] = _url(PRIMARY[path])
        out.append(item)
    if section in ('National product', 'National industry'):
        # Conflicting legacy offers must be confirmed before publishing price schema.
        social = soup.find('meta', property='og:image')
        image = social['content'] if social else ORIGIN + '/og-default.png'
        out.append(_service(path, fr, description, image))
    pairs = _visible_faq(main)
    if pairs:
        out.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': pairs})
    for obj in out:
        script = soup.new_tag('script',type='application/ld+json')
        script.string = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('<','\\u003c')
        (soup.head or soup).append(script)


def fix(path, soup):
    """Mutate a complete BeautifulSoup document, leaving the captured files intact."""
    if path not in PAIRS:
        return
    en, french, section = PAIRS[path]
    fr = PRIMARY[path] == french
    main = soup.main
    title = description = None
    if section == 'City hubs':
        name = CITIES[en[1:]]['name']
        if fr:
            name = _french(name)
        description = (f'Bloque-skate à {name}. Comparez les solutions pour rebords, mains courantes et bancs. Préparez une demande de soumission pour votre site.'
                       if fr else f'Skate stoppers in {name}. Compare options for ledges, handrails and benches and prepare a quote request for your site.')
    if section == 'Provinces and territories':
        title = _region_title(REGIONS[en[1:]], fr)
        description = (f'{title}. Comparez les options pour les rebords, les mains courantes et les bancs. Vérifiez les possibilités de livraison et de pose.'
                       if fr else f'{title}. Compare ledge, handrail and bench hardware and ask about shipping and installation for your community.')
    if section in ('National product', 'National industry'):
        label = ITEMS[en[1:]]['nameFr' if fr else 'nameEn']
        if section == 'National industry':
            description = (f'{label} au Canada. Comparez les bloque-skate pour les bancs, les rebords et les mains courantes. Préparez votre demande de soumission.'
                           if fr else f'Skate stoppers for {label} in Canada. Compare options for benches, ledges and handrails and plan your quote request.')
        else:
            description = (f'{label} au Canada. Comparez les matériaux, les finis et les options de fixation pour votre projet. Demandez une soumission.'
                           if fr else f'{label} in Canada. Compare materials, finishes and fixing options for your project and request a quote.')
    _language_copy(main, fr)
    _head(soup, path, fr, title, description)
    _links(soup)
    _schema(soup, path, fr, description)


def discovery(outdir):
    """Keep all archived sitemap URLs, removing stale timestamps and Next-only rules."""
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    archived = BASE / 'site'
    robots = (archived/'robots.txt').read_text(encoding='utf-8').replace('Disallow: /_next\n', '')
    sitemap = re.sub(r'<lastmod>[^<]+</lastmod>\s*', '', (archived/'sitemap.xml').read_text(encoding='utf-8'))
    # Include every primary, indexable route while preserving the archived order.
    listed = set(re.findall(r'<loc>([^<]+)</loc>', sitemap))
    with (BASE/'docs/pages.csv').open(encoding='utf-8') as handle:
        extra = [_url(row['path']) for row in csv.DictReader(handle)
                 if row['page_kind'] == 'content' and row['noindex'] == 'False'
                 and PRIMARY[row['path']] == row['path'] and _url(row['path']) not in listed]
    sitemap = sitemap.replace('</urlset>', ''.join(f'<url>\n<loc>{loc}</loc>\n</url>\n' for loc in extra) + '</urlset>')
    (out/'robots.txt').write_text(robots, encoding='utf-8')
    (out/'sitemap.xml').write_text(sitemap, encoding='utf-8')
    def listing(fr, product):
        items = [(item['nameFr' if fr else 'nameEn'], PAIRS['/' + slug][fr])
                 for slug, item in ITEMS.items() if ('priceRange' in item) == product]
        return '\n'.join(f'  - [{label}]({ORIGIN}{target})' for label, target in items)

    llms = f"""# {BRAND}

> Skate stoppers for Canadian public spaces and commercial properties. The products are architectural deterrents for skateboard grinding on ledges, benches and handrails. Roller-skate parts are outside this catalogue.

## English

- [Products]({ORIGIN}/products)
{listing(False, True)}
- [Industries]({ORIGIN}/industries)
{listing(False, False)}
- [Cities]({ORIGIN}/cities)
- [Frequently asked questions]({ORIGIN}/faq)
- [Request a quote]({ORIGIN}/contact)

## Français

Les bloque-skate limitent les glisses de planche à roulettes sur les rebords, les bancs et les mains courantes des espaces publics et commerciaux au Canada.

- [Produits]({ORIGIN}/fr/produits)
{listing(True, True)}
- [Secteurs]({ORIGIN}/fr/secteurs)
{listing(True, False)}
- [Villes]({ORIGIN}/fr/villes)
- [Questions fréquentes]({ORIGIN}/fr/faq)
- [Demander une soumission]({ORIGIN}/fr/nous-joindre)

## Contact

- {EMAIL}
- {PHONE}
- [Sitemap / Plan du site]({ORIGIN}/sitemap.xml)
"""
    (out/'llms.txt').write_text(llms, encoding='utf-8')
