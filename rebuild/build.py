#!/usr/bin/env python3
"""Build both languages and every successful archive route from versioned inputs."""
from pathlib import Path
import argparse, csv, json, shutil, re
from functools import lru_cache
from zipfile import ZipFile
from urllib.parse import parse_qs, urlsplit
from bs4 import BeautifulSoup
import editorial, solutions, migration
from components import (ARROW, SECTORS, SURFACES, ARTICLES, GUIDES,
                        CITIES, REGIONS, ITEMS, PAIRS, esc, url, label, jump, header, footer,
                        quote, picture, visual, eyebrow, home_hero, finder, form)
from migration_notes import CONTEXT, PLACES, exposure, TOPICS

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
ORIGIN='https://skatestopper.ca'
with (ROOT/'docs/pages.csv').open(encoding='utf-8') as csvfile:
    RECORDS={r['path']:r for r in csv.DictReader(csvfile)}
assert RECORDS.keys()==PAIRS.keys()
VERIFICATION=''.join(re.findall('<meta name="google-site-verification"[^>]+>',(ROOT/'site/index.html').read_text()))

def ld(data):
    return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org',**data},ensure_ascii=False).replace('</','<\\/')+'</script>'

def prepare(out):
    out.mkdir(exist_ok=True,parents=True)
    for f in ['images','manifest.webmanifest']:
        source=ROOT/'site'/f
        if source.is_dir(): shutil.copytree(source,out/f,dirs_exist_ok=True)
        else: shutil.copy2(source,out/f)
    shutil.copytree(HERE/'assets',out/'assets',dirs_exist_ok=True)
    for name in ['favicon.svg','favicon.ico','og-default.png']:
        shutil.copy2(HERE/'brand'/name,out/name)
    # Keep responsive media independent of the retired image optimization service.
    for row in map(json.loads,(ROOT/'archive/responses.jsonl').read_text().splitlines()):
        file,_,entry=row['path'].partition('!')
        if not entry:continue
        query=parse_qs(urlsplit(row['url']).query)
        if query.get('w')!=['640']:continue
        src=query['url'][0]
        assert re.fullmatch(r'/images/[a-z0-9/-]+\.webp',src)
        dest=out/'small'/src[1:]
        dest.parent.mkdir(parents=True,exist_ok=True)
        with ZipFile(ROOT/file) as z: dest.write_bytes(z.read(entry))
    app=json.loads((ROOT/'site/manifest.webmanifest').read_text())
    app.update(name="SkateStopper.ca",short_name="SkateStopper.ca",description="Skate stoppers for public spaces · Bloque-skate pour espaces publics")
    (out/'manifest.webmanifest').write_text(json.dumps(app,ensure_ascii=False))
    (out/'fr').mkdir(exist_ok=True)
    # Remove only the obsolete generated rule from earlier local builds.
    obsolete=out/'fr/.htaccess'
    if obsolete.is_file() and obsolete.read_text().startswith('# Install as /fr/.htaccess. The parent handles all rewrites.'):
        obsolete.unlink()
    shutil.copy2(HERE/'hosting/.htaccess',out/'.htaccess')
    migration.discovery(out)

def cards(keys,fr,kind=''):
    result=''
    for k in keys:
        name=label('/'+k,fr)
        pic=picture(visual(k,fr)[0])
        result+=jump('/'+k,fr,f'<div>{pic}</div><span>{esc(name)}{ARROW}</span>', 'card')
    return f'<div class="cards {kind}">{result}</div>'

def block(content,cls=''):
    return f'<section class="block {cls}"><div class="wrap">{content}</div></section>'

def row(title,link=''):
    return f'<div class="bar"><h2>{esc(title)}</h2>{link}</div>'

def linkpath(path,fr,name):
    return jump(path,fr,esc(name)+ARROW,'text-link')

def lines(paths,fr):
    return '<div class="lines">'+''.join(jump(p,fr,esc(label(p,fr))+ARROW) for p in paths)+'</div>'

def resources(fr,articles=True):
    paths=ARTICLES if articles else GUIDES
    title=(['Field notes','Carnet de terrain'] if articles else ['Product guides','Guides des produits'])[fr]
    if articles:
        pics=[SURFACES[2],SECTORS[-1],SURFACES[1],SURFACES[3]]
        body='<div class="cards four">'+''.join(jump(p,fr,'<div>'+picture(visual(pics[i],fr)[0])+'</div><span>'+esc(editorial.heading(p,fr))+ARROW+'</span>','card') for i,p in enumerate(paths))+'</div>'
    else:
        body='<div class="lines">'+''.join(jump(p,fr,esc(editorial.heading(p,fr))+ARROW) for p in paths)+'</div>'
    return block(row(title)+body,'' if articles else 'muted')

def sectors(fr):
    return block(eyebrow('Industries','Secteurs',fr)+row(['Where it works','Les milieux à protéger'][fr],
                 linkpath('/industries',fr,['All industries','Tous les secteurs'][fr]))+cards([SECTORS[i] for i in (0,2,3)],fr),'muted')

def citybar(fr,slug=None):
    names=['toronto','montreal','vancouver','calgary','ottawa','edmonton','quebec-city','halifax']
    paths=['/'+n+('/'+slug if slug else '') for n in names]
    links='<div class="places">'+''.join(jump(p,fr,esc(label('/'+n,fr))) for n,p in zip(names,paths))+'</div>'
    return block(f'''<div class="coast"><div>{eyebrow("Service areas","Zones desservies",fr)}
      <h2>{['From coast to coast','D’un océan à l’autre'][fr]}<em>.</em></h2>
      <p>{['Explore local planning guides for 48 Canadian cities. Tell us your location to check delivery and installation options.','Consultez nos guides pour 48 villes canadiennes. Précisez votre localité pour vérifier les options de livraison et de pose.'][fr]}</p>
      {linkpath('/cities',fr,['Explore all locations','Voir toutes les villes'][fr])}</div>{links}</div>''','ink')

def directory(fr, region=None):
    keys=[region] if region else sorted(REGIONS,key=lambda x:label('/'+x,fr))
    result=''
    if not region:
        result=f'''<div class="search"><label>{['Find a city or province','Trouver une ville ou une province'][fr]}
         <input type="search" id="filter" placeholder="{['Try Vancouver','Exemple : Montréal'][fr]}"></label>
         <span aria-live="polite" id="result-count"></span></div>'''
    for key in keys:
        name=label('/'+key,fr)
        cities=sorted(REGIONS[key]['cities'],key=lambda c:label('/'+c,fr))
        more=linkpath('/'+key,fr,['Regional guide','Guide régional'][fr]) if not region else ''
        if cities:
            result+=f'<div class="province" data-name="{esc(name)}">'+row(name if not region else ['City guides','Guides des villes'][fr],more)+cards(cities, fr,'four')+'</div>'
        else:
            result+=f'<div class="province" data-name="{esc(name)}">'+row(name if not region else ['Project location','Lieu du projet'][fr],more)+'<p>'+['For remote sites, provide your community and any seasonal access or freight constraints. Ask about delivery and installation before planning work.', 'Pour un site éloigné, précisez la localité et les contraintes saisonnières de transport ou d’accès. Vérifiez les possibilités de livraison et de pose avant de planifier les travaux.'][fr]+'</p></div>'
    return block(result)

def local(city,fr,k=None):
    name=label('/'+city,fr)
    _,setting=PLACES[city]
    prov=CITIES[city]['province']
    context=CONTEXT[setting][fr] if k else migration.city_example(city,fr)
    title=['Planning your project in '+name,'Préparer votre projet à '+name][fr]
    intro=TOPICS[k][fr] if k else ['Start with a photo of each worn section and a measurement of the exposed edge. Keep the locations separate so that materials and quantities can be compared.', 'Prenez une photo de chaque section usée et mesurez le rebord exposé. Distinguez les emplacements pour comparer les matériaux et les quantités.'][fr]
    ref=['Application illustration','Illustration d’une application'][fr]
    guide=linkpath('/'+k,fr,label('/'+k,fr)) if k else linkpath('/'+prov,fr,label('/'+prov,fr))
    body=block(f'''<div class="regional"><div>{eyebrow("Site planning","Planification",fr)}
    <h2>{esc(title)}</h2><p>{esc(intro)}</p><p>{esc(context)}</p>{guide}</div>
    <figure>{picture(visual(city,fr)[0] if k else '/assets/ledge.webp')}
    <figcaption>{esc(name) if k else ref} · {['Illustrative image','Image à titre indicatif'][fr]}</figcaption></figure></div>''')
    if k:
        faq=''.join('<details><summary>'+esc(q)+'</summary><p>'+esc(a)+'</p></details>' for q,a in migration.topic_faq(city,k,fr))
        body+=block('<div class="prose">'+row(['Common questions','Questions fréquentes'][fr])+faq+'</div>','muted')
    else:
        body+=block('<div class="prose">'+row(['Weather and maintenance','Climat et entretien'][fr])+'<p>'+esc(exposure(CITIES[city],fr))+'</p></div>','muted')
    body+=block(row(['Explore '+name,'Explorer '+name][fr])+'<div class="lines">'+''.join(jump('/'+city+'/'+s,fr,esc(label('/'+s,fr))+ARROW) for s in SURFACES+SECTORS if s!=k)+'</div>')
    return body

def banner(fr, title, desc, pic, parent, k):
    trail=jump('/',fr)
    if parent!='/':trail+=' / '+jump(parent,fr)
    return f'''<section class="subhero"><div class="wrap">
      <div><nav class="crumb" aria-label="{['Breadcrumb','Fil d’Ariane'][fr]}">{trail}</nav>
      <h1>{esc(title)}</h1><p>{esc(desc)}</p>{quote(fr,k,text=['Request a quote','Demander une soumission'][fr])}</div>
      {picture(*pic,eager=True)}</div></section>'''

def bottom(fr,k):
    return block(f'''<div class="bar"><h2>{['Tell us about your project','Parlez-nous de votre projet'][fr]}<em>.</em></h2>
      {quote(fr,k,text=['Request a quote','Demander une soumission'][fr])}</div>''','ink end')

@lru_cache(maxsize=1600)
def content(en,fr):
    slug=en[1:]
    title,desc='',''
    pic=visual(SURFACES[1],fr)
    parent='/'
    service=None
    text=''
    t=lambda a,b:b if fr else a
    if en=='/':
        title=t('Skate Stoppers for Public Spaces in Canada','Bloque-skate pour espaces publics au Canada')
        desc=t('Protect ledges, benches and handrails with stainless steel skate stoppers. Compare hardware by surface and request supply and installation in Canada.','Protégez les rebords, les bancs et les mains courantes avec des bloque-skate en inox. Comparez les produits et demandez une soumission au Canada.')
        main=home_hero(fr)+finder(fr)+sectors(fr)+citybar(fr)+form(fr,True)
    elif en=='/contact':
        title=t('Request a quote','Demander une soumission')
        desc=t('Request pricing for skate deterrents. Include your city, surface material and the size of your project.','Demandez un prix pour des bloque-skate. Indiquez la ville, le matériau et les dimensions de votre projet.')
        main=form(fr)
        pic=visual(SURFACES[3],fr)
    else:
        if en=='/products':
            title=t('Skate stopper products','Nos bloque-skate')
            desc=t('Compare low-profile hardware for stone, concrete, wood and metal. Start with the edge you need to protect.','Comparez la quincaillerie discrète pour la pierre, le béton, le bois et le métal. Choisissez le rebord à protéger.')
            text=block(row(t('All products','Tous les produits'))+cards(SURFACES,fr))+resources(fr,False)
        elif en=='/industries':
            title=t('Industries we serve','Les secteurs desservis')
            desc=t('Find skate deterrents suited to how people sit, walk and gather on your property.','Adaptez les bloque-skate à la manière dont les gens se déplacent, s’assoient et se rassemblent sur votre site.')
            pic=visual(SECTORS[0],fr)
            text=block(row(t('Browse by industry','Explorer les secteurs'))+cards(SECTORS,fr))
        elif en=='/cities':
            title=t('Skate stoppers across Canada','Bloque-skate au Canada')
            desc=t('Explore local guides for 48 cities across Canada, or choose a province or territory to plan a project.','Consultez les guides de 48 villes canadiennes ou choisissez une province ou un territoire pour planifier un projet.')
            pic=visual('montreal',fr)
            text=directory(fr)
        elif en=='/blog':
            title=t('Guides and articles','Guides et articles')
            desc=t('How to compare hardware, document an existing site and plan for winter maintenance.','Comment comparer les pièces, documenter les lieux et planifier l’entretien hivernal.')
            pic=visual(SURFACES[2],fr)
            text=resources(fr)+resources(fr,False)
        elif slug in REGIONS:
            parent='/cities'
            reg=REGIONS[slug]; title=migration._region_title(reg,fr)
            desc=t('Check shipping, installation access and the material of each surface before requesting a quote.','Vérifiez les conditions de livraison, l’accès pour la pose et le matériau de chaque surface à protéger.')
            if reg['cities']:pic=visual(reg['cities'][0],fr)
            text=directory(fr,slug)+finder(fr)
        elif slug in CITIES or slug.partition('/')[0] in CITIES:
            city,_,key=slug.partition('/')
            name=label('/'+city,fr)
            parent='/'+city if key else '/'+CITIES[city]['province']
            pic=visual(key or city,fr)
            title=(label('/'+key,fr) if key else t('Skate stoppers','Bloque-skate'))+t(' in ',' à ')+name
            desc=t(f'Plan a project in {name}. Compare edge profiles, materials and access for installation before choosing a fitting.',f'Planifiez votre projet à {name}. Comparez les profils, les matériaux et les conditions d’accès avant de choisir la pièce.')
            if key:
                title+=", "+label('/'+CITIES[city]['province'],fr)
                desc=title+'. '+t('Find out what to measure, which surfaces to photograph and what to include in a quote request.','Découvrez les mesures à prendre, les surfaces à photographier et les détails à inclure dans votre demande.')
                if key in SURFACES:service=key
            text=local(city,fr,key or None)
        elif slug in ITEMS:
            prod=slug in SURFACES
            parent='/products' if prod else '/industries'
            title=label(en,fr)
            desc=TOPICS[slug][fr]
            pic=visual(slug,fr)
            if prod: service=slug
            text=solutions.render(en,fr)+block(row(t('Related products','Produits connexes'))+cards([s for s in SURFACES[1:]+SURFACES[:1] if s!=slug][:3],fr),'muted')+citybar(fr,slug)
        elif en in editorial.PATHS:
            title,desc=editorial.heading(en,fr),editorial.description(en,fr)
            if en in ARTICLES or en in GUIDES:parent='/blog'
            if 'handrail' in en:pic=visual(SURFACES[2],fr)
            if 'bench' in en or en=='/about':pic=visual(SURFACES[3],fr)
            if 'heritage' in en:pic=visual(SECTORS[-1],fr)
            text=editorial.render(en,fr)
            if en in ARTICLES or en in GUIDES:text+=block(linkpath('/blog',fr,t('All guides and articles','Tous les guides et articles')),'muted')
        else: raise KeyError(en)
        intro=desc[len(title)+2:] if desc.startswith(title+'. ') else desc
        main=banner(fr,title,intro,pic,parent,service)+text+bottom(fr,service)
    return title,desc,pic[0],parent,main

def metadata(path, en, fr, title, desc, photo, parent):
    rec=RECORDS[path]
    canon=ORIGIN+migration.PRIMARY[path]
    locale=rec['lang']
    headline=title
    if en[1:] in ITEMS and en[1:] in SECTORS:
        title=(('Bloque-skate pour ' if fr else 'Skate Stoppers for ')+title)
    if en in ('/about','/faq','/industries','/products') or (en in GUIDES and en!='/skateboard-stoppers'):
        title=RECORDS[migration.PRIMARY[path]]['title'].split(' | ')[0]
    if en=='/contact':title=['Skate Stoppers – Contact and Quote Requests','Bloque-skate – Contact et soumissions'][fr]
    if en=='/blog':title=['Skate Stopper Guides – Specifications and Climate','Guides sur les bloque-skate – climat et choix du matériel'][fr]
    w,h=migration.IMAGES.get(photo,('1920','800'))
    tags=f'''<title>{esc(title)} | SkateStopper.ca</title>
    <meta name="description" content="{esc(desc)}"><meta name="robots" content="{esc(rec['robots'])}">
    <link rel="canonical" href="{canon}"><link rel="alternate" hreflang="en-CA" href="{ORIGIN+en}">
    <link rel="alternate" hreflang="fr-CA" href="{ORIGIN+url(en,True)}"><link rel="alternate" hreflang="x-default" href="{ORIGIN+en}">
    <meta property="og:site_name" content="SkateStopper.ca"><meta property="og:type" content="{rec['og_type'] or 'website'}">
    <meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
    <meta property="og:url" content="{canon}"><meta property="og:locale" content="{locale.replace('-','_')}">
    <meta property="og:image" content="{ORIGIN+photo}"><meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}"><meta property="og:image:alt" content="{esc(title)}">
    <meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}">
    <meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{ORIGIN+photo}">'''
    if rec['googlebot']:tags+='<meta name="googlebot" content="'+esc(rec['googlebot'])+'">'
    tags+=VERIFICATION
    if en=='/':
        tags+=ld({'@type':'WebSite','url':ORIGIN,'name':'SkateStopper.ca','inLanguage':['en-CA','fr-CA']})
    else:
        trail=['/']+([parent] if parent!='/' else [])+[en]
        tags+=ld({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':i+1,'name':headline if p==en else label(p,fr),'item':ORIGIN+url(p,fr)} for i,p in enumerate(trail)]})
    if en in ARTICLES:
        article={'@type':'Article','headline':headline,'image':ORIGIN+photo,'author':{'@id':migration.ID}}
        if rec['post_date']:article['datePublished']=rec['post_date']
        tags+=ld(article)
    else:tags+=ld({'@type':'WebPage','inLanguage':locale,'name':title,'url':canon})
    return tags

def document(fr,switch,head,main,city='',product=''):
    return f'''<!doctype html><html lang="{'fr' if fr else 'en'}-CA"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link rel="preload" href="/assets/barlowcondensed700.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="/assets/inter400.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="/assets/style.css"><link rel="icon" type="image/svg+xml" href="/favicon.svg">
    <link rel="manifest" href="/manifest.webmanifest"><noscript><style>@media(max-width:1020px){{.row{{flex-wrap:wrap;height:auto;padding-block:12px}}.menu-open{{display:none!important}}#nav{{display:flex;order:3;position:static;gap:14px;padding:8px 0;font-size:14px;flex-wrap:wrap;box-shadow:none}}#nav .mob-only{{display:none!important}}#nav>a,#nav summary{{border:0;width:auto}}}}</style></noscript>{head}<script src="/assets/site.js" defer></script></head>
    <body data-city="{esc(city)}" data-city-name="{esc(label('/'+city,fr)) if city else ''}" data-product="{product}">{header(fr,switch)}<main id="main">{main}</main>{footer(fr)}</body></html>'''

def page(path):
    en,french,_=PAIRS[path]
    fr=path.startswith('/fr/') or path=='/fr'
    title,desc,pic,parent,main=content(en,fr)
    key=en[1:].split('/')[0]
    service=en.rsplit('/',1)[-1]
    html=document(fr,en if fr else french,metadata(path,en,fr,title,desc,pic,parent),main,key if key in CITIES else '',SURFACES.index(service) if service in SURFACES else '')
    soup=BeautifulSoup(html,'lxml')
    migration.fix(path,soup)
    return str(soup)

def notfound(fr):
    title=['Page not found','Page introuvable'][fr]
    return document(fr,url('/',not fr),f'<title>{title} | SkateStopper.ca</title><meta name="robots" content="noindex">',
      block(f'<h1>{title}<em>.</em></h1>'+linkpath('/',fr,['Back to home','Retour à l’accueil'][fr]),'error'))

def render(path):
    dest=OUT/((path[1:] or 'index')+'.html')
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(page(path),encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=HERE/'dist')
    p.add_argument('--only',nargs='+',help='Rebuild only listed paths')
    p.add_argument('--jobs',type=int,default=4)
    opts=p.parse_args()
    OUT=opts.out.resolve()
    if OUT.exists() and any(OUT.iterdir()) and OUT!=HERE/'dist' and not opts.only:
        p.error('Choose an empty build destination')
    prepare(OUT)
    paths=opts.only or list(PAIRS)
    for fr in (True,False):
        (OUT/('fr/404.html' if fr else '404.html')).write_text(notfound(fr),encoding='utf-8')
    if opts.jobs==1 or len(paths)<20:
        for path in paths:render(path)
    else:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(opts.jobs) as pool:pool.map(render,paths,16)
    print(f'Built {len(paths)} page paths plus two error pages in {OUT}')
