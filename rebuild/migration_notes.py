"""Bilingual project notes for the recovered city and topic templates.

Region and surface examples describe planning considerations, never client or
installation claims. Place names come from archive/content/cities.json.
"""

# Each topic contributes a concrete, editable request for information.
TOPICS = {
    'skate-stoppers': (
        'Mark each worn edge on a plan. Measure the straight runs separately, then note changes in height and joints between slabs.',
        'Indiquez les rebords usés sur un plan. Mesurez séparément chaque partie droite et notez les changements de hauteur et les joints entre les dalles.'),
    'skateboard-deterrents-for-ledges': (
        'Measure the cap width and edge profile. A close-up of each corner will show whether the facing is solid stone, a thin veneer or concrete.',
        'Mesurez la largeur du couronnement et relevez le profil du rebord. Une photo de chaque coin aidera à distinguer la pierre massive, le placage et le béton.'),
    'skateboard-deterrents-for-handrails': (
        'Record the rail shape, outside diameter and finish. Identify the parts people use for support so the reviewer can assess grip clearance before specifying a fitting.',
        'Notez la forme, le diamètre extérieur et le fini de la rampe. Indiquez les surfaces de préhension pour que le concepteur puisse vérifier les dégagements avant de choisir une pièce.'),
    'skateboard-deterrents-for-benches': (
        'Count the benches by model. Photograph an end view of the seat and back, and mark any edges where a fitting would interfere with sitting or transferring.',
        'Regroupez les bancs par modèle. Photographiez le siège et le dossier de profil. Indiquez les endroits où une pièce pourrait gêner une personne qui s’assoit ou qui effectue un transfert.'),
    'skateboard-deterrents-for-concrete': (
        'Identify precast and poured sections separately. Note cracks, damaged corners and any available drawings that show reinforcing steel or utilities.',
        'Distinguez les sections préfabriquées du béton coulé sur place. Signalez les fissures et les angles endommagés. Précisez si les plans indiquent les armatures ou les réseaux enfouis.'),
    'skateboard-deterrents-for-sidewalks': (
        'Measure the exposed edge in sections between joints. Mark curb cuts, drainage paths and snow-clearing routes on the same sketch.',
        'Mesurez le rebord exposé entre les joints. Sur le même croquis, marquez les abaissements de trottoir, les passages d’eau et les trajets de déneigement.'),
    'municipalities-parks': (
        'Group benches, planters and plaza edges by material and site. Mark any public events or seasonal maintenance that limit access.',
        'Regroupez les bancs, les jardinières et les rebords par matériau et par site. Indiquez les activités publiques et les travaux saisonniers qui limitent l’accès.'),
    'transit-authorities': (
        'Use stop or station identifiers to group identical fixtures. Note boarding areas, peak hours and access windows for work near passenger routes.',
        'Regroupez les équipements identiques par numéro d’arrêt ou de station. Indiquez les zones d’embarquement, les heures de pointe et les plages de travaux près des voyageurs.'),
    'schools-universities': (
        'List entrance steps, seating and courtyard edges by building. Include class schedules and school breaks in the proposed work window.',
        'Classez les marches, les bancs et les rebords de cour par bâtiment. Tenez compte de l’horaire des cours et des congés scolaires dans le calendrier proposé.'),
    'commercial-real-estate': (
        'Separate tenant storefronts from common areas. Record each finish and note loading times or access rules for occupied buildings.',
        'Distinguez les façades des locataires des aires communes. Relevez les finis, les heures de livraison et les règles d’accès aux immeubles occupés.'),
    'retail-storefronts': (
        'Measure the display ledges and entry edges. Note how doors open and when deliveries take place so access can be reviewed alongside the hardware.',
        'Mesurez les rebords des vitrines et des entrées. Indiquez le sens d’ouverture des portes et les heures de livraison pour faciliter l’examen des accès.'),
    'condominiums-hoas': (
        'Identify the common areas covered by the request. Note the preferred finish and what the board needs to see before approving a sample.',
        'Précisez les parties communes visées. Indiquez le fini souhaité et les documents dont le conseil a besoin pour approuver un échantillon.'),
    'government-heritage': (
        'Mark original stone, replacement panels and protected details separately. Ask the property team what sample or drawing is needed before a fixing method is selected.',
        'Distinguez la pierre d’origine, les panneaux de remplacement et les éléments protégés. Demandez au gestionnaire quels échantillons ou plans sont nécessaires avant de choisir la fixation.'),
}

# A familiar reference point and a relevant consideration, with no implication
# that the business supplied the named building, facility or public place.
PLACES = {
    'calgary': ('Stephen Avenue', 'plaza'),
    'edmonton': ('Churchill Square', 'plaza'),
    'red-deer': ('Bower Ponds', 'park'),
    'lethbridge': ('Henderson Lake Park', 'park'),
    'vancouver': ('Robson Square', 'plaza'),
    'surrey': ('Surrey Central', 'transit'),
    'burnaby': ('Metrotown', 'transit'),
    'richmond-bc': ('Steveston Village', 'shore'),
    'abbotsford': ('Heritage Square', 'heritage'),
    'kelowna': ('City Park', 'shore'),
    'nanaimo': ('Port Place Mall', 'retail'),
    'victoria': ('Inner Harbour', 'shore'),
    'prince-george': ('CN Centre', 'plaza'),
    'winnipeg': ('The Forks', 'shore'),
    'moncton': ('Université de Moncton', 'campus'),
    'saint-john': ('Market Square', 'shore'),
    'fredericton': ('Queen Street', 'retail'),
    'st-johns-nl': ('Water Street', 'retail'),
    'halifax': ('Spring Garden Road', 'retail'),
    'toronto': ('Nathan Phillips Square', 'plaza'),
    'ottawa': ('ByWard Market', 'heritage'),
    'mississauga': ('Port Credit', 'shore'),
    'brampton': ('Garden Square', 'plaza'),
    'hamilton': ('Gore Park', 'park'),
    'london': ('Covent Garden Market', 'retail'),
    'markham': ('Main Street Unionville', 'heritage'),
    'kitchener': ('Victoria Park', 'park'),
    'windsor': ('Riverfront Trail', 'shore'),
    'burlington': ('Spencer Smith Park', 'shore'),
    'greater-sudbury': ('Bell Park', 'park'),
    'oshawa': ('Tribute Communities Centre', 'plaza'),
    'barrie': ('Centennial Park', 'park'),
    'st-catharines': ('Brock University', 'campus'),
    'cambridge': ('Galt', 'heritage'),
    'kingston': ('Princess Street', 'heritage'),
    'guelph': ('University of Guelph', 'campus'),
    'thunder-bay': ('Prince Arthur’s Landing', 'shore'),
    'charlottetown': ('Victoria Row', 'heritage'),
    'montreal': ('Place des Arts', 'plaza'),
    'quebec-city': ('Vieux-Québec', 'heritage'),
    'laval': ('Carrefour Laval', 'retail'),
    'gatineau': ('Aylmer', 'shore'),
    'sherbrooke': ('Université de Sherbrooke', 'campus'),
    'saguenay': ('Place du Royaume', 'retail'),
    'trois-rivieres': ('Place du Marché', 'heritage'),
    'saskatoon': ('Broadway Bridge', 'shore'),
    'regina': ('Wascana Park', 'park'),
    'whitehorse': ('Rotary Peace Park', 'park'),
}

CONTEXT = {
    'plaza': (
        'On a busy plaza, sketch pedestrian routes and places people sit. A single stone edge can serve as both a seat and a boundary.',
        'Sur une place animée, tracez les parcours piétons et les aires de repos. Un même rebord de pierre peut servir de siège et de séparation.'),
    'park': (
        'For a park, distinguish benches from planter caps and retaining walls. Include paths used by grounds crews in the site sketch.',
        'Dans un parc, distinguez les bancs, les bordures de jardinières et les murets. Ajoutez les parcours des équipes d’entretien au croquis.'),
    'transit': (
        'Near a transit hub, show queues, boarding zones and the routes passengers take between platforms, exits and shelters.',
        'Près d’un pôle de transport, indiquez les files d’attente, les zones d’embarquement et les parcours entre quais, sorties et abribus.'),
    'shore': (
        'For a waterfront site, note which edges stay wet, where runoff collects and how often surfaces are washed.',
        'Au bord de l’eau, notez les rebords qui restent humides, les zones de ruissellement et la fréquence de lavage des surfaces.'),
    'retail': (
        'Along a storefront, map door swings, display windows and delivery access. Record changes in the facing material from one unit to the next.',
        'Le long d’une devanture, repérez les débattements de portes, les vitrines et les accès de livraison. Notez les changements de revêtement entre les locaux.'),
    'heritage': (
        'For older masonry, identify repairs and original finishes. Ask the property manager who needs to approve a hardware sample.',
        'Pour une maçonnerie ancienne, repérez les réparations et les finis d’origine. Demandez au gestionnaire qui doit approuver un échantillon.'),
    'campus': (
        'For a campus project, group similar edges by building. Describe how access changes between class hours, events and semester breaks.',
        'Sur un campus, regroupez les rebords semblables par pavillon. Précisez les contraintes d’accès pendant les cours, les événements et les congés.'),
}


def exposure(city, fr):
    """Use the archive's risk band to suggest what to document, not an engineering specification."""
    risk = city['en']['specs']['Corrosion risk']
    if risk in ('high', 'very high'):
        return ('Signalez les embruns ou les projections de sel de voirie. Demandez si l’inox 316 convient à cette exposition et au programme de nettoyage du site.'
                if fr else 'Note exposure to salt spray or road splash. Ask whether 316 stainless suits the amount of salt and the cleaning schedule at this site.')
    if risk == 'moderate':
        return ('Indiquez où les équipes épandent du sel et entreposent la neige. Ces détails permettent de comparer les nuances d’inox 304 et 316.'
                if fr else 'Mark where crews spread de-icer and pile snow. These details help the reviewer compare 304 and 316 stainless for the exposed sections.')
    return ('Précisez si le site est abrité ou exposé aux sels de déglaçage. Demandez au fournisseur de comparer l’inox 304 et l’inox 316 selon ces conditions.'
            if fr else 'Specify whether the site is sheltered or exposed to de-icing salts. Ask the supplier to compare 304 and 316 stainless for those conditions.')


# Hypothetical field notes. Each points to a different scoping decision.
CITY_NOTES = {
    'calgary': (
        'For a building linked to Calgary’s Plus 15 network, mark where the indoor route becomes an outdoor plaza. Price sheltered and exposed edges separately, even if the stone looks identical.',
        'Pour un immeuble relié au réseau Plus 15 de Calgary, marquez la transition entre la passerelle intérieure et la place extérieure. Faites chiffrer séparément les rebords abrités et exposés, même si la pierre semble identique.'),
    'edmonton': (
        'For a plaza near Churchill Square, draw the pedestrian routes between transit entrances and event space. Identify which ledges also serve as seats when people wait for a show.',
        'Pour une place près du square Churchill, tracez les parcours entre les accès au transport en commun et l’espace événementiel. Repérez les murets où le public s’assoit avant un spectacle.'),
    'red-deer': (
        'When comparing a park in the Bower Ponds area with a campus in Red Deer, count each bench model separately. A price per bench is meaningful only when the length and number of exposed edges are clear.',
        'Pour comparer un parc du secteur de Bower Ponds et un campus de Red Deer, comptez les bancs par modèle. Pour obtenir un prix par banc, précisez la longueur et le nombre de rebords exposés.'),
    'lethbridge': (
        'For a path near Henderson Lake Park, mark where meltwater crosses a cap or settles at a joint. Photograph the same edge from above and from the side to show its slope.',
        'Pour un sentier près du parc Henderson Lake, indiquez où l’eau de fonte traverse un couronnement ou s’accumule à un joint. Photographiez le rebord de dessus et de profil pour montrer sa pente.'),
    'vancouver': (
        'For a block between Granville Street and Robson Square, measure storefront ledges separately from public seating. Mark any change of ownership along the frontage before asking for a single quote.',
        'Pour un îlot entre la rue Granville et la place Robson, mesurez séparément les rebords des commerces et les sièges publics. Indiquez les limites de propriété avant de demander un prix global.'),
    'surrey': (
        'At a transit entrance in Surrey Central, draw the passenger queue at peak times. A planter edge that looks unused at midday may be a waiting seat during the evening rush.',
        'À une entrée de station dans le secteur de Surrey Central, tracez la file des voyageurs à l’heure de pointe. Une jardinière peu utilisée à midi peut servir de siège à la sortie des bureaux.'),
    'burnaby': (
        'Around Metrotown, group entrances by the route they serve. Record who can grant access to each transit, retail or residential frontage and when that entrance can be closed for work.',
        'Dans le secteur de Metrotown, classez les entrées selon leur usage. Pour chaque accès commercial, résidentiel ou de transport, précisez qui autorise les travaux et à quelles heures une fermeture est possible.'),
    'richmond-bc': (
        'For a Steveston waterfront site, distinguish edges open to spray from those under an awning. Note how often each surface gets rinsed and whether a cleaning crew can reach the underside.',
        'Sur le front de mer de Steveston, distinguez les rebords exposés aux embruns de ceux qui sont sous un auvent. Notez la fréquence du rinçage et l’accès à la face inférieure pour l’entretien.'),
    'abbotsford': (
        'Near Heritage Square, compare the street-facing stone with the back of the same ledge. If the facing and support differ, include a section drawing or an existing construction detail with the request.',
        'Près de Heritage Square, comparez la pierre donnant sur la rue avec l’arrière du muret. Si le parement diffère du support, ajoutez une coupe ou un détail de construction à la demande.'),
    'kelowna': (
        'For a City Park waterfront project, sketch the path used by maintenance carts. Mark edges that are also used for seated lake views so the layout can preserve those seats.',
        'Pour un projet près du lac à City Park, tracez le trajet des véhicules d’entretien. Indiquez les rebords où les visiteurs s’assoient face au lac afin de conserver ces places.'),
    'nanaimo': (
        'Between downtown Nanaimo and the harbour, separate delivery entrances from pedestrian edges. Record where rolling carts touch the kerb so the reviewer can distinguish that wear from board marks.',
        'Entre le centre-ville de Nanaimo et le port, distinguez les accès de livraison des passages piétons. Relevez les points de contact des chariots pour différencier cette usure des traces de planche.'),
    'victoria': (
        'For an Inner Harbour frontage, compare a hardware sample against both wet and dry stone. Take the two photos from the same angle and distance so the finish is easier to judge.',
        'Sur une façade de l’Inner Harbour, comparez un échantillon à la pierre sèche puis mouillée. Prenez les photos sous le même angle et à la même distance pour évaluer le fini.'),
    'prince-george': (
        'For an event venue in the CN Centre area, separate fixed benches from seasonal seating in the inventory. Confirm the event calendar before grouping installation work into a single visit.',
        'Pour une salle du secteur du CN Centre, distinguez les bancs fixes des sièges saisonniers dans l’inventaire. Consultez le calendrier des événements avant de regrouper la pose en une seule visite.'),
    'winnipeg': (
        'For an Exchange District property, document older masonry repairs beside the worn edge. Ask the owner which joints can be used and what condition the stone must be left in after removal.',
        'Dans le quartier de la Bourse, documentez les anciennes réparations de maçonnerie près du rebord usé. Demandez au propriétaire quels joints peuvent être utilisés et dans quel état laisser la pierre après le retrait.'),
    'moncton': (
        'For a campus project in Moncton, number each entrance on a single plan. Use the same numbers in the English and French scope so both teams price the same edges.',
        'Pour un campus à Moncton, numérotez chaque entrée sur un plan commun. Reprenez ces numéros dans les devis français et anglais afin que les deux équipes chiffrent les mêmes rebords.'),
    'saint-john': (
        'Near Market Square, record which faces of a stone wall are open to harbour spray. An underside photo can also show drainage slots that need to remain clear.',
        'Près de Market Square, repérez les faces du muret exposées aux embruns du port. Une photo prise par-dessous peut aussi révéler les ouvertures de drainage à garder libres.'),
    'fredericton': (
        'For a Queen Street frontage, photograph the edge when the sidewalk is clear and mark where snow is usually piled. Include the location of straps, awning supports or other seasonal fittings.',
        'Pour une façade de la rue Queen, photographiez le rebord lorsque le trottoir est dégagé et marquez les dépôts habituels de neige. Précisez l’emplacement des supports d’auvent et des autres éléments saisonniers.'),
    'st-johns-nl': (
        'For a Water Street storefront, divide the work into sections that can be reached without blocking the next doorway. Ask for freight and site labour as separate lines in the quote.',
        'Pour un commerce de la rue Water, divisez les travaux en sections accessibles sans bloquer la porte voisine. Demandez des postes distincts pour le transport et la main-d’œuvre sur place.'),
    'halifax': (
        'For a site near the Halifax boardwalk, identify where timber decking meets stone or concrete. Record whether boards can be lifted individually for repairs and where the fixed structure begins.',
        'Près de la promenade du port d’Halifax, repérez les jonctions entre le platelage en bois et la pierre ou le béton. Indiquez si les planches se retirent séparément et où commence la structure fixe.'),
    'toronto': (
        'For a downtown project near Nathan Phillips Square, map the public edge and the adjoining private frontage separately. A continuous run of granite may involve two owners and different work windows.',
        'Pour un projet près de la place Nathan Phillips, tracez séparément le rebord public et la façade privée. Une bande continue de granit peut relever de deux propriétaires dont les plages de travaux diffèrent.'),
    'ottawa': (
        'For a property near ByWard Market, identify the reviewer for the storefront, sidewalk and any heritage finish. Ask whether a physical sample or a scaled drawing is needed at each step.',
        'Près du marché By, identifiez les responsables de la devanture, du trottoir et des finis patrimoniaux. Demandez à chacun si l’examen exige un échantillon ou un dessin à l’échelle.'),
    'mississauga': (
        'A campus near Square One may have several identical entrances. Compare the length and cap profile of one representative ledge with the others before multiplying a sample quantity across the whole property.',
        'Sur un campus près de Square One, plusieurs entrées peuvent se ressembler. Comparez la longueur et le profil d’un rebord témoin aux autres avant de multiplier les quantités pour tout le site.'),
    'brampton': (
        'For a public space near Garden Square, mark areas used for temporary stages or vendor booths. Include the paths of equipment cases and service carts when reviewing low ledges.',
        'Pour un espace public près de Garden Square, repérez les scènes temporaires et les kiosques. Tenez compte du trajet des chariots et des caisses de matériel lors de l’examen des murets bas.'),
    'hamilton': (
        'For a site near Gore Park, separate seating ledges from the steps and planter caps that meet them. A photo of each junction helps show where a row of hardware should end.',
        'Près du parc Gore, distinguez les rebords servant de siège des marches et des jardinières qui les rejoignent. Photographiez chaque jonction pour montrer où devrait se terminer une rangée de pièces.'),
    'london': (
        'For a flexible street like Dundas Place, sketch both the everyday layout and the event layout. Mark any edge used as an access point when temporary barriers are in place.',
        'Pour une rue polyvalente comme Dundas Place, dessinez la configuration habituelle et celle des événements. Repérez les rebords qui deviennent des accès lorsque les barrières temporaires sont en place.'),
    'markham': (
        'Along a street such as Main Street Unionville, photograph one sample against each distinct stone finish. Include a view from across the street to show how visible it would be along the block.',
        'Sur une rue comme Main Street Unionville, photographiez un échantillon contre chaque fini de pierre. Ajoutez une vue depuis le trottoir opposé pour juger de la visibilité sur l’ensemble de l’îlot.'),
    'kitchener': (
        'For a park edge near Victoria Park, map the spots where bicycles are normally parked. Separating pedal strikes from continuous grind marks can narrow the section that needs treatment.',
        'Autour du parc Victoria, marquez les endroits où les vélos sont habituellement stationnés. Distinguer les coups de pédale des traces de glisse continues aide à délimiter la partie à traiter.'),
    'windsor': (
        'For a Riverfront Trail project, show where a path widens into a rest area. Mark sections of the same edge that people use for sitting, setting down bags or transferring to a bench.',
        'Pour un projet le long du Riverfront Trail, montrez où le sentier s’élargit en aire de repos. Repérez les parties du rebord utilisées pour s’asseoir, poser un sac ou effectuer un transfert vers un banc.'),
    'burlington': (
        'For a promenade near Spencer Smith Park, compare the lake-facing side of a bench with its sheltered side. Note the direction of spray and where cleaning water drains after washing.',
        'Sur une promenade près du parc Spencer Smith, comparez le côté du banc face au lac et le côté abrité. Notez la direction des projections et le trajet de l’eau après le lavage.'),
    'greater-sudbury': (
        'For a Bell Park site, distinguish exposed rock from manufactured stone caps. Include a scale in the photos so irregular edges can be compared with a proposed fitting.',
        'Pour un site près du parc Bell, distinguez la roche affleurante des couronnements en pierre manufacturée. Placez une règle sur les photos pour comparer les rebords irréguliers à la pièce envisagée.'),
    'oshawa': (
        'For a venue near the Tribute Communities Centre, trace queue barriers and ticket lines on the entrance plan. Mark any ledge staff use for temporary signs on event nights.',
        'Pour une salle près du Tribute Communities Centre, dessinez les barrières de file et les accès à la billetterie. Repérez les rebords utilisés pour les panneaux temporaires les soirs de spectacle.'),
    'barrie': (
        'For a Lake Simcoe waterfront site, mark the winter path of the snow-clearing equipment. A separate sketch of summer seating can reveal where both uses share a low wall.',
        'Sur les rives du lac Simcoe, indiquez le trajet hivernal de la déneigeuse. Un croquis distinct des sièges d’été permet de repérer les usages qui se croisent près d’un muret.'),
    'st-catharines': (
        'For a campus entrance in St. Catharines, compare the busiest class change with a quiet period. Photograph any steps used as seats and mark the handrails people rely on.',
        'Pour une entrée de campus à St. Catharines, comparez un changement de cours très fréquenté à une période calme. Photographiez les marches servant de siège et repérez les mains courantes utilisées.'),
    'cambridge': (
        'For an older building in Galt, include a close-up of the mortar joints and any recent patches. Ask the owner about finish matching and whether the hardware may need to be removed later.',
        'Pour un bâtiment ancien de Galt, photographiez de près les joints de mortier et les reprises récentes. Vérifiez les exigences de finition et la possibilité d’un retrait ultérieur.'),
    'kingston': (
        'For a limestone ledge on a Kingston commercial street, record the cap thickness and repaired areas. Ask to review a finish sample beside the actual stone before approving a full run.',
        'Pour un rebord en calcaire d’une rue commerciale de Kingston, relevez l’épaisseur du couronnement et les réparations. Demandez à voir un échantillon contre la pierre avant d’approuver toute la rangée.'),
    'guelph': (
        'For a University of Guelph area site, use the building numbers from the campus plan. Match each worn edge to a photograph so a short repair list can be reviewed during a single site visit.',
        'Près de l’Université de Guelph, reprenez les numéros des bâtiments du plan du campus. Associez chaque rebord usé à une photo pour faciliter l’examen des travaux lors d’une même visite.'),
    'thunder-bay': (
        'For a waterfront property near Prince Arthur’s Landing, identify the receiving point and any storage space for materials. Compare a single delivery with phased shipments if access changes by season.',
        'Près du front de mer de Prince Arthur’s Landing, indiquez le point de réception et l’espace d’entreposage. Comparez une livraison unique à des envois échelonnés si l’accès varie selon la saison.'),
    'charlottetown': (
        'For a Victoria Row frontage, mark the footprint of seasonal patios and the street layout after they close. Check how the proposed finish looks beside the storefront in both settings.',
        'Sur Victoria Row, dessinez les terrasses saisonnières et la configuration de la rue après leur fermeture. Comparez le fini proposé à la devanture dans les deux situations.'),
    'montreal': (
        'Near Place des Arts, compare circulation during a performance with the daytime layout. Show where temporary fencing meets permanent stone seating and mark any space needed for event access.',
        'Près de la Place des Arts, comparez les déplacements les soirs de spectacle à ceux de jour. Montrez où les clôtures temporaires rejoignent les bancs en pierre et délimitez les accès aux événements.'),
    'quebec-city': (
        'For a site in Old Québec, ask which surfaces are original and which are replacements. A sample board can show how the proposed finish looks beside the existing masonry before any fixing is considered.',
        'Dans le Vieux-Québec, distinguez les surfaces d’origine des éléments remplacés. Une planche d’échantillons permet de comparer le fini proposé à la maçonnerie avant d’envisager une fixation.'),
    'laval': (
        'For a site near Carrefour Laval, map the connection between passenger shelters and shopping centre doors. Identify who maintains each bench and planter along that route.',
        'Près du Carrefour Laval, dessinez le parcours entre les abribus et les portes du centre commercial. Identifiez le responsable de chaque banc et jardinière le long du trajet.'),
    'gatineau': (
        'For a riverside path in Aylmer, identify the owner of the path, railing and nearby seating. Ask which team reviews changes if the route crosses a property boundary.',
        'Pour un sentier riverain à Aylmer, identifiez les propriétaires du sentier, des garde-corps et des bancs voisins. Vérifiez qui examine les modifications si le tracé traverse une limite de propriété.'),
    'sherbrooke': (
        'For a sloping campus walkway in Sherbrooke, record the runs on both sides separately. Include landings, changes of level and any stretch where a handrail continues around a turn.',
        'Pour une allée en pente sur un campus de Sherbrooke, mesurez chaque côté séparément. Incluez les paliers, les changements de niveau et les sections où la main courante se poursuit dans un virage.'),
    'saguenay': (
        'For a retail entrance near Place du Royaume, mark snow storage, delivery access and the public walkway on one plan. Note where winter maintenance leaves less room beside the edge.',
        'Pour une entrée commerciale près de la Place du Royaume, regroupez les dépôts de neige, les livraisons et les accès piétons sur un plan. Signalez les passages qui rétrécissent en hiver.'),
    'trois-rivieres': (
        'In the historic centre of Trois-Rivières, distinguish dressed stone from replacement concrete. Ask the reviewer whether one finish should tie the two together or whether each needs its own sample.',
        'Dans le centre historique de Trois-Rivières, distinguez la pierre de taille du béton de remplacement. Vérifiez si un seul fini doit unifier les deux ou si chaque surface exige son propre échantillon.'),
    'saskatoon': (
        'For a River Landing plaza, photograph the transition from a low wall to an overlook. Note where visitors lean on the edge or pause to take photos before marking possible hardware locations.',
        'Sur une place de River Landing, photographiez le passage du muret au belvédère. Notez où les visiteurs s’appuient ou prennent des photos avant de proposer les emplacements des pièces.'),
    'regina': (
        'For a path in the Wascana Centre area, group benches by how the end caps and slats are assembled. Include any parts the maintenance team routinely removes or replaces.',
        'Pour un sentier dans le secteur du centre Wascana, regroupez les bancs selon l’assemblage des embouts et des lattes. Indiquez les pièces que l’équipe d’entretien retire ou remplace régulièrement.'),
    'whitehorse': (
        'For a park project in Whitehorse, include the preferred delivery month and the storage available before installation. Ask the supplier to price spare parts with the initial shipment so replacement costs are clear.',
        'Pour un parc à Whitehorse, indiquez le mois de livraison souhaité et les possibilités d’entreposage avant la pose. Demandez le prix des pièces de rechange dans l’envoi initial pour connaître le coût des remplacements.'),
}
