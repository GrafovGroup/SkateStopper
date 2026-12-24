"""Shared bilingual parts. Path constants always use the primary English route."""
from html import escape as esc
from migration import PAIRS, ITEMS, CITIES, REGIONS, CONTACT, _french
from migration_notes import TOPICS

SURFACES = [k for k in ITEMS if 'priceRange' in ITEMS[k]]
SECTORS = [k for k in ITEMS if k not in SURFACES]
GUIDES = sorted({r[0] for r in PAIRS.values() if r[2]=='Specialty guides'})
ARTICLES = sorted({r[0] for r in PAIRS.values() if r[2]=='Blog articles'})
NAMES = [('Skate stoppers', 'Bloque-skate'), ('Ledges & walls','Rebords et murs'), ('Handrails','Mains courantes'), ('Benches','Bancs'), ('Concrete','Béton'), ('Sidewalks','Trottoirs')]
SCENES = ('ledge','rail','bench')
MATERIALS = [('Concrete','Béton'),('Stone','Pierre'),('Metal','Métal'),('Wood','Bois'),('Other / unsure','Autre ou à préciser')]
SCENE_ALT = [
('Example of a stainless steel skate stopper on a granite ledge overlooking Toronto','Exemple de bloque-skate en inox sur un rebord en granit à Toronto'),
('Illustrated fitting around a round metal railing','Illustration d’une bride sur une rampe ronde en métal'),
('Illustrated stainless steel fitting at the edge of a wooden park bench','Illustration d’une pièce en inox sur le bord d’un banc en bois')]
LABELS = {'/':('Home','Accueil'),'/products':('Products','Produits'),'/industries':('Industries','Secteurs'),'/cities':('Locations','Villes'),'/about':('About','À propos'),'/contact':('Contact','Contact'),'/faq':('FAQ','FAQ'),'/blog':('Guides & articles','Guides et articles'),'/privacy':('Privacy','Confidentialité'),'/terms':('Terms','Conditions')}
ARROW = '<svg aria-hidden="true" viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>'
DOWN = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="m3 6 5 5 5-5"/></svg>'
LEAF = '<svg width="25" height="25" aria-hidden="true" viewBox="0 0 48 48" fill="currentColor"><path d="m24 1 4.1 8.7 5.1-2.5-2.3 13.3 6.4-6.3 1.4 4.2 8.1-1.6-2.9 8.1 3.5 1.9-12.7 10 1.2 4.7-11.1-1.8.5 7.3h-2.6l.5-7.3-11.1 1.8 1.2-4.7L.6 26.8l3.5-1.9-2.9-8.1 8.1 1.6 1.4-4.2 6.4 6.3-2.3-13.3 5.1 2.5z"/></svg>'
MARK = '<svg aria-hidden="true" viewBox="0 0 52 42" width="52" height="42" fill="#df2427"><path d="M14 0H52l-7 10H19l-3 5h21l-7 10H0L11 7z"/><path d="M23 17h29L36 42H0l7-10h24l3-5H16z"/></svg>'
PHONE = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M4 3h5l1.3 5.3-2.1 2.1a15 15 0 0 0 5.4 5.4l2.1-2.1L21 15v5c0 .7-.5 1.2-1.2 1.2a18 18 0 0 1-17-17C2.8 3.5 3.3 3 4 3z"/></svg>'
# Isometric drawings highlight the edge that needs protection.
DRAWINGS = [
'<path d="m5 23 40-19 22 10v19L27 53 5 42zM5 23l22 11 40-20M27 34v19M12 31v7l9 4v-7"/><path class="pin" d="m31 21 6-3 11 5v9l-6 3v-9z"/>',
'<path d="M9 38V26q0-5 5-8l26-13q4-2 8 1l13 7q3 2 3 6v21M16 41V26q0-3 3-4l25-13 15 8v26M35 14v27m5-29v27M4 40l8 4 9-4m10 0 6 3 7-4m10 3 8 4 6-4"/><path class="pin" d="M24 13q6-2 8 4l-5 2q-2-5-7-4z"/>',
'<path d="m4 29 41-20 21 10-41 20zM4 29v5l21 10 41-20v-5M25 39v5M11 32l41-20M18 36l41-20M12 38v7l10 5v-8m28-10v4l9 4v-13M4 25V12L45 2v7M4 18l28-7"/><path class="pin" d="m29 30 5-3 8 4v6l-5 3v-6z"/>',
'<path d="M5 20 38 4l29 14v19L34 53 5 39zM5 20l29 14 33-16M34 34v19m8-17v3m8 2v-2m9-9v3M13 31l1 1m10 6v-2m-6 3 1 1"/><path class="pin" d="M29 18q0-5 7-5t7 5v4q0 4-7 4t-7-4zm0 0q7 6 14 0"/>',
'<path d="M3 27 44 7l25 12v6L28 46 3 33zM3 27l25 13 41-21M28 40v6m-12-25 25 12m-10-19 25 12M9 30l41-20"/><path class="pin" d="m26 31 18-9 5 3-18 9z"/>']
def drawing(i):
    return f'<svg class="draft" aria-hidden="true" viewBox="0 0 72 56" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">{DRAWINGS[i-1]}</svg>'

def url(en, fr):
    return PAIRS[en][int(fr)]

def label(en, fr):
    if en in LABELS: return LABELS[en][fr]
    k = en[1:]
    if k in CITIES: return _french(CITIES[k]['name']) if fr else CITIES[k]['name']
    if k in REGIONS: return REGIONS[k]['nameFr' if fr else 'name']
    return ITEMS[k]['nameFr' if fr else 'nameEn']

def jump(en, fr, text=None, cls=''):
    return f'<a class="{cls}" href="{url(en,fr)}">{text or esc(label(en,fr))}</a>'

def quote(fr, k=None, cls='primary', text=None):
    target = url('/contact',fr)
    if k in SURFACES:
        target += '?service=' + ITEMS[k]['slugFr' if fr else 'slug']
    title = text or ('Soumission' if fr else 'Get a quote')
    return f'<a class="btn {cls}" data-quote href="{target}">{title} {ARROW}</a>'

def logo(fr):
    return jump('/',fr,MARK+'<span>SkateStopper<span>.ca</span></span>','wordmark')

def tel(fr):
    return f'<a class="tel" href="tel:{CONTACT["telephone"]}">{PHONE}{"1 855 707-5283" if fr else "1-855-707-5283"}</a>'

def header(fr, switch):
    def menu(title,items):
        return f'<details class="dropdown"><summary>{title}{DOWN}</summary><div>{items}</div></details>'
    prod = jump('/products',fr,['All products','Tous les produits'][fr])+''.join(jump('/'+k,fr,NAMES[i][fr]) for i,k in enumerate(SURFACES))
    sectors = jump('/industries',fr,['All industries','Tous les secteurs'][fr])+''.join(jump('/'+k,fr) for k in SECTORS)
    resources = jump('/blog',fr)+jump('/faq',fr)
    return f'''<a class="skip" href="#main">{['Skip to content','Aller au contenu'][fr]}</a>
    <header class="top"><div class="wrap row">{logo(fr)}
    <nav id="nav" aria-label="{['Main','Principale'][fr]}">
    {menu(LABELS['/products'][fr],prod)}{menu(LABELS['/industries'][fr],sectors)}{jump('/cities',fr)}
    {menu(['Resources','Ressources'][fr],resources)}{jump('/about',fr)}<div class="mob-only">{jump('/contact',fr)}{tel(fr)}</div></nav>
    <div class="actions"><a class="language" data-lang href="{switch}" lang="{'en' if fr else 'fr'}" aria-label="{'English' if fr else 'Français'}">{'EN' if fr else 'FR'}</a>{quote(fr)}
    <button class="menu-open mob-only" type="button" aria-controls="nav" aria-expanded="false" aria-label="Menu"><i></i><i></i><i></i></button></div></div></header>'''

def footer(fr):
    groups = [(LABELS['/products'][fr], ''.join(jump('/'+k,fr,NAMES[i][fr]) for i,k in enumerate(SURFACES))),
      (LABELS['/industries'][fr],''.join(jump('/'+k,fr) for k in SECTORS)),
      (['Explore','Explorer'][fr],''.join(jump(p,fr) for p in ['/products','/industries','/cities','/blog','/faq','/about','/contact']))]
    links = ''.join(f'<div><b>{title}</b>{items}</div>' for title,items in groups)
    return f'''<footer><div class="wrap"><div class="foot-grid"><div>{logo(fr)}
    <div class="foot-contact">{tel(fr)}<a href="mailto:{CONTACT['email']}">{CONTACT['email']}</a></div></div>{links}</div>
    <div class="fine"><span>© SkateStopper.ca</span><span>{['Images illustrate possible applications. Confirm details before ordering.','Images à titre indicatif. Confirmez les détails avant de commander.'][fr]}</span>
    {jump('/privacy',fr)}{jump('/terms',fr)}</div></div></footer>'''

def picture(src, alt='', eager=False, cls=''):
    srcset=''
    if src.startswith('/assets/') and src.endswith('.webp'):
        srcset=f' srcset="{src[:-5]}-sm.webp 840w, {src} 1920w" sizes="(max-width: 740px) 100vw, {("100vw" if "scene" in cls else "65vw")}"'
    elif src.startswith('/images/'):
        srcset=f' srcset="/small{src} 640w, {src} 1440w" sizes="(max-width: 740px) 100vw, {("52vw" if eager else "30vw")}"'
    mode = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="{cls}" alt="{esc(alt)}" src="{src}"{srcset} decoding="async" {mode}>'

def visual(k, fr):
    if k in SURFACES[1:4]:
        i=SURFACES.index(k)-1
        return '/assets/'+SCENES[i]+'.webp', SCENE_ALT[i][fr]
    if k in CITIES:
        return f'/images/cities/{k}-hero.webp',label('/'+k, fr)
    typ = 'products' if k in SURFACES else 'industries'
    return f'/images/{typ}/{k}.webp', (['Example','Exemple'][fr]+' · '+label('/'+k,fr))

def eyebrow(en,frtext,fr):
    return '<span class="kicker">'+esc(frtext if fr else en)+'</span>'

def scene_controls(fr):
    prev,nxt,caption = ('Précédente','Suivante','Voir le produit') if fr else ('Previous','Next','View product')
    return f'''<div class="controls"><button type="button" class="ring prev" aria-label="{prev}">{ARROW}</button>
    <div class="count"><span>01</span><i></i>03</div>
    <button type="button" class="ring next" aria-label="{nxt}">{ARROW}</button></div>'''

def home_hero(fr):
    title = 'Bloque-skate<br>pour espaces publics' if fr else 'Skate stoppers<br>for public spaces'
    sub = ('Protégez les rebords, les mains courantes et les bancs avec des dissuasifs discrets en acier inoxydable.' if fr else
           'Discreet stainless steel hardware that protects ledges, handrails and benches from skateboard damage.')
    images = ''.join(picture(*visual(k,fr), eager=(i==0),cls='scene'+(' active' if i==0 else '')) for i,k in enumerate(SURFACES[1:4]))
    link = ['Explore products','Voir les produits'][fr]
    slides = ''.join(f'<a class="scene-link" href="{url("/"+k,fr)}" {"hidden" if i>0 else ""}>{NAMES[i+1][fr]} {ARROW}</a>' for i,k in enumerate(SURFACES[1:4]))
    return f'''<section class="hero" aria-label="{['Product examples','Exemples de produits'][fr]}">
      <div class="photo">{images}</div><div class="wrap hero-inner">
      <div class="pitch"><div class="flag">{LEAF}{['Canada-wide supply & installation','Fourniture et pose partout au Canada'][fr]}</div>
      <h1>{title}<em>.</em></h1><p>{sub}</p>
      <div class="buttons"><a class="btn primary" href="#surfaces">{link} {ARROW}</a>
      {quote(fr,cls='ghost',text=['Request a quote','Demander un prix'][fr])}</div></div>
      <div class="slidenav" aria-live="polite">{slides}{scene_controls(fr)}</div>
      </div></section>'''

def finder(fr):
    tiles, panels = [],[]
    for i,k in enumerate(SURFACES[1:],1):
        name = NAMES[i][fr]
        tiles.append(f'''<a class="tile" href="{url('/'+k,fr)}" data-tab="{i}" aria-controls="surface-{i}" aria-expanded="false">{drawing(i)}<span>{name}</span>{DOWN}</a>''')
        materials=''.join(f'<option value="{j}">{m[fr]}</option>' for j,m in enumerate(MATERIALS))
        detail = jump('/'+k,fr,['Product details','Voir les détails'][fr]+ARROW,'text-link')
        panels.append(f'''<div class="pick" id="surface-{i}" tabindex="-1" hidden>{picture(*visual(k,fr))}
        <div><h3>{esc(label("/"+k,fr))}</h3><p>{TOPICS[k][fr]}</p>
        <label>{['Surface material','Matériau de la surface'][fr]}<select data-material><option value="">{['Choose a material','Choisir le matériau'][fr]}</option>{materials}</select></label>
        <div class="buttons">{quote(fr,k)}{detail}</div></div></div>''')
    return f'''<section class="picker wrap" id="surfaces">
      <div class="bar"><h2>{['What are you protecting?','Que souhaitez-vous protéger ?'][fr]}</h2>
      {jump('/products',fr,['View all products','Tous les produits'][fr]+ARROW,'text-link')}</div>
      <div class="tiles">{''.join(tiles)}</div>{''.join(panels)}</section>'''

def form(fr, home=False):
    def t(en, french):return french if fr else en
    options = ''.join(f'<option data-key="{i}" data-name="{esc(label("/"+k,fr))}" data-other="{ITEMS[k]["slug" if fr else "slugFr"]}" value="{ITEMS[k]["slugFr" if fr else "slug"]}">{NAMES[i][fr]}</option>' for i,k in enumerate(SURFACES))
    materials=''.join(f'<option value="{i}">{v[fr]}</option>' for i,v in enumerate(MATERIALS))
    tag = 'h2' if home else 'h1'
    return f'''<section id="quote" class="inquiry"><div class="wrap duo"><div>
    {eyebrow("Project inquiries","Votre projet",fr)}
    <{tag}>{t('Request a quote','Demander une soumission')}<em>.</em></{tag}>
    <p>{t('Tell us what you want to protect, the approximate length or quantity and where the work is needed. Include any timing or site access requirements.',
            'Indiquez la surface à protéger, la longueur ou la quantité approximative et la ville du projet. Précisez les délais souhaités et les contraintes d’accès.')}</p>
    <div class="ways">{tel(fr)}<a href="mailto:{CONTACT['email']}">{CONTACT['email']}</a></div>
    {picture('/assets/bench.webp',SCENE_ALT[2][fr],not home)}</div>
    <form id="request" method="post" action="https://formspree.io/f/mkjbpdej">
    <label>{t('Full name','Nom complet')} *<input required name="name" autocomplete="name" maxlength="120"></label>
    <label>{t('Email','Courriel')} *<input type="email" name="email" required autocomplete="email" maxlength="254"></label>
    <label>{t('Phone','Téléphone')}<input type="tel" name="phone" autocomplete="tel" maxlength="40"></label>
    <label>{t('Project city','Ville du projet')} *<input name="city" required maxlength="120" autocomplete="off"></label>
    <label>{t('Product','Produit')}<select name="service"><option value="">{t('Help me choose','Aidez-moi à choisir')}</option>{options}</select></label>
    <label>{t('Material','Matériau')}<select name="material"><option value="">{t('Choose a material','Choisir le matériau')}</option>{materials}</select></label>
    <label class="wide">{t('Project details','Détails du projet')} *<textarea rows="4" minlength="10" maxlength="4900" required name="message" placeholder="{t('For example, 12 m of granite ledge at a library entrance.','Exemple : 12 m de rebord en granit à l’entrée d’une bibliothèque.')}"></textarea></label>
    <label class="hp" aria-hidden="true">Website<input tabindex="-1" name="_gotcha" autocomplete="off"></label>
    <p class="wide notice">{t('We use Formspree to receive your request and contact you about your project.','Nous utilisons Formspree pour recevoir votre demande et vous répondre au sujet du projet.')} {jump('/privacy',fr)}</p>
    <div class="wide review-box" hidden><h3>{t('Review your request','Vérifiez votre demande')}</h3><dl></dl></div>
    <div class="wide" role="status" aria-live="polite"></div>
    <div class="wide buttons"><button class="btn primary" type="submit" disabled data-review="{t('Review request','Vérifier la demande')}" data-submit="{t('Send request','Envoyer la demande')}"><span>{t('Review request','Vérifier la demande')}</span>{ARROW}</button>
    <button type="button" class="edit" hidden>{t('Edit details','Modifier')}</button></div>
    <noscript>{t('Please use the phone number or email on this page to request a quote.','Demandez une soumission par téléphone ou par courriel.')}</noscript></form></div></section>'''
