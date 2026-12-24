"""Shared English and French editorial copy. Links use the archived language pairs."""
from html import escape
import re

if __package__:
    from .migration import CONTACT, PAIRS
else:
    from migration import CONTACT, PAIRS

_pages = {}


def _page(path, title, lead, *sections, faq=()):
    """Content pairs are (English, French). Each section has a heading and paragraphs."""
    _pages[path] = (title, lead, sections, faq)


def heading(en_path, fr):
    return _pages[en_path][0][bool(fr)]


def description(en_path, fr):
    return _pages[en_path][1][bool(fr)]


def _paragraph(text, fr):
    def link(match):
        target = PAIRS[match[2]][fr]
        return f'<a href="{escape(target, quote=True)}">{match[1]}</a>'
    markup = re.sub(r'\[([^\]]+)\]\((/[^)]+)\)', link, escape(text, quote=False))
    email = escape(CONTACT['email'], quote=True)
    return '<p>' + markup.replace('{email}', f'<a href="mailto:{email}">{email}</a>') + '</p>'


def render(en_path, fr):
    fr = bool(fr)
    _, _, sections, faq = _pages[en_path]
    parts = ['<section class="reading"><div class="wrap prose">']
    for topic, *paragraphs in sections:
        parts.append(f'<h2>{escape(topic[fr])}</h2>')
        parts.extend(_paragraph(pair[fr], fr) for pair in paragraphs)
    if faq:
        parts.append('<h2>Questions fréquentes</h2>' if fr else '<h2>Frequently asked questions</h2>')
        for question, answer in faq:
            parts.append(f'<details><summary>{escape(question[fr])}</summary><p>{escape(answer[fr])}</p></details>')
    parts.append('</div></section>')
    return ''.join(parts)


def faq_schema(en_path, fr):
    fr = bool(fr)
    questions = _pages[en_path][3]
    if not questions:
        return None
    return {
        '@context': 'https://schema.org', '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q[fr], 'acceptedAnswer': {'@type': 'Answer', 'text': a[fr]}}
            for q, a in questions
        ],
    }


_page('/about',
    ('About SkateStopper.ca', 'À propos de SkateStopper.ca'),
    ('We help Canadian property teams choose skate deterrents for ledges, benches and other surfaces people use every day.',
     'Nous aidons les gestionnaires de sites au Canada à choisir des dispositifs anti-skate pour les rebords, les bancs et les autres surfaces d’usage courant.'),
    (('The edge is only part of the picture', 'Le rebord et ses usages'),
     ('A low granite wall might double as a seat. A plaza edge might also mark the route to an entrance. At SkateStopper.ca, we start by asking where the wear appears and how people use the space around it.',
      'Un muret de granit peut aussi servir de banc. Le bord d’une place publique peut délimiter le chemin vers une entrée. Chez SkateStopper.ca, on cherche d’abord à comprendre où se trouve l’usure et comment les gens utilisent les lieux.'),
     ('Our [product catalogue](/products) groups the options by surface. If you manage more than one property, identify the locations that share a detail and flag any exceptions.',
      'Notre [catalogue de produits](/products) présente les options par type de surface. Si vous gérez plusieurs immeubles, regroupez les endroits qui ont le même profil de rebord et signalez les particularités de chacun.')),
    (('From a site note to a quote', 'Des notes de terrain à la soumission'),
     ('Start with the city, material and approximate length of each affected edge. Mention whether you need supply only or want installation considered. Include any requirements for samples, drawings or site access.',
      'Indiquez la ville, le matériau et la longueur approximative de chaque rebord touché. Précisez si vous recherchez uniquement les pièces ou si vous souhaitez aussi une estimation pour la pose. Mentionnez les exigences relatives aux échantillons, aux dessins ou à l’accès au site.'),
     ('Use the [quote form](/contact) to describe your project. Confirm availability, installation scope and timing for your location before planning the work.',
      'Décrivez votre projet dans le [formulaire de demande de soumission](/contact). Avant de planifier les travaux, faites confirmer la disponibilité dans votre région, la portée des travaux et les délais.')),
)

_page('/faq',
    ('Skate stopper questions', 'Questions sur les bloque-skate'),
    ('Find practical answers about selecting, pricing, installing and maintaining skate stoppers on Canadian properties.',
     'Trouvez des réponses sur le choix, le coût, la pose et l’entretien des dispositifs anti-skate au Canada.'),
    (('Start with the surface', 'Commencez par la surface'),
     ('Compare [products by surface](/products) or [ask about your site](/contact). A description of the edge and its surroundings helps narrow the options.',
      'Comparez les [produits par surface](/products) ou [posez une question sur votre site](/contact). Décrivez le rebord et ce qui l’entoure pour préciser votre choix.')),
    faq=(
        (('What does a skate stopper do?', 'À quoi sert un bloque-skate?'),
         ('It interrupts the smooth edge a skateboard can slide along. The aim is to discourage grinding at that spot. A stopper cannot prevent all skating or guarantee that wear will stop.',
          'Il interrompt la surface lisse sur laquelle une planche peut glisser. Le but est de décourager les glissades sur ce rebord précis. Le dispositif ne peut pas empêcher toute activité ni garantir la fin de l’usure.')),
        (('Can I add one to private property?', 'Puis-je en faire poser sur une propriété privée?'),
         ('Check who owns the surface and who has authority to approve changes. Ask the property manager about shared areas, lease conditions and local review before placing an order.',
          'Vérifiez à qui appartient la surface et qui peut en autoriser la modification. Avant de commander, consultez le gestionnaire au sujet des parties communes, du bail et des vérifications à faire auprès de la municipalité.')),
        (('What determines the cost?', 'Qu’est-ce qui détermine le coût?'),
         ('Hardware, finish, number of parts, surface preparation and access can all affect the total. Compare the same measured runs and ask for freight, installation and taxes to be shown separately.',
          'Le type de pièce, le fini, la quantité, la préparation de la surface et l’accès peuvent influer sur le total. Comparez les mêmes longueurs et demandez le détail des frais de transport, de pose et des taxes.')),
        (('How do surface-mounted and cast-in options differ?', 'Quelle différence y a-t-il entre une fixation en surface et une pièce intégrée au béton?'),
         ('A surface-mounted piece attaches to an existing face. A cast-in detail is coordinated with new concrete work. Tell the supplier whether the surface is already in place and which faces are accessible.',
          'Une pièce en surface se fixe à une face existante. Une pièce intégrée se prévoit au moment du coulage du béton. Indiquez au fournisseur si la surface est déjà en place et quelles faces sont accessibles.')),
        (('Do I need a permit?', 'Faut-il un permis?'),
         ('Check with the local authority for the exact address and proposed work. Identify public land, a heritage designation or a shared entrance when you ask. A product quote does not confer permission.',
          'Décrivez les travaux à la municipalité et fournissez l’adresse exacte. Signalez toute emprise publique, désignation patrimoniale ou entrée partagée. Une soumission ne tient pas lieu d’autorisation.')),
        (('Could the installation mark stone or concrete?', 'La pose peut-elle marquer la pierre ou le béton?'),
         ('Drilling and adhesives can leave marks. Record cracks, thin caps and previous repairs. Ask the installer to explain the proposed attachment and demonstrate the appearance on a sample first.',
          'Le perçage et les adhésifs peuvent laisser des traces. Notez les fissures, les couronnements minces et les réparations antérieures. Demandez à l’installateur de décrire la fixation et d’en montrer l’effet sur un échantillon.')),
        (('How many pieces will I need?', 'Combien de pièces faut-il prévoir?'),
         ('Measure each uninterrupted length separately. Mark ends, joints, corners and places people sit. Ask for a proposed layout and count for each run rather than applying one spacing to the whole site.',
          'Mesurez séparément chaque longueur continue. Marquez les extrémités, les joints, les coins et les endroits où les gens s’assoient. Demandez un plan et un décompte par tronçon, car l’espacement peut varier.')),
        (('Who checks accessibility?', 'Qui vérifie l’accessibilité?'),
         ('Ask the project’s design or accessibility professional to review the proposed layout in context. Include circulation, seating, hand contact and any visual or tactile cues people rely on.',
          'Demandez au spécialiste de la conception ou de l’accessibilité du projet d’examiner le plan sur place. Tenez compte des déplacements, des sièges, des prises pour les mains et des repères visuels ou tactiles.')),
        (('Can a round handrail take a stopper?', 'Peut-on équiper une main courante ronde?'),
         ('The diameter alone cannot answer that question. Identify the rail’s function and have its full grasping surface and clearances reviewed. If a change would affect its use, explore a different location.',
          'Le diamètre ne suffit pas pour le savoir. Précisez le rôle de la main courante et faites évaluer toute la surface de préhension ainsi que les dégagements. Si la modification gêne l’usage, examinez un autre emplacement.')),
        (('Which stainless steel should I ask about near salt water?', 'Quel acier inoxydable envisager près de l’eau salée?'),
         ('Ask the supplier to compare 304 and 316 or 316L for the actual exposure. Include sea spray, de-icing salts, drainage and cleaning. Request the grade of the fasteners as well as the visible parts.',
          'Demandez au fournisseur de comparer les nuances 304, 316 ou 316L selon l’exposition réelle. Précisez la présence d’embruns et de sels de déglaçage, le drainage et l’entretien prévu. Demandez aussi la nuance des fixations.')),
        (('How long will the work take?', 'Quelle est la durée des travaux?'),
         ('Ask for separate dates for finish approval, production, shipping, installation and reopening. Site access and the weather can affect the last two even when the parts are in stock.',
          'Demandez les dates prévues pour l’approbation du fini, la fabrication, l’expédition, la pose et la réouverture. L’accès au site et la météo peuvent influer sur les deux dernières étapes même si les pièces sont en stock.')),
        (('Is installation available in my city?', 'La pose est-elle offerte dans ma ville?'),
         ('Include your city and province or territory in the request. Ask the team to confirm delivery and installation separately, particularly for sites outside major centres.',
          'Indiquez votre ville et votre province ou territoire. Demandez une confirmation distincte pour la livraison et pour la pose, surtout si le site se trouve hors des grands centres.')),
        (('What about a heritage property?', 'Et pour un site patrimonial?'),
         ('Ask the site’s conservation contact which surfaces may be changed. A finish sample, an attachment detail and a drawing of what remains after removal can support their review.',
          'Vérifiez auprès de la personne responsable de la conservation quelles surfaces peuvent être modifiées. Un échantillon du fini, un détail de fixation et un dessin montrant les traces après retrait peuvent faciliter l’examen.')),
        (('What warranty applies?', 'Quelle garantie s’applique?'),
         ('Request the written terms for the selected hardware, finish and installation. Confirm the provider, coverage period, exclusions, care instructions and how to report a problem.',
          'Demandez les conditions écrites visant les pièces, le fini et la pose. Vérifiez qui offre la garantie, sa durée, ses exclusions, les consignes d’entretien et la marche à suivre en cas de problème.')),
        (('Can I remove the hardware later?', 'Peut-on retirer les pièces plus tard?'),
         ('Ask what tools, filling or refinishing removal would involve. Even a removable part can leave a hole, shadow or colour difference. Include restoration in the scope when the original appearance matters.',
          'Renseignez-vous sur les outils, le rebouchage et les retouches nécessaires. Même une pièce amovible peut laisser un trou, une marque ou une différence de teinte. Prévoyez la remise en état si l’apparence d’origine est importante.')),
        (('What should I include in a quote request?', 'Que faut-il préciser dans la demande de soumission?'),
         ('Include a name, email, city, surface type, material and approximate length. Describe the wear, public use and any timing constraints. Leave out sensitive details and arrange secure sharing of plans separately.',
          'Indiquez votre nom, votre courriel, la ville, le type de surface, le matériau et la longueur approximative. Décrivez l’usure, l’usage des lieux et les contraintes de temps. Convenez d’un moyen sûr pour transmettre des plans confidentiels séparément.')),
        (('Are these the same as roller skate toe stops?', 'S’agit-il des freins de patins à roulettes?'),
         ('No. A toe stop attaches to a roller skate. The products here are architectural accessories for site features such as ledges and benches.',
          'Non. Un frein se fixe au patin. Les pièces présentées ici sont des accessoires d’aménagement pour les rebords, les bancs et d’autres éléments du site.')),
    ),
)

_page('/privacy',
    ('Privacy policy', 'Politique de confidentialité'),
    ('Learn what stays in your browser, what a quote request sends and how to ask about the information you provide.',
     'Voyez ce qui reste dans votre navigateur, les données transmises avec une demande de soumission et la façon de poser vos questions.'),
    (('While you browse', 'Pendant votre visite'),
     ('The site uses temporary storage in your browser tab to remember choices such as a product, area or material. Your browser may restore these choices when it restores a tab. The site may briefly hold an unfinished form in memory when you switch languages. It does not use advertising cookies or third-party analytics.',
      'Le site garde temporairement vos choix de produit, de zone ou de matériau dans l’onglet de votre navigateur. Celui-ci peut les rétablir lorsqu’il restaure un onglet. Le site peut aussi conserver brièvement en mémoire un formulaire incomplet lors d’un changement de langue. Il n’utilise ni témoins publicitaires ni service tiers d’analyse d’audience.'),
     ('Like other web services, the hosting provider may record technical details such as your IP address, requested page and time of access in its server logs.',
      'L’hébergeur peut consigner des renseignements techniques dans ses journaux, notamment votre adresse IP, la page demandée et l’heure de la visite.')),
    (('When you request a quote', 'Lors d’une demande de soumission'),
     ('When you send a request, your browser submits your name, email, project city and message directly to Formspree. The request includes the product and material choices, optional phone number, language, page path and a request reference.',
      'Lorsque vous envoyez une demande, votre navigateur transmet directement à Formspree votre nom, votre courriel, la ville et la description du projet. La demande comprend aussi le produit, le matériau, le numéro de téléphone facultatif, la langue, le chemin de la page et une référence.'),
     ('Formspree processes and stores submissions and sends us email notifications. We use your information to assess the project and reply. Formspree may process technical data such as your IP address to filter spam.',
      'Formspree traite et conserve les demandes et nous avise par courriel. Nous utilisons ces renseignements pour évaluer le projet et vous répondre. Formspree peut traiter des données techniques comme votre adresse IP pour filtrer les pourriels.')),
    (('Retention and inquiries', 'Conservation et demandes de renseignements'),
     ('Form submissions, email correspondence and hosting logs may have different retention periods. Only include information needed for the project.',
      'Les formulaires, les courriels et les journaux du serveur peuvent avoir des durées de conservation différentes. Limitez-vous aux renseignements nécessaires au projet.'),
     ('For questions about your information or to request access, correction or deletion, email {email} or use our [contact details](/contact). Please do not send identification documents in an initial inquiry.',
      'Pour poser une question ou demander l’accès à vos renseignements, leur correction ou leur suppression, écrivez à {email}. Vous pouvez aussi consulter [nos coordonnées](/contact). Veuillez éviter de joindre des pièces d’identité à votre premier message.')),
)

_page('/terms',
    ('Terms of service', 'Conditions d’utilisation'),
    ('How to use site information, request a quote and confirm the scope of a proposed supply or installation.',
     'Comment utiliser les renseignements du site, demander une soumission et préciser la portée de la fourniture ou des travaux envisagés.'),
    (('Using this site', 'Utilisation du site'),
     ('Product descriptions, illustrations and planning guides help you compare possibilities. A drawing or image may show an example finish or setting. Confirm the exact dimensions, material, colour and attachment detail for the site before ordering.',
      'Les descriptions, les illustrations et les guides facilitent la comparaison des options. Les dessins et les images peuvent montrer un exemple de fini ou d’aménagement. Avant de commander, faites confirmer les dimensions, le matériau, la couleur et le mode de fixation pour votre site.'),
     ('Share accurate information you have permission to provide. Please avoid sending confidential plans or personal details about other people. See the [privacy policy](/privacy) for how the form handles your information.',
      'Transmettez des renseignements exacts que vous êtes autorisé à fournir. Évitez d’envoyer des plans confidentiels ou des renseignements personnels sur d’autres personnes. La [politique de confidentialité](/privacy) explique le traitement des données du formulaire.')),
    (('From inquiry to order', 'De la demande à la commande'),
     ('Submitting the form starts an inquiry. It does not place an order, authorize work or reserve an installation date. Before accepting a proposal, review quantities, currency, taxes, shipping, labour, quote validity and exclusions in writing.',
      'L’envoi du formulaire constitue une demande de renseignements. Il ne vaut ni commande, ni autorisation de travaux, ni réservation d’une date de pose. Avant d’accepter une offre, vérifiez par écrit les quantités, la devise, les taxes, le transport, la main-d’œuvre, la durée de validité et les exclusions.')),
    (('Site review and follow-up', 'Examen du site et suivi'),
     ('Confirm who will review site conditions, secure any approvals, coordinate access and inspect the work. Ask for the applicable care instructions and written warranty details. Contact us about changes before the work proceeds.',
      'Précisez qui vérifiera l’état des lieux, obtiendra les autorisations, coordonnera l’accès et inspectera les travaux. Demandez les consignes d’entretien et les garanties applicables par écrit. Signalez tout changement avant le début des travaux.'),
     ('If a site description differs from your proposal, [contact us](/contact) to resolve the difference before you decide.',
      'Si une description du site Web diffère de votre soumission, [communiquez avec nous](/contact) pour éclaircir ce point avant de prendre une décision.')),
)

_page('/anti-skateboard-devices',
    ('Anti-skateboard devices', 'Dispositifs anti-skate'),
    ('Compare hardware for a concrete edge, a seat or a rail and put together a clear request for your Canadian property.',
     'Comparez les pièces pour un rebord en béton, un banc ou une main courante et préparez une demande précise pour votre site au Canada.'),
    (('Make a short list by surface', 'Faites un premier tri par surface'),
     ('A metal stud on a low wall, a piece shaped to fit a bench and a rail fitting each solve a different problem. Start with a sketch of the worn edge. Label the material, the face with the marks and the portions people use for sitting or support.',
      'Un plot métallique sur un muret, une pièce adaptée à un banc et une fixation pour une main courante répondent à des besoins différents. Dessinez le rebord usé. Indiquez le matériau, la face marquée et les zones où les gens s’assoient ou prennent appui.'),
     ('Compare [ledge deterrents](/skateboard-deterrents-for-ledges) for a broad, continuous edge and [bench options](/skateboard-deterrents-for-benches) for individual seats. Where the feature supports people’s movement, get a design review before choosing hardware.',
      'Comparez les [dispositifs pour rebords](/skateboard-deterrents-for-ledges) sur une surface continue et les [options pour bancs](/skateboard-deterrents-for-benches) sur des sièges distincts. Si l’élément sert d’appui aux déplacements, faites examiner le projet avant de retenir une pièce.')),
    (('Compare proposals on the same basis', 'Comparez des offres équivalentes'),
     ('Give each supplier the same marked sketch. Ask for the part profile, finish, attachment method, quantity by location and any repair or maintenance work excluded from the price.',
      'Remettez le même croquis annoté à chaque fournisseur. Demandez le profil des pièces, le fini, le mode de fixation, les quantités par emplacement et les travaux de réparation ou d’entretien exclus du prix.')),
    faq=(
        (('Can one device cover a whole plaza?', 'Un seul modèle convient-il à toute une place publique?'),
         ('Look for repeated profiles first. Group identical edges and keep exceptions such as curved seating, historic stone or handrails on separate lines in the request.',
          'Repérez d’abord les profils qui se répètent. Regroupez les rebords identiques et inscrivez les cas particuliers, comme les bancs courbes, la pierre ancienne ou les mains courantes, sur des lignes distinctes.')),
    ),
)

_page('/decorative-skate-stoppers',
    ('Decorative skate stoppers', 'Bloque-skate décoratifs'),
    ('Compare profiles, colours and samples for architectural stone, heritage sites and public plazas.',
     'Comparez les profils, les couleurs et les échantillons pour les ouvrages en pierre, les sites patrimoniaux et les places publiques.'),
    (('Look at the whole row', 'Observez l’ensemble du rebord'),
     ('A single polished sample may look discreet in the hand. A row of the same pieces can catch the light all the way across a façade. Ask for a scaled view of the complete run, including corners and joints.',
      'Un seul échantillon poli peut sembler discret dans la main. Une rangée de pièces identiques peut réfléchir la lumière sur toute une façade. Demandez une vue à l’échelle de l’ensemble du rebord, y compris les coins et les joints.')),
    (('Compare finishes on site', 'Comparez les finis sur place'),
     ('View a brushed finish, a darker tone or a bronze patina sample beside the actual stone. Check the view from the entrance and from a seated position. Ask how the appearance may change with weather and cleaning.',
      'Placez un échantillon de fini brossé, de teinte foncée ou de bronze patiné près de la pierre existante. Observez-le depuis l’entrée et en position assise. Demandez comment l’exposition et le nettoyage pourraient modifier son apparence.'),
     ('Record the selected sample, its finish code and the approved orientation. For a protected site, prepare a [heritage review package](/blog/heritage-procurement-bronze-patina-approval) before ordering.',
      'Consignez l’échantillon retenu, son code de fini et l’orientation approuvée. Pour un site protégé, préparez un [dossier d’examen patrimonial](/blog/heritage-procurement-bronze-patina-approval) avant de commander.')),
    faq=(
        (('Can a photograph confirm a colour match?', 'Une photo suffit-elle pour confirmer une teinte?'),
         ('Lighting and screens affect the colour you see. Use a photograph to narrow the choices and a physical sample to agree on the finish.',
          'L’éclairage et l’écran influencent la couleur perçue. Utilisez une photo pour faire un premier choix, puis un échantillon réel pour convenir du fini.')),
    ),
)

_page('/no-skateboarding-signs',
    ('No-skateboarding signs and hardware', 'Panneaux d’interdiction et dispositifs anti-skate'),
    ('Decide whether to explain a site rule, address wear on a particular edge or plan both measures together.',
     'Déterminez s’il faut expliquer une règle, limiter l’usure d’un rebord précis ou prévoir les deux mesures.'),
    (('What should change at the site?', 'Quel changement recherchez-vous?'),
     ('A sign explains where a rule applies. It can also point visitors towards a nearby skate area. Walk the usual approach and check whether someone can see and understand the sign before reaching the space.',
      'Un panneau explique où s’applique une consigne. Il peut aussi indiquer une aire de planche à roulettes à proximité. Empruntez le trajet habituel et vérifiez si le panneau se voit et se comprend avant d’arriver sur les lieux.'),
     ('If the concern is repeated wear on one planter, map the marks on that planter. A [grind deterrent](/skateboard-grind-deterrents) changes the edge itself. Ask who sits there and where people walk before considering any addition.',
      'Si le problème concerne surtout l’usure d’une jardinière, repérez les marques sur son rebord. Un [dispositif contre les glissades](/skateboard-grind-deterrents) modifie le rebord lui-même. Avant d’envisager un ajout, vérifiez qui s’y assoit et où les gens circulent.')),
    (('Set a review date', 'Prévoyez une vérification'),
     ('Keep a dated photograph of the affected edge, free of identifiable people. Compare new marks and maintenance calls after a similar period of use. Review the wording, placement or treatment based on what changed.',
      'Conservez une photo datée du rebord sans personnes reconnaissables. Après une période d’utilisation comparable, vérifiez les nouvelles marques et les demandes d’entretien. Ajustez le message, l’emplacement ou la mesure choisie selon les résultats.')),
    faq=(
        (('Which costs should I compare?', 'Quels coûts faut-il comparer?'),
         ('For a sign, include design, translation, supports and replacements. For hardware, include site review, preparation, parts, installation and ongoing checks.',
          'Pour un panneau, comptez la conception, la traduction, les supports et les remplacements. Pour les pièces, prévoyez l’examen du site, la préparation, la fourniture, la pose et les inspections.')),
    ),
)

_page('/skate-deterrents',
    ('Choosing skate deterrents', 'Choisir un dispositif anti-skate'),
    ('Map the wear on a site and compare changes to layout, signage and hardware before choosing a treatment.',
     'Repérez les traces d’usure et comparez les possibilités d’aménagement, de signalisation et de fixation avant de faire votre choix.'),
    (('Walk the route in both directions', 'Parcourez les lieux dans les deux sens'),
     ('Look at how people reach the affected edge. A school courtyard may have one well-used shortcut. A plaza may have several entrances and a continuous planter wall. Mark where wear begins and ends and where it is absent.',
      'Observez comment les gens arrivent au rebord touché. Dans une cour d’école, ils prennent peut-être le même raccourci. Une place publique peut avoir plusieurs entrées et un long muret de jardinière. Notez le début et la fin des marques ainsi que les parties intactes.')),
    (('Choose a measure for each area', 'Choisissez une mesure par zone'),
     ('Consider [signage](/no-skateboarding-signs) to clarify a rule, a layout review when furniture or circulation is changing, and fitted hardware where repeated marks follow a particular edge. Record places that should remain comfortable for sitting or resting.',
      'Envisagez un [panneau](/no-skateboarding-signs) pour préciser une règle, un examen de l’aménagement si le mobilier ou la circulation change, et des pièces adaptées là où les marques se répètent sur un rebord. Indiquez les endroits où les gens doivent pouvoir s’asseoir ou se reposer confortablement.'),
     ('For outdoor installations, add snow clearing, salt use and cleaning access to the brief. Compare the [materials and finishes](/stainless-steel-skateboard-deterrents) with those conditions in mind.',
      'À l’extérieur, précisez les méthodes de déneigement, l’usage de sel et l’accès pour le nettoyage. Comparez les [matériaux et finis](/stainless-steel-skateboard-deterrents) en fonction de ces conditions.')),
    faq=(
        (('What if the marks are old?', 'Et si les marques datent de plusieurs années?'),
         ('Document the current condition before changing the site. Ask maintenance staff whether they have seen new damage and which parts need attention now.',
          'Documentez l’état actuel avant de modifier les lieux. Demandez à l’équipe d’entretien si elle a constaté de nouveaux dommages et quelles parties nécessitent une intervention.')),
    ),
)

_page('/skate-stops',
    ('Skate stops for existing edges', 'Bloque-skate pour rebords existants'),
    ('Prepare a measured sketch for a retrofit, including changes in profile, interruptions and areas that need to stay clear.',
     'Préparez un croquis coté du rebord existant. Indiquez les changements de profil, les interruptions et les zones à laisser libres.'),
    (('Count runs before counting parts', 'Comptez les tronçons avant les pièces'),
     ('A skate stop is a small fitting that interrupts a sliding edge. To plan a retrofit, split the edge into straight or curved runs. Start a new line on the sketch at every gap, change of material or corner.',
      'Un bloque-skate est une petite pièce qui interrompt la glissade sur un rebord. Pour en ajouter sur un ouvrage existant, divisez le rebord en tronçons droits ou courbes. Tracez une nouvelle ligne à chaque interruption, changement de matériau ou coin.'),
     ('For example, a planter with two 3 m sides and a 1 m opening has two separate edges to review. Mark each 3 m side independently, leave the opening out and show which corners are worn.',
      'Prenons une jardinière avec deux côtés de 3 m séparés par une ouverture de 1 m. Inscrivez chaque côté de 3 m séparément, excluez l’ouverture et indiquez les coins usés.')),
    (('Add a view from the end', 'Ajoutez une vue de profil'),
     ('Sketch the top and front faces. Show a rounded or bevelled edge and any metal trim. A side view helps a supplier compare [ledge profiles](/skateboard-deterrents-for-ledges) and explain how a fitting would sit on the existing surface.',
      'Dessinez le dessus et la face avant. Indiquez les arrondis, les biseaux et les garnitures métalliques. Cette vue aide le fournisseur à comparer les [profils pour rebords](/skateboard-deterrents-for-ledges) et à expliquer comment la pièce s’adapterait à la surface existante.')),
    faq=(
        (('Do I need a finished drawing to start?', 'Faut-il un plan définitif pour commencer?'),
         ('A labelled sketch and approximate measurements are useful for the first conversation. Mark estimated dimensions so they can be checked before the final layout.',
          'Un croquis annoté et des mesures approximatives suffisent pour amorcer la discussion. Indiquez les mesures estimées pour les faire vérifier avant de finaliser le plan.')),
    ),
)

_page('/skateboard-deterrents-for-walls',
    ('Skateboard deterrents for walls', 'Dispositifs anti-skate pour murets'),
    ('Identify the cap material, joints and uses of a low wall before comparing skateboard deterrents.',
     'Repérez le matériau de couronnement, les joints et les usages d’un muret avant de comparer les dispositifs anti-skate.'),
    (('Look closely at the cap', 'Examinez le couronnement'),
     ('The top of a wall may be a separate stone cap, a precast unit or part of a single concrete pour. Mark the joint lines and any overhang. If the construction beneath the cap is unknown, say so in the request.',
      'Le dessus d’un muret peut être une dalle de pierre distincte, un élément préfabriqué ou une partie du béton coulé en place. Marquez les joints et les débords. Si vous ne savez pas ce qui se trouve sous le couronnement, indiquez-le dans la demande.'),
     ('On a planter wall, record drainage details and any waterproofing shown on the drawings. Ask the project team to review how a proposed fixing could affect those layers.',
      'Pour une jardinière, notez les détails de drainage et les membranes d’étanchéité indiquées aux plans. Demandez à l’équipe du projet d’examiner l’effet possible des fixations sur ces couches.')),
    (('Keep seating in the drawing', 'Indiquez où les gens s’assoient'),
     ('If people sit on the wall, draw the occupied areas as carefully as the worn stretches. Compare [bench options](/skateboard-deterrents-for-benches) for shared seating and [concrete details](/skateboard-deterrents-for-concrete) for exposed structural edges.',
      'Si les gens s’assoient sur le muret, délimitez ces zones aussi soigneusement que les parties usées. Comparez les [options pour bancs](/skateboard-deterrents-for-benches) aux endroits qui servent de sièges et les [détails pour le béton](/skateboard-deterrents-for-concrete) sur les rebords exposés.')),
    faq=(
        (('What if the cap is loose or cracked?', 'Que faire si le couronnement bouge ou se fissure?'),
         ('Flag the affected section for assessment and ask whether repairs are needed before considering an attachment. Keep repair costs separate from the hardware estimate.',
          'Signalez la partie touchée et faites évaluer les réparations nécessaires avant d’envisager une fixation. Séparez le coût des réparations de celui des pièces.')),
    ),
)

_page('/skateboard-grind-deterrents',
    ('Skateboard grind deterrents', 'Dispositifs anti-grind pour planches à roulettes'),
    ('Use wear patterns to identify a sliding edge and compare studs, shaped fittings and continuous edge treatments.',
     'Servez-vous des marques d’usure pour repérer les zones de glissade et comparer les plots, les pièces profilées et les bandes de protection.'),
    (('Follow the line of wear', 'Suivez les traces d’usure'),
     ('In a grind, the metal truck underneath a skateboard slides along an edge. A slide can also bring the deck itself into contact with the surface. Hardware designed to interrupt the worn line can discourage a repeat pass there.',
      'Lors d’un « grind », un essieu métallique sous la planche glisse sur un rebord. Dans d’autres figures, c’est la planche elle-même qui touche la surface. Une pièce qui interrompt cette ligne de contact peut décourager de nouveaux passages à cet endroit.'),
     ('Look for a polished corner, repeated black marks or chipped edges. Record whether the damage is on the top, the face or both. Check with maintenance staff for other causes, such as carts or snow-clearing equipment.',
      'Repérez les coins polis, les marques noires répétées ou les éclats. Notez si le dessus, la face avant ou les deux sont touchés. Vérifiez avec l’équipe d’entretien s’il existe d’autres causes, comme le passage de chariots ou de matériel de déneigement.')),
    (('Compare the contact profiles', 'Comparez les profils de contact'),
     ('Ask for a side view of a stud, a shaped edge fitting or a longer strip on the actual profile. Check where each option sits in relation to a seat or walking route. The [product catalogue](/products) is organized by surface.',
      'Demandez une vue de profil montrant un plot, une pièce épousant le rebord ou une bande plus longue sur la surface réelle. Vérifiez leur position par rapport aux sièges et aux voies de circulation. Le [catalogue de produits](/products) est organisé par surface.')),
    faq=(
        (('Will a grind deterrent stop people riding across a plaza?', 'Ces dispositifs empêchent-ils de traverser une place en planche?'),
         ('The hardware targets sliding along a particular edge. For a broader site rule, consider wayfinding, signage and how the space is managed.',
          'Ces pièces visent les glissades sur un rebord précis. Pour une consigne plus générale, examinez l’orientation des visiteurs, la signalisation et la gestion du site.')),
    ),
)

_page('/skateboard-stoppers',
    ('Skateboard stoppers for site upgrades', 'Bloque-skate pour les projets de réaménagement'),
    ('Organize a request for existing surfaces or new construction and compare hardware, installation and maintenance costs.',
     'Préparez une demande pour des surfaces existantes ou un nouvel aménagement et comparez les coûts de fourniture, de pose et d’entretien.'),
    (('What is already built?', 'Quels ouvrages sont déjà en place?'),
     ('For an existing plaza, identify the edge material, its condition and which faces the installer can reach. For new work, share the proposed detail early enough for the team to compare a fitting added after construction with one integrated into the concrete.',
      'Pour une place existante, précisez le matériau du rebord, son état et les faces accessibles à l’installateur. Pour un nouvel ouvrage, présentez le détail prévu assez tôt pour comparer une pièce ajoutée après les travaux à une pièce intégrée au béton.')),
    (('Ask for separate line items', 'Demandez une ventilation des coûts'),
     ('List one part type and quantity for each location. Ask where the estimate covers freight, surface repairs, access equipment, temporary closures and cleanup. Include a separate price for spare parts if multiple properties use the same design.',
      'Pour chaque emplacement, indiquez le type de pièce et la quantité. Faites préciser les frais de transport, les réparations, l’équipement d’accès, les fermetures temporaires et le nettoyage. Si plusieurs sites partagent le même modèle, demandez un prix distinct pour les pièces de rechange.'),
     ('Compare the [concrete options](/skateboard-deterrents-for-concrete) with the [retrofit checklist](/skate-stops) before settling on a scope.',
      'Comparez les [options pour le béton](/skateboard-deterrents-for-concrete) avec la [liste de vérification pour les ouvrages existants](/skate-stops) avant de fixer la portée du projet.')),
    faq=(
        (('How can I compare a per-metre price with a per-piece price?', 'Comment comparer un prix au mètre et un prix à la pièce?'),
         ('Request the total installed amount for the same measured stretches. Then compare the proposed number of pieces, finish and work included in each amount.',
          'Demandez le coût total avec pose pour les mêmes tronçons mesurés. Comparez ensuite le nombre de pièces, le fini et les travaux compris dans chaque montant.')),
    ),
)

_page('/stainless-steel-skateboard-deterrents',
    ('Stainless steel skateboard deterrents', 'Dispositifs anti-skate en acier inoxydable'),
    ('Compare 304, 316 and 316L stainless steel for your site with questions about de-icing salt, water exposure, fasteners and finish.',
     'Comparez les inox 304, 316 et 316L en tenant compte des sels de déglaçage, de l’exposition à l’eau, des fixations et du fini.'),
    (('Describe the exposure at the edge', 'Décrivez l’exposition du rebord'),
     ('A covered courtyard and a sidewalk beside a salted street can have very different maintenance needs in the same city. Tell the supplier whether the edge gets sea spray, direct salt application, splash from traffic or runoff from a nearby ramp.',
      'Dans une même ville, une cour couverte et un trottoir longeant une rue salée peuvent demander un entretien très différent. Indiquez la présence d’embruns, de sel épandu directement, d’éclaboussures des véhicules ou d’eau qui s’écoule d’une rampe.')),
    (('Ask for the grade of each component', 'Demandez la nuance de chaque composant'),
     ('When comparing 304 with 316 or 316L, ask for the supplier’s reasons for the proposed grade at that location. Have them identify the visible fitting, fasteners and any backing parts separately. Request the material data sheet with the quote.',
      'En comparant l’inox 304 aux nuances 316 ou 316L, demandez au fournisseur de justifier son choix pour cet emplacement. Faites préciser séparément le matériau de la pièce visible, des fixations et des plaques d’appui. Demandez la fiche technique avec la soumission.')),
    (('Agree on a finish and care plan', 'Choisissez le fini et prévoyez l’entretien'),
     ('View the finish next to nearby metalwork in daylight. Ask the maintenance team which cleaning methods they use and compare those with the supplier’s instructions. See the [winter planning guide](/blog/specifying-skate-stoppers-canadian-winter) for more questions.',
      'Examinez le fini près des éléments métalliques existants à la lumière du jour. Comparez les méthodes de nettoyage de l’équipe d’entretien aux consignes du fournisseur. Consultez le [guide de préparation à l’hiver](/blog/specifying-skate-stoppers-canadian-winter) pour d’autres points à vérifier.')),
    faq=(
        (('Does a brushed finish identify the steel grade?', 'Un fini brossé permet-il de connaître la nuance de l’acier?'),
         ('The finish describes the surface appearance. Ask for the grade in writing and keep the approved sample with the specification.',
          'Le fini décrit l’apparence de la surface. Faites préciser la nuance par écrit et conservez l’échantillon approuvé avec le devis.')),
    ),
)

_page('/blog/handrail-stoppers-cnb-aoda-compliance',
    ('Handrail stoppers and accessibility', 'Bloque-skate sur les mains courantes et accessibilité'),
    ('Prepare a handrail detail for a project-specific accessibility review, including questions about the National Building Code and Ontario’s AODA.',
     'Préparez un détail de main courante pour l’examen de l’accessibilité et cernez les questions liées au Code national du bâtiment et à la LAPHO.'),
    (('Start with the job the rail does', 'Précisez d’abord le rôle de la main courante'),
     ('A round tube in a photograph could be a handrail people grip on stairs, part of a guard or a decorative feature. Before comparing fittings, ask the design team to identify its function on the drawings. Mark both the worn section and the entire route a hand might follow.',
      'Sur une photo, un tube rond peut faire partie d’une main courante d’escalier, d’un garde-corps ou d’un élément décoratif. Avant de comparer les fixations, faites préciser sa fonction sur les plans. Marquez la partie usée et tout le trajet que pourrait suivre la main.')),
    (('Show the whole approach', 'Montrez le parcours complet'),
     ('Prepare an elevation with the landings, ends, returns and brackets. Add a section showing the grip, the space around the rail and the proposed projection. Include the adjoining wall and any place where a person changes direction or transfers support.',
      'Préparez une élévation montrant les paliers, les extrémités, les retours et les supports. Ajoutez une coupe qui montre la prise, l’espace autour de la main courante et la saillie envisagée. Incluez le mur voisin et les endroits où une personne change de direction ou de point d’appui.'),
     ('Ask the reviewer to flag any point where the addition might interrupt a continuous grip or catch a hand, sleeve or bag. If the function of the rail could change, leave it untouched and review other ways to manage the site.',
      'Demandez à la personne qui examine le plan de repérer les endroits où l’ajout pourrait interrompre la prise ou accrocher une main, une manche ou un sac. Si la fonction de la main courante risque de changer, conservez-la telle quelle et examinez d’autres options.')),
    (('Record what the reviewer confirms', 'Consignez le résultat de l’examen'),
     ('Ask the project professional which building code, edition and local provisions apply. If the brief mentions the National Building Code of Canada, Ontario Building Code or Accessibility for Ontarians with Disabilities Act (AODA), ask how each relates to this particular work.',
      'Demandez au professionnel responsable de préciser le code du bâtiment, l’édition et les dispositions locales applicables. Si le dossier mentionne le Code national du bâtiment du Canada (CNB), le Code du bâtiment de l’Ontario ou la Loi sur l’accessibilité pour les personnes handicapées de l’Ontario (LAPHO), faites préciser leur pertinence pour ces travaux.'),
     ('Keep the reviewed drawing with the project file. Use it when you [compare handrail options](/skateboard-deterrents-for-handrails) and refer changes back to the reviewer.',
      'Conservez le dessin examiné au dossier. Consultez-le pour [comparer les options pour mains courantes](/skateboard-deterrents-for-handrails) et faites réexaminer tout changement.')),
    faq=(
        (('Can a standard spacing establish compliance?', 'Un espacement type suffit-il à établir la conformité?'),
         ('Spacing alone cannot establish how a person will use a particular rail. A qualified reviewer needs the profile, the surrounding route and the proposed detail together.',
          'L’espacement seul ne permet pas de savoir comment une personne utilisera cette main courante. Le spécialiste doit examiner ensemble le profil, le parcours et le détail proposé.')),
    ),
)

_page('/blog/heritage-procurement-bronze-patina-approval',
    ('Heritage review for bronze skate stoppers', 'Bloque-skate en bronze et examen patrimonial'),
    ('Prepare a bronze patina sample, a fixing detail and a record of what would remain if the hardware were removed.',
     'Préparez un échantillon de bronze patiné, un détail de fixation et un aperçu des traces qui resteraient après le retrait des pièces.'),
    (('Find out what needs protection', 'Repérez les éléments à préserver'),
     ('A replacement cap and the original masonry beneath it may have different conservation priorities. Ask the owner and conservation contact to mark the surfaces under review. Include joints, existing repairs and original tooling marks in the condition photographs.',
      'Une dalle de couronnement remplacée et la maçonnerie d’origine qui la soutient peuvent présenter des enjeux différents. Avec le propriétaire et le responsable de la conservation, délimitez les surfaces à examiner. Photographiez les joints, les réparations existantes et les traces d’outils d’origine.')),
    (('Give the finish a reference', 'Créez un repère pour le fini'),
     ('Ask whether the proposed sample is solid bronze, a patinated surface or a bronze-coloured coating. Photograph it beside the stone under consistent lighting. Add one view from the public approach and one close-up of the contact point.',
      'Demandez si l’échantillon est en bronze massif, s’il porte une patine ou s’il s’agit d’un revêtement de couleur bronze. Photographiez-le près de la pierre sous un éclairage uniforme. Ajoutez une vue depuis l’accès public et un gros plan du point de contact.'),
     ('Label the sample and keep a description of the expected changes in colour and the proposed cleaning method. Compare the result with other [decorative finishes](/decorative-skate-stoppers) before asking for sign-off.',
      'Identifiez l’échantillon et décrivez l’évolution prévue de la couleur ainsi que la méthode de nettoyage proposée. Comparez le résultat aux autres [finis décoratifs](/decorative-skate-stoppers) avant de demander l’approbation.')),
    (('Show the removal sequence', 'Montrez les étapes du retrait'),
     ('Ask the installer for a drawing of the attachment, the tools needed for removal and the condition expected afterwards. Identify holes, adhesive residue or repairs that might remain. A mock-up on a separate sample can help reviewers judge the trade-offs.',
      'Demandez à l’installateur un dessin de la fixation, la liste des outils nécessaires au retrait et une description de l’état prévu ensuite. Précisez les trous, les résidus d’adhésif ou les réparations qui pourraient rester visibles. Un essai sur un échantillon distinct peut faciliter la décision.'),
     ('Confirm who can authorize the work and how long the review may take before booking production. Keep the written decision, sample number and drawing revision together.',
      'Vérifiez qui peut autoriser les travaux et le délai d’examen avant de réserver la production. Conservez ensemble la décision écrite, le numéro de l’échantillon et la version du dessin.')),
    faq=(
        (('Is a bronze patina automatically acceptable?', 'Une patine de bronze est-elle acceptée d’office?'),
         ('Each property has its own context. Request a decision on the actual finish, location and attachment method, even if a similar sample was used nearby.',
          'Chaque propriété a ses particularités. Faites approuver le fini, l’emplacement et le mode de fixation prévus, même si un échantillon semblable a servi sur un site voisin.')),
    ),
)

_page('/blog/specifying-skate-stoppers-canadian-winter',
    ('Skate stoppers for Canadian winters', 'Des bloque-skate pour l’hiver canadien'),
    ('Build a winter specification around actual exposure to salt, water and snow-clearing equipment, from the material choice to spring inspection.',
     'Préparez un devis adapté à l’exposition au sel, à l’eau et au matériel de déneigement, du choix des matériaux à l’inspection du printemps.'),
    (('Follow a winter maintenance shift', 'Suivez le parcours de l’équipe de déneigement'),
     ('Consider two edges at one building. The entrance planter catches salty slush from the pavement. The sheltered courtyard wall sits below a downspout. They share a postal code, but a useful specification describes each exposure separately.',
      'Prenons deux rebords du même immeuble. La jardinière à l’entrée reçoit des éclaboussures de neige fondante salée. Dans la cour abritée, le muret se trouve sous une descente pluviale. Malgré le même code postal, il est utile de décrire chaque exposition séparément.'),
     ('Ask the crew where they spread de-icer, pile snow and turn equipment. Mark places where water collects or freezes again. Include these observations in the drawings sent for pricing.',
      'Demandez à l’équipe où elle épand les produits de déglaçage, entasse la neige et fait tourner les machines. Signalez les endroits où l’eau s’accumule ou regèle. Ajoutez ces observations aux plans transmis pour obtenir un prix.')),
    (('Specify the assembly', 'Décrivez l’ensemble des composants'),
     ('Request a material schedule covering the fitting, fasteners and backing components. Ask for the rationale behind a [304, 316 or 316L stainless steel selection](/stainless-steel-skateboard-deterrents) and for cleaning instructions suited to the actual site.',
      'Demandez une liste des matériaux pour les pièces, les fixations et les éléments d’appui. Faites justifier le [choix de l’inox 304, 316 ou 316L](/stainless-steel-skateboard-deterrents) et demandez des consignes de nettoyage adaptées aux lieux.'),
     ('For the attachment review, describe the substrate, thickness, joints and existing damage. Ask the project professional to check the fixing detail for the actual assembly. A regional frost depth does not specify how to attach a piece to a concrete cap.',
      'Pour l’examen de la fixation, décrivez le support, son épaisseur, ses joints et les dommages existants. Faites vérifier le détail de fixation pour l’ouvrage réel. La profondeur régionale du gel ne précise pas comment fixer une pièce à un couronnement en béton.')),
    (('Add a spring handover', 'Prévoyez un suivi au printemps'),
     ('Record the condition at handover. After snow clears, compare the same locations for movement, staining, chips or contact with equipment. Identify who will review concerns and how replacement parts can be matched.',
      'Consignez l’état des lieux à la réception. Après la fonte des neiges, vérifiez aux mêmes endroits les déplacements, les taches, les éclats et les traces de machines. Précisez qui examinera les problèmes et comment identifier les pièces de rechange.')),
    faq=(
        (('Can the work take place in winter?', 'Peut-on faire les travaux en hiver?'),
         ('Ask the installer to compare the expected surface conditions with the manufacturer’s installation instructions. Have them identify when work may need to move and when the area can reopen.',
          'Demandez à l’installateur de comparer l’état prévu de la surface aux consignes de pose du fabricant. Faites préciser les conditions de report et le moment où la zone pourra rouvrir.')),
    ),
)

_page('/blog/transit-shelter-bench-stopper-specifications',
    ('Skate stoppers for transit shelter benches', 'Bloque-skate pour bancs d’abribus'),
    ('Write a bench specification that accounts for seating, accessible circulation, model variations and field replacement.',
     'Rédigez un devis qui tient compte des places assises, de la circulation accessible, des variantes de bancs et du remplacement des pièces sur place.'),
    (('Identify the bench at each stop', 'Identifiez le banc à chaque arrêt'),
     ('Two shelters on the same route may have different seats or replacement slats. List the stop number, bench maker and model when known. Record the edge shape and material, existing brackets, armrests and any repairs.',
      'Deux abribus d’un même parcours peuvent avoir des sièges différents ou des lattes de remplacement. Notez le numéro de l’arrêt ainsi que le fabricant et le modèle du banc, s’ils sont connus. Indiquez la forme et le matériau du rebord, les supports, les accoudoirs et les réparations.'),
     ('Group identical details for pricing. Keep uncertain matches separate until someone can verify them in the field. See the [bench hardware options](/skateboard-deterrents-for-benches) for the first comparison.',
      'Regroupez les détails identiques pour la demande de prix. Gardez les cas incertains à part jusqu’à leur vérification sur place. Consultez les [options pour bancs](/skateboard-deterrents-for-benches) pour une première comparaison.')),
    (('Review a complete seating bay', 'Examinez toute la zone d’attente'),
     ('Show the occupied seat, the route from the shelter opening and the space beside the bench on one drawing. Ask the transit operator and accessibility reviewer how a proposed fitting affects sitting, rising, transferring and moving through the shelter.',
      'Sur un même dessin, montrez le siège occupé, le trajet depuis l’entrée de l’abribus et l’espace libre à côté du banc. Demandez à l’exploitant et au spécialiste de l’accessibilité d’évaluer l’effet de la pièce sur les gestes pour s’asseoir, se relever, effectuer un transfert et circuler.'),
     ('Ask the operator for the current project documents. Record the applicable detail number and revision. Do not assume a layout reviewed for one transit system will suit another.',
      'Demandez à l’exploitant les documents à jour du projet. Notez le numéro et la version du détail applicable. Un aménagement examiné pour un réseau de transport peut ne pas convenir à un autre.')),
    (('Plan the first replacement', 'Prévoyez le premier remplacement'),
     ('If a seat slat needs replacing, can the crew identify and remove the fitting without dismantling the shelter? Ask for a labelled parts list, tool requirements, spare quantities and a process for reporting loose or damaged hardware.',
      'Si une latte doit être remplacée, l’équipe pourra-t-elle repérer et retirer la pièce sans démonter l’abribus? Demandez une liste des pièces avec leurs références, les outils requis, les quantités de rechange et une procédure de signalement des pièces desserrées ou endommagées.')),
    faq=(
        (('How can a transit operator assess a proposed layout?', 'Comment un réseau de transport peut-il évaluer un aménagement proposé?'),
         ('Review a representative mock-up with operations, accessibility and maintenance staff before considering a larger order. Record which bench models the decision covers.',
          'Faites examiner un prototype représentatif par les équipes de l’exploitation, de l’accessibilité et de l’entretien avant d’envisager une commande plus importante. Notez les modèles de bancs visés par la décision.')),
    ),
)

PATHS = frozenset(_pages)
