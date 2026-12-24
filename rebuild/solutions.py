"""Buyer guidance for national products and sectors. Each pair holds English, then Canadian French."""
from html import escape

# Public paths are kept explicit so the copy can be edited independently of the old application.
LINKS = {
    "winter": (("/blog/specifying-skate-stoppers-canadian-winter", "Choosing hardware for a Canadian winter"),
               ("/fr/blogue/specifier-bloque-skate-hiver-canadien", "Choisir la quincaillerie pour l’hiver canadien")),
    "steel": (("/stainless-steel-skateboard-deterrents", "Stainless steel grades and finishes"),
              ("/fr/dissuasifs-anti-planche-en-inox", "Nuances et finis d’acier inoxydable")),
    "heritage": (("/blog/heritage-procurement-bronze-patina-approval", "Preparing a bronze patina sample for review"),
                 ("/fr/blogue/approbation-bloque-skate-patrimoniaux-bronze", "Faire approuver un échantillon de bronze patiné")),
    "decorative": (("/decorative-skate-stoppers", "Decorative skate stoppers"),
                   ("/fr/bloque-skate-decoratifs", "Bloque-skate décoratifs")),
    "rails": (("/blog/handrail-stoppers-cnb-aoda-compliance", "Handrail design and accessibility review"),
              ("/fr/blogue/bloque-skate-mains-courantes-cnb-lapho", "Examen des mains courantes et de l’accessibilité")),
    "shelter": (("/blog/transit-shelter-bench-stopper-specifications", "How to specify hardware for shelter benches"),
                ("/fr/blogue/specifications-bloque-skate-bancs-abribus", "Préparer un devis pour les bancs d’abribus")),
    "walls": (("/skateboard-deterrents-for-walls", "Deterrents for walls and caps"),
              ("/fr/dissuasifs-anti-skate-pour-murs", "Dispositifs pour les murs et les chaperons")),
    "signs": (("/no-skateboarding-signs", "When to use no-skateboarding signs"),
              ("/fr/panneaux-interdiction-skateboard", "Quand installer des panneaux d’interdiction de planche à roulettes")),
    "grind": (("/skateboard-grind-deterrents", "How grind deterrents work"),
              ("/fr/dissuasifs-anti-grind-skateboard", "Comment fonctionnent les dispositifs antiglisse")),
    "compare": (("/anti-skateboard-devices", "Comparing anti-skateboarding devices"),
                ("/fr/dispositifs-anti-planche", "Comparer les dispositifs anti-planche")),
}

# Each language has an introduction, table headers and rows, an example, and three FAQ pairs.
PAGES = {
    "/skate-stoppers": (
        ("grind", "steel"),
        (
            "Which edges need skate stoppers?",
            "Look for a continuous line of wax, metal transfer or chips along the outside corner of a ledge. Surface-mounted studs break up that line so a skateboard truck has less room to grind. Mark each worn stretch separately. A planter can have four sides and only one exposed approach.",
            ("Surface", "What to compare"),
            (
                ("Concrete planter", "A raised stud or low dome. Include the width of the cap and a photo of any cracked corners."),
                ("Granite or limestone", "Compare the footprint of each base with the flat part of the stone. Ask how the proposed fixing affects the finish."),
                ("Seat wall", "Identify where people sit before considering the outer edge. Include the seat height and any separate wood cap."),
            ),
            "One planter, two finishes",
            "For a plaza with brushed steel doors and a polished stone planter, ask for a brushed sample and a polished sample. Compare both from the entrance and at arm’s length in daylight. Record the finish you prefer separately from the steel grade.",
            (
                ("How many skate stoppers do I need?", "Send the length of each affected edge in metres, with corners and interruptions marked. The proposed layout should show the spacing and quantity for each run."),
                ("Should I request 304 or 316 stainless steel?", "Include exposure to road salt, coastal spray and cleaning products in the request. Ask for a comparison of 304 and 316 stainless steel for those conditions, including the fasteners."),
                ("Can a stud cover existing damage?", "A stud interrupts a grind. Chips, loose caps and cracks still need a separate repair assessment. Photograph the damage before requesting a layout."),
            ),
        ),
        (
            "Sur quels rebords installer des bloque-skate?",
            "Repérez les traces de cire, les marques de métal ou les éclats qui se suivent sur l’arête extérieure. Des plots fixés en surface interrompent la glisse des essieux de la planche. Mesurez chaque tronçon usé séparément. Une jardinière peut avoir quatre côtés et une seule face exposée.",
            ("Surface", "Éléments à comparer"),
            (
                ("Jardinière en béton", "Comparez un plot en saillie et un dôme discret. Indiquez la largeur du couronnement et joignez une photo des coins fissurés."),
                ("Granit ou calcaire", "Comparez la base de chaque modèle à la partie plane de la pierre. Demandez quel effet la fixation aurait sur le fini."),
                ("Muret servant de banc", "Repérez les places assises avant de considérer le rebord extérieur. Précisez la hauteur de l’assise et la présence d’un dessus en bois."),
            ),
            "Une jardinière, deux finis",
            "Pour un parvis avec des portes en acier brossé et une jardinière en pierre polie, demandez un échantillon brossé et un autre poli. Comparez-les de près et depuis l’entrée, à la lumière du jour. Indiquez séparément le fini voulu et la nuance d’acier.",
            (
                ("Combien de bloque-skate faut-il prévoir?", "Indiquez la longueur de chaque tronçon en mètres et marquez les angles et les interruptions. Le plan proposé devrait préciser l’espacement et le nombre de plots par tronçon."),
                ("Quel acier inoxydable choisir, le 304 ou le 316?", "Précisez l’exposition au sel de voirie, aux embruns et aux produits de nettoyage. Demandez de comparer les nuances 304 et 316 dans ces conditions, y compris pour les fixations."),
                ("Un plot peut-il masquer les dommages?", "Un plot interrompt la glisse. Les éclats, les chaperons instables et les fissures exigent une évaluation distincte. Photographiez les dommages avant de demander un plan de pose."),
            ),
        ),
    ),
    "/skateboard-deterrents-for-ledges": (
        ("decorative", "heritage"),
        (
            "Fit a low dome to the ledge",
            "On an architectural ledge, a rounded front or a bevel can leave very little flat stone for a mounting base. Measure the usable width as well as the overall depth. A close side view helps distinguish a solid granite cap from a thin stone facing.",
            ("Ledge detail", "What to request"),
            (
                ("Narrow planter cap", "A dimensioned drawing showing the base, dome height and distance from the edge."),
                ("Polished stone entrance", "Brushed and polished samples beside the existing trim, plus a close view of the fixing."),
                ("Heritage masonry", "A finish sample, a proposed location plan and a description of what remains after removal."),
            ),
            "A 90 mm cap with a bevel",
            "If the cap measures 90 mm across and the bevel takes up 20 mm, show both dimensions on the sketch. The remaining 70 mm is the flat strip to assess. Ask for a side view of the proposed dome on that strip before approving a quantity.",
            (
                ("Will a low-profile dome sit flush?", "A dome rises above the finished surface. Ask for its exposed height in millimetres and a drawing of the base underneath."),
                ("Can I remove a ledge stopper later?", "Some studs unscrew from an insert. The insert or hole may remain in the stone. Ask for the removal and repair steps before authorizing any drilling."),
                ("What if the ledge curves?", "Send a plan or overhead view and measure along the curve. Mark the joints between stones so the layout can account for each piece."),
            ),
        ),
        (
            "Adapter un dôme discret au rebord",
            "Un arrondi ou un chanfrein peut réduire de beaucoup la surface plane où poser la base d’un bloque-skate. Mesurez la largeur utile et la profondeur totale du rebord. Une photo de profil aide à distinguer un chaperon en granit massif d’un mince parement de pierre.",
            ("Type de rebord", "À demander"),
            (
                ("Couronnement étroit", "Un dessin coté indiquant la base, la hauteur du dôme et la distance par rapport à l’arête."),
                ("Entrée en pierre polie", "Des échantillons brossés et polis près des garnitures existantes, avec une vue rapprochée de la fixation."),
                ("Maçonnerie patrimoniale", "Un échantillon du fini, un plan d’implantation et une description des traces qui resteraient après le retrait."),
            ),
            "Un chaperon de 90 mm avec un chanfrein",
            "Si le chaperon mesure 90 mm de largeur et que le chanfrein en occupe 20, inscrivez les deux cotes sur le croquis. Il reste une bande plane de 70 mm à évaluer. Demandez une vue de profil du dôme sur cette bande avant de confirmer la quantité.",
            (
                ("Un dôme bas affleure-t-il la pierre?", "Le dôme dépasse la surface finie. Demandez sa hauteur apparente en millimètres et un dessin de la base."),
                ("Pourra-t-on enlever les plots plus tard?", "Certains plots se dévissent de leur douille. La douille ou le trou peut rester dans la pierre. Demandez comment se feront le retrait et la réparation avant d’autoriser le perçage."),
                ("Comment mesurer un rebord courbe?", "Joignez un plan ou une vue de dessus et mesurez la longueur en suivant la courbe. Marquez les joints pour que le plan de pose tienne compte de chaque pierre."),
            ),
        ),
    ),
    "/skateboard-deterrents-for-handrails": (
        ("rails", "compare"),
        (
            "Which part of the railing shows wear?",
            "A stair can have a handrail for support, a top rail on a guard and a separate low rail beside the landing. Mark the exact piece on a photo of the whole stair. If people rely on that piece for support, have the proposed detail reviewed for grip and accessibility before selecting hardware.",
            ("Option", "Questions for the site review"),
            (
                ("Clamp-on stop", "Does the clamp match the rail profile? Where would the set screws sit relative to the hand and brackets?"),
                ("Welded saddle", "Who can authorize a permanent change? How would the fabricator restore the finish around each weld?"),
                ("Adjacent surface", "Could the design address a nearby wall or approach instead and leave the handrail untouched?"),
            ),
            "Document a rail that changes shape",
            "A round rail on the stair may meet a square section at the landing. Supply the outside diameter of the round tube, both outside dimensions of the square section and a photo of the transition. Request a separate detail for each location.",
            (
                ("Can every handrail accept a skate stopper?", "No. A proposed fitting may interfere with a continuous grip. Ask the project designer to identify any areas that must stay clear and whether a different approach is needed."),
                ("Can a clamp come off later?", "A clamp can generally be unfastened. Ask how its contact surfaces may affect paint, powder coating or polished metal."),
                ("What should a review drawing include?", "Show the rail profile, nearby wall, brackets, proposed hardware and the path of a person’s hand through bends, ends and landings."),
            ),
        ),
        (
            "Quelle partie de la rampe est usée?",
            "Un escalier peut comporter une main courante, une lisse supérieure de garde-corps et une barre basse près du palier. Sur une photo de l’ensemble, indiquez la pièce visée. Si elle sert d’appui, faites examiner la prise en main et l’accessibilité avant de choisir un dispositif.",
            ("Option", "Questions pour l’examen sur place"),
            (
                ("Butée à collier", "Le collier épouse-t-il le profil de la barre? Où se trouveraient les vis de serrage par rapport à la main et aux supports?"),
                ("Butée soudée", "Qui peut autoriser une modification permanente? Comment le fabricant rétablirait-il le fini autour des soudures?"),
                ("Surface voisine", "Peut-on plutôt intervenir sur un muret voisin ou sur la voie d’approche et laisser la main courante intacte?"),
            ),
            "Décrire un changement de profil",
            "Le tube rond de l’escalier peut rejoindre une section carrée au palier. Indiquez le diamètre extérieur du tube et les deux dimensions extérieures de la section carrée. Joignez une photo de la jonction et demandez un détail pour chaque emplacement.",
            (
                ("Peut-on équiper toutes les mains courantes de bloque-skate?", "Non. Une butée pourrait gêner la prise continue. Demandez au concepteur de préciser les zones à laisser libres et d’évaluer les autres possibilités."),
                ("Peut-on retirer un collier?", "On peut généralement défaire un collier. Demandez quelles marques les points de contact risquent de laisser sur la peinture, le revêtement en poudre ou le métal poli."),
                ("Que doit montrer le dessin soumis pour examen?", "Représentez le profil, le mur voisin, les supports, le dispositif proposé et le trajet de la main dans les courbes, aux extrémités et aux paliers."),
            ),
        ),
    ),
    "/skateboard-deterrents-for-benches": (
        ("shelter", "winter"),
        (
            "Protect the edge people skate on",
            "On a park bench, the worn line may follow the front slat or the top of the backrest. A photo from each end shows where that line meets an armrest or a seat divider. Mark the areas people use to sit down, transfer or push themselves up so the review can keep them clear.",
            ("Bench type", "Detail to compare"),
            (
                ("Existing wood slats", "A surface-mounted detail that allows individual slats to be replaced. Record the slat thickness and width."),
                ("Formed metal seat", "A manufacturer’s detail for the curved edge, coating and access underneath."),
                ("New or rebuilt seat", "A recessed detail integrated into the shop drawing, with the exposed profile shown in section."),
            ),
            "Count bench models before counting units",
            "A shelter with six benches may have four original seats and two replacements. Photograph one of each model, record the quantity and mark the worn edge. Ask for a layout for each model, even if all six benches look alike from the street.",
            (
                ("Do I need the manufacturer’s model number?", "It helps. If the label is missing, send a full view, an end view and the dimensions of one representative slat or panel."),
                ("What if only the backrest is worn?", "Identify the top edge of the backrest as a separate item. Include a side view showing where a seated person leans against it."),
                ("How should I plan for repairs?", "Ask whether maintenance staff can replace a slat or remove a bench section without disturbing the rest of the hardware. Include spare parts as a separate item."),
            ),
        ),
        (
            "Cibler l’arête usée du banc",
            "Sur un banc de parc, les marques peuvent suivre la latte avant ou le haut du dossier. Une photo prise à chaque extrémité montre où cette ligne rencontre les accoudoirs ou les séparateurs. Indiquez les zones à garder libres pour s’asseoir, se transférer ou se relever.",
            ("Type de banc", "Détail à comparer"),
            (
                ("Lattes de bois existantes", "Une fixation en surface qui permet de remplacer chaque latte. Notez l’épaisseur et la largeur de la latte."),
                ("Assise en métal formé", "Un détail du fabricant qui tient compte du rebord arrondi, du revêtement et de l’accès par dessous."),
                ("Banc neuf ou remis à neuf", "Une fixation encastrée intégrée au dessin d’atelier, avec une coupe montrant la partie apparente."),
            ),
            "Compter les modèles avant les pièces",
            "Un abribus peut compter quatre bancs d’origine et deux bancs de remplacement. Photographiez un exemplaire de chaque modèle, indiquez la quantité et marquez l’arête usée. Demandez un plan par modèle, même si les six bancs se ressemblent depuis la rue.",
            (
                ("Faut-il le numéro de modèle du fabricant?", "Il est utile. Si l’étiquette a disparu, joignez une vue d’ensemble, une vue de côté et les dimensions d’une latte ou d’un panneau représentatif."),
                ("Et si seul le dossier porte des traces?", "Inscrivez le haut du dossier comme élément distinct. Joignez une photo de profil montrant où s’appuie le dos d’une personne assise."),
                ("Comment prévoir les réparations?", "Demandez si l’équipe d’entretien pourra changer une latte ou une section du banc sans démonter les autres fixations. Faites chiffrer les pièces de rechange séparément."),
            ),
        ),
    ),
    "/skateboard-deterrents-for-concrete": (
        ("winter", "walls"),
        (
            "What is behind the concrete edge?",
            "A planter poured in place, a precast cap and a thin facing can look identical from above. Photograph an end or a joint. For epoxy-anchored skate stoppers, the person specifying the anchorage needs to know the thickness and condition of the material beneath the stud.",
            ("Site condition", "Information to include"),
            (
                ("Cast-in-place wall", "Wall thickness, locations of construction joints and any available reinforcement drawings."),
                ("Separate precast cap", "Length and thickness of each piece, visible seams and how the cap connects to the wall."),
                ("Weathered corner", "Close views of cracks, flaking or prior patches. Ask for a separate allowance for repairs."),
            ),
            "Plan for a winter installation",
            "A loading entrance may need to reopen by morning. Ask the installer to compare the expected concrete temperature with the adhesive manufacturer’s curing instructions and tell you when the area could reopen. Include de-icing salt and snow-clearing equipment in the site description.",
            (
                ("Does a photo establish anchor depth?", "No. The proposed depth depends on the selected anchoring system, concrete condition, available thickness and edge distances. Ask for a project-specific detail."),
                ("What if the concrete has a waterproof coating?", "Include the coating or membrane drawings and the owner’s restrictions on penetrations. Ask the project team to review those limits before choosing a fixing."),
                ("Can a chipped cap be priced separately?", "Request separate line items for the damaged sections and for deterrents on sound concrete. Identify each repair on the same plan used for the hardware."),
            ),
        ),
        (
            "Que trouve-t-on sous le rebord de béton?",
            "Vu du dessus, un chaperon préfabriqué peut ressembler à un mur coulé sur place ou à un mince parement. Photographiez une extrémité ou un joint. Pour des plots à ancrage époxy, la personne qui choisit les ancrages doit connaître l’épaisseur et l’état du béton sous chaque plot.",
            ("État des lieux", "Renseignements à fournir"),
            (
                ("Mur coulé sur place", "Épaisseur du mur, emplacement des joints de construction et plans d’armature disponibles."),
                ("Chaperon préfabriqué", "Longueur et épaisseur de chaque pièce, joints visibles et mode de fixation au mur."),
                ("Coin abîmé", "Gros plans des fissures, de l’écaillage ou des réparations antérieures. Demandez un prix distinct pour la remise en état."),
            ),
            "Prévoir une pose en hiver",
            "L’accès à un quai de livraison doit parfois rouvrir dès le matin. Demandez à l’installateur de comparer la température prévue du béton aux consignes de durcissement de l’adhésif et de préciser l’heure de réouverture possible. Mentionnez les sels de déglaçage et la machinerie de déneigement.",
            (
                ("Une photo suffit-elle à déterminer la profondeur d’ancrage?", "Non. Celle-ci dépend du système retenu, de l’état du béton, de l’épaisseur disponible et de la distance aux bords. Demandez un détail propre au projet."),
                ("Le béton est recouvert d’une membrane. Que fournir?", "Joignez les plans d’étanchéité et les restrictions du propriétaire sur le perçage. Faites examiner ces contraintes avant de choisir la fixation."),
                ("Peut-on chiffrer séparément la réparation d’un chaperon?", "Prévoyez des postes distincts pour les sections endommagées et pour les dispositifs sur béton sain. Situez chaque réparation sur le plan de pose."),
            ),
        ),
    ),
    "/skateboard-deterrents-for-sidewalks": (
        ("walls", "grind"),
        (
            "Compare edge strips with individual studs",
            "Sidewalk skateboard deterrents address raised edges beside the walkway, such as long planter caps and plaza walls. The walking surface stays clear. A notched stainless steel strip follows the line of a long, straight edge. Individual studs let you focus on short stretches of wear.",
            ("Edge layout", "Option to review"),
            (
                ("Long straight run", "A linear strip with a drawing of each section, connection and end treatment."),
                ("Several short runs", "Individual studs or domes, priced by segment so unaffected stretches can stay clear."),
                ("Expansion joints or curves", "A segmented layout showing where each section ends and how the design allows for movement."),
            ),
            "Measure around breaks in the wall",
            "A 12 m frontage with a 2 m opening can have a 4 m ledge on one side and a 6 m ledge on the other. Submit those two lengths separately. Ask for strip and stud options on the longer section and a separate price for the short one.",
            (
                ("Where would a strip go beside a sidewalk?", "Identify the raised wall or planter edge on a photo showing the full pedestrian route. Flag ramps, seating, crossings and areas used for snow storage."),
                ("How do I compare two quotes?", "Check the covered length, number of pieces, end details, fasteners and labour. Confirm whether cutting and restoring the finish at corners are included."),
                ("Should I show the snow-clearing route?", "Yes. Mark the side used by plows and sweepers and any places where equipment turns. Include the clearance your maintenance team needs."),
            ),
        ),
        (
            "Comparer les bandes de rive et les plots",
            "Les dispositifs pour trottoirs visent les rebords surélevés qui longent le passage, comme le dessus d’une jardinière ou d’un muret. Le cheminement piéton reste libre. Une bande crantée en acier inoxydable suit une longue arête droite. Les plots individuels permettent de cibler de courtes sections usées.",
            ("Tracé du rebord", "Option à examiner"),
            (
                ("Longue section droite", "Une bande de rive avec un dessin des sections, des raccords et des extrémités."),
                ("Plusieurs sections courtes", "Des plots ou des dômes chiffrés par tronçon pour laisser les parties intactes dégagées."),
                ("Joints de dilatation ou courbes", "Un plan par segment qui indique les extrémités et les jeux prévus aux joints."),
            ),
            "Mesurer chaque côté d’une ouverture",
            "Une façade de 12 m avec un passage de 2 m peut comporter un muret de 4 m d’un côté et de 6 m de l’autre. Indiquez les deux longueurs. Demandez de comparer bandes et plots sur le tronçon le plus long et de chiffrer le plus court séparément.",
            (
                ("Où placer une bande le long du trottoir?", "Indiquez le rebord surélevé du muret ou de la jardinière sur une photo du parcours piéton. Signalez les rampes, les sièges, les traverses et les zones où l’on entasse la neige."),
                ("Comment comparer deux soumissions?", "Vérifiez la longueur couverte, le nombre de pièces, les extrémités, les fixations et la main-d’œuvre. Demandez si la coupe et les retouches de finition aux angles sont comprises."),
                ("Faut-il indiquer le trajet de déneigement?", "Oui. Montrez le côté emprunté par les chasse-neige et les balayeuses ainsi que les virages. Précisez le dégagement dont l’équipe d’entretien a besoin."),
            ),
        ),
    ),
    "/municipalities-parks": (
        ("walls", "signs"),
        (
            "Turn a park inspection into a bid list",
            "For a municipal skate stopper project, start with the park map and the last repair records. Give each affected bench, planter and plaza wall a reference number. A crew can then match a photo to a particular edge, and bidders can price the same work.",
            ("Park feature", "What to put on the list"),
            (
                ("Public benches", "Count each model separately. Distinguish wear on the seat edge from marks along the backrest."),
                ("Planters and seat walls", "Measure worn runs in metres. Mark seating areas, corners and nearby pedestrian routes."),
                ("Public art or historic stone", "Identify the custodian and any restrictions on attachment. Keep these items separate for review."),
            ),
            "Compare a pilot with the full park",
            "For three plazas with different paving, request one base price for the most frequently repaired site and separate prices for the other two. Photograph the pilot area from the same spot before and after the season and compare maintenance records.",
            (
                ("What should each bidder supply?", "Request a marked layout, material and finish, fixing detail, quantities, site access requirements and a separate labour line. Ask bidders to list exclusions."),
                ("How can the parks crew compare upkeep?", "Ask for the replacement part reference, tools needed for removal and a sample inspection checklist. Record subsequent work under the same asset number."),
                ("Can a municipality limit the work to one area?", "Yes. Mark the affected edges and any designated skating areas on the plan so the proposed hardware and signage reflect the park’s intended uses."),
            ),
        ),
        (
            "Préparer un bordereau à partir de la tournée des parcs",
            "Pour un projet municipal de bloque-skate, réunissez le plan du parc et les derniers rapports de réparation. Attribuez un numéro à chaque banc, jardinière ou muret touché. L’équipe pourra relier chaque photo au bon rebord et les soumissionnaires pourront chiffrer les mêmes travaux.",
            ("Mobilier ou ouvrage", "Détail à inscrire"),
            (
                ("Bancs publics", "Comptez chaque modèle séparément. Distinguez l’usure de l’assise des marques sur le dossier."),
                ("Jardinières et murets", "Mesurez les tronçons usés en mètres. Indiquez les places assises, les angles et les passages piétons."),
                ("Œuvre d’art ou pierre ancienne", "Précisez qui en a la garde et les restrictions de fixation. Réservez ces éléments pour un examen distinct."),
            ),
            "Comparer un projet pilote à l’ensemble du parc",
            "Pour trois places aux revêtements différents, demandez un prix de base pour celle qui exige le plus de réparations et un prix distinct pour chacune des autres. Photographiez la zone pilote du même point de vue avant et après la saison, puis comparez les rapports d’entretien.",
            (
                ("Que demander à chaque soumissionnaire?", "Demandez un plan annoté, les matériaux et les finis, un détail de fixation, les quantités, les besoins d’accès et un poste de main-d’œuvre distinct. Faites préciser les exclusions."),
                ("Comment comparer les besoins d’entretien?", "Demandez le numéro de la pièce de remplacement, les outils nécessaires au démontage et une fiche d’inspection type. Consignez les travaux sous le même numéro d’inventaire."),
                ("La Ville peut-elle limiter les travaux à une zone?", "Oui. Marquez les rebords touchés et les espaces réservés à la pratique de la planche à roulettes afin d’adapter les dispositifs et la signalisation aux usages du parc."),
            ),
        ),
    ),
    "/transit-authorities": (
        ("shelter", "rails"),
        (
            "Group stops by shelter and bench model",
            "Two stops on the same transit route can have different seat profiles, owners and maintenance access. For a skate stopper request, use the stop ID and travel direction to identify each location. Group only the assemblies that share the same dimensions and fixing detail.",
            ("Location", "Detail for the review"),
            (
                ("Bus shelter", "Seat model, worn edge, dividers, glazing clearance and access to replace a slat."),
                ("Station entrance", "A view of the whole railing, identifying the parts passengers use for support."),
                ("Forecourt near bike parking", "Lengths of exposed planter edges and the space needed for bikes, sweeping and passenger circulation."),
            ),
            "Plan a sample installation by stop ID",
            "Choose one shelter that represents the most common bench model. Ask operations staff to review the proposed work window and passenger access. Record the approved detail against that bench model before pricing the next group of stops.",
            (
                ("Can a single layout cover both directions?", "Only after checking both shelters. A mirror-image seat or different glass panel can change access to the fixing points."),
                ("Should platform edges be included?", "Keep operational platform edges outside a routine street furniture request. Refer concerns there to the transit authority’s engineering team for a dedicated review."),
                ("Which documents help with maintenance?", "Request an annotated photo, part numbers and a replacement procedure indexed by both shelter model and stop ID."),
            ),
        ),
        (
            "Regrouper les arrêts par modèle d’abribus et de banc",
            "Sur une même ligne, le profil des sièges, le propriétaire du mobilier et l’accès pour l’entretien peuvent varier. Pour une demande de bloque-skate, indiquez le numéro de chaque arrêt et le sens du trajet. Regroupez uniquement les ensembles de mêmes dimensions dont les fixations sont identiques.",
            ("Emplacement", "Détail à vérifier"),
            (
                ("Abribus", "Modèle de siège, rebord usé, séparateurs, espace près du vitrage et accès pour changer une latte."),
                ("Entrée de station", "Vue d’ensemble de la rampe avec les parties qui servent d’appui aux voyageurs."),
                ("Parvis près des supports à vélos", "Longueur des rebords exposés et espace nécessaire aux vélos, au balayage et aux déplacements des voyageurs."),
            ),
            "Planifier un essai à un arrêt précis",
            "Choisissez un abribus équipé du modèle de banc le plus courant. Faites examiner la plage horaire des travaux et l’accès des voyageurs par l’équipe d’exploitation. Associez le détail approuvé à ce modèle de banc avant de chiffrer le groupe d’arrêts suivant.",
            (
                ("Le même plan convient-il aux deux sens du trajet?", "Il faut vérifier les deux abribus. Un siège inversé ou un panneau vitré différent peut modifier l’accès aux points de fixation."),
                ("Faut-il inclure les bords de quai?", "Traitez les bords de quai en exploitation séparément du mobilier urbain. Confiez leur examen à l’équipe d’ingénierie de la société de transport."),
                ("Quels documents facilitent l’entretien?", "Demandez une photo annotée, les numéros de pièces et une procédure de remplacement classée par modèle d’abribus et par numéro d’arrêt."),
            ),
        ),
    ),
    "/schools-universities": (
        ("rails", "signs"),
        (
            "Follow the route from the bike racks to the doors",
            "At schools and universities, a worn courtyard wall often doubles as lunchtime seating. Walk the approach with facilities staff during a busy period. Mark the edges that show grind damage and the places students use to sit, queue or reach an entrance.",
            ("Campus location", "What to record"),
            (
                ("Library steps", "Identify the handrail and any adjacent wall separately. Show the approach to the accessible entrance."),
                ("Courtyard benches", "Photograph the worn slat or backrest and note which seats need to remain available during work."),
                ("Bike parking", "Mark the ends of the rack area and where people wheel bikes past the ledge."),
            ),
            "Separate the school calendar from the work list",
            "A library may stay open during term break while an academic building closes. Put each building on its own line and give the dates that facilities staff can provide access. Ask the bidder to identify any return visits needed before classes resume.",
            (
                ("How can a school board combine several sites?", "Use a shared inventory with a school ID, building, surface type, length and photo reference. Ask for individual site totals and a combined option."),
                ("Should an existing stair rail be included?", "Identify it for review by the campus accessibility and design teams before specifying hardware. Include a separate photo of the adjacent wall or ledge."),
                ("What photos should a school send?", "Use a wide view of the empty area and a close-up of the damage with a scale. Crop out students, name tags and other identifying details."),
            ),
        ),
        (
            "Suivre le trajet des supports à vélos jusqu’à l’entrée",
            "Dans les écoles et les universités, un muret usé sert souvent de banc à l’heure du dîner. Parcourez les lieux avec l’équipe des ressources matérielles à une heure de pointe. Repérez les traces de glisse et les endroits où les élèves s’assoient, font la file ou accèdent au bâtiment.",
            ("Lieu", "Éléments à relever"),
            (
                ("Escalier de la bibliothèque", "Distinguez la main courante du muret voisin. Montrez le trajet qui mène à l’entrée accessible."),
                ("Bancs de la cour", "Photographiez la latte ou le dossier usé. Indiquez les sièges qui doivent rester disponibles pendant les travaux."),
                ("Stationnement pour vélos", "Marquez les limites de la zone et le passage des personnes qui poussent leur vélo le long du rebord."),
            ),
            "Prévoir les travaux selon le calendrier scolaire",
            "La bibliothèque peut rester ouverte pendant la semaine de relâche alors qu’un pavillon ferme. Prévoyez une ligne par bâtiment et indiquez les dates d’accès possibles. Demandez au soumissionnaire de préciser si des visites supplémentaires sont nécessaires avant la reprise des cours.",
            (
                ("Comment regrouper plusieurs écoles?", "Utilisez un inventaire commun indiquant le code de l’école, le bâtiment, la surface, la longueur et le numéro de photo. Demandez un total par école et un prix de groupe."),
                ("Faut-il inclure la rampe d’escalier existante?", "Signalez-la aux équipes responsables de la conception et de l’accessibilité du campus avant de choisir un bloque-skate. Ajoutez une photo distincte du muret ou du rebord voisin."),
                ("Quelles photos une école devrait-elle envoyer?", "Prenez une vue d’ensemble de l’espace vide et un gros plan des dommages avec une règle. Excluez du cadre les élèves, les porte-noms et les autres éléments permettant de les identifier."),
            ),
        ),
    ),
    "/commercial-real-estate": (
        ("decorative", "steel"),
        (
            "Match the finish across a property portfolio",
            "A commercial property manager can standardize the appearance of skate stoppers across several buildings while adapting the fixing to each surface. Start with a sample beside the entrance trim. Record the finish, then list the granite, concrete and metal edges separately.",
            ("Area", "Decision for the property team"),
            (
                ("Tenant frontage", "Confirm which party controls the ledge and who approves visible changes beside the storefront."),
                ("Lobby planters", "Compare samples under lobby lighting and from the main exterior approach."),
                ("Garage entrance wall", "Identify the worn section, exposure to road salt and access restrictions during vehicle movements."),
            ),
            "Compare the cost of working after hours",
            "For two towers sharing a plaza, request one option during regular maintenance hours and another outside tenant hours. List loading access, security escorts, noise restrictions and cleanup in both options so you can compare the labour allowances.",
            (
                ("Can all buildings use one specification?", "A portfolio standard can describe the visible profile and finish. Attach a schedule showing the material, dimensions and mounting detail for each building."),
                ("What should go in a tenant approval package?", "Include a photo from the tenant entrance, a close view of the proposed finish, the marked layout and the proposed access window."),
                ("How can I compare installation with recurring repairs?", "Use actual repair invoices for each edge. Compare those records with the quoted installation, future inspection and part replacement costs over the same period."),
            ),
        ),
        (
            "Harmoniser les finis d’un parc immobilier",
            "Le gestionnaire d’un immeuble commercial peut reprendre le même aspect de bloque-skate à plusieurs adresses tout en adaptant les fixations à chaque surface. Comparez un échantillon à la garniture de l’entrée. Notez le fini retenu, puis distinguez les rebords en granit, en béton et en métal.",
            ("Zone", "Décision à prendre"),
            (
                ("Devanture louée", "Précisez qui gère le rebord et qui approuve les modifications visibles près de la vitrine."),
                ("Jardinières du hall", "Comparez les échantillons sous l’éclairage du hall et depuis l’allée principale à l’extérieur."),
                ("Muret d’entrée du garage", "Indiquez la section usée, l’exposition au sel de voirie et les contraintes d’accès liées à la circulation des véhicules."),
            ),
            "Chiffrer les travaux hors des heures d’ouverture",
            "Pour deux tours qui partagent un parvis, demandez une option durant les heures d’entretien habituelles et une autre après le départ des locataires. Précisez dans les deux cas l’accès au quai, l’accompagnement par la sécurité, les restrictions de bruit et le nettoyage pour comparer les coûts de main-d’œuvre.",
            (
                ("Peut-on utiliser un devis commun à tous les immeubles?", "Le devis commun peut décrire le profil visible et le fini. Joignez un tableau des matériaux, dimensions et fixations propres à chaque bâtiment."),
                ("Que présenter au locataire pour approbation?", "Incluez une photo depuis son entrée, un gros plan du fini envisagé, le plan annoté et les heures d’accès proposées."),
                ("Comment comparer le coût de la pose à celui des réparations?", "Reprenez les factures de réparation de chaque rebord. Comparez-les au coût proposé de la pose, des inspections et du remplacement des pièces sur une même période."),
            ),
        ),
    ),
    "/retail-storefronts": (
        ("decorative", "signs"),
        (
            "Look at the ledge from both sides of the window",
            "The stone below a shop window can be visible from the street and from the display inside. Mark where the scuffs begin and end. A low-profile deterrent may suit a narrow sill, while a separate planter or sign base may call for a different finish.",
            ("Storefront feature", "What the supplier needs"),
            (
                ("Window sill", "Flat width, distance to the glass and a photo showing the frame and any drainage openings."),
                ("Sign base", "Panel material and how staff open it for service. Show doors, screws and access covers."),
                ("Patio divider", "Whether the divider is permanent or seasonal and where customers sit beside it."),
            ),
            "Keep a seasonal display in view",
            "For a window that changes every month, mark the space staff use for cleaning and display work. Compare the outline of a proposed dome against the bottom of the display from across the sidewalk. Include opening hours and delivery times with your request.",
            (
                ("What if the store is leased?", "Confirm who can approve alterations to the exterior. Share a marked photo and the proposed attachment detail with the person responsible for the façade."),
                ("Should I ask for supply only or installation too?", "If the landlord has a preferred contractor, request a supply-only option with fixing details. For an installed option, ask who handles surface preparation and cleanup."),
                ("Can I use the same model at every branch?", "Compare sill widths and materials first. Group similar storefronts together and flag the exceptions for a separate detail."),
            ),
        ),
        (
            "Examiner le rebord des deux côtés de la vitrine",
            "Le rebord de pierre sous une vitrine se voit parfois de la rue et de l’intérieur du commerce. Marquez le début et la fin des éraflures. Un bloque-skate discret peut convenir à un appui étroit. Une jardinière ou un socle d’enseigne peut demander un autre fini.",
            ("Élément de la devanture", "Renseignements à fournir"),
            (
                ("Appui de vitrine", "Largeur plane, distance du vitrage et photo du cadre avec les ouvertures de drainage."),
                ("Socle d’enseigne", "Matériau des panneaux et mode d’accès pour l’entretien. Montrez les portes, les vis et les trappes."),
                ("Séparation de terrasse", "Installation permanente ou saisonnière et emplacement des places assises le long de la séparation."),
            ),
            "Garder la vitrine bien visible",
            "Si l’étalage change tous les mois, précisez l’espace dont le personnel a besoin pour le nettoyage et la mise en place. Depuis l’autre côté du trottoir, comparez le profil du dôme proposé au bas de l’étalage. Joignez les heures d’ouverture et de livraison à votre demande.",
            (
                ("Et si je loue mon local?", "Vérifiez qui peut approuver les modifications à l’extérieur. Transmettez une photo annotée et le détail de fixation à la personne responsable de la façade."),
                ("Faut-il demander la fourniture seule ou la pose aussi?", "Si le propriétaire a déjà un entrepreneur, demandez un prix pour les pièces avec les détails de fixation. Pour une offre incluant la pose, faites préciser qui prépare la surface et nettoie les lieux."),
                ("Un seul modèle peut-il convenir à toutes les succursales?", "Comparez d’abord les largeurs et les matériaux des appuis. Regroupez les devantures semblables et signalez les exceptions à étudier séparément."),
            ),
        ),
    ),
    "/condominiums-hoas": (
        ("decorative", "winter"),
        (
            "Give the board two comparable options",
            "For a condo or homeowners’ association, put the damage, proposed locations and work limits on a single plan. Label each edge so residents can see which parts of the common area would change. Compare a proposal for the worn areas with an option that covers the full courtyard.",
            ("Common area", "Question for the board"),
            (
                ("Entrance plaza", "Which finish matches the doors and is visible from nearby suites?"),
                ("Shared benches", "Which edges show wear, and where do residents sit or use armrests for support?"),
                ("Garage entry", "Who clears snow here and what access must stay open during the work?"),
            ),
            "Prepare a vote on a courtyard project",
            "If two planter walls show fresh marks and a third is intact, ask for the two worn walls as the base scope. Show the extra cost of the third separately. Include an image of the proposed finish and the contractor’s exclusions with each option.",
            (
                ("What belongs in the meeting package?", "Provide a marked plan, dated photos without identifiable residents, a finish sample and itemized quotes covering the same lengths."),
                ("Can the work be phased?", "Ask for a price by location with separate mobilization costs. That lets the board compare completing the work together with scheduling a second visit."),
                ("How can we track the decision after approval?", "Record the selected option, approved locations and finish on the plan. Keep the final parts list and maintenance instructions with the building records."),
            ),
        ),
        (
            "Présenter deux options comparables au conseil",
            "Pour une copropriété ou une association de propriétaires, regroupez sur un seul plan les dommages, les emplacements proposés et les limites des travaux. Nommez chaque rebord pour que les résidents voient quelles parties communes changeraient. Comparez une intervention ciblée à une option plus étendue.",
            ("Partie commune", "Question pour le conseil"),
            (
                ("Parvis de l’entrée", "Quel fini s’agence aux portes et que verra-t-on depuis les logements voisins?"),
                ("Bancs communs", "Quelles arêtes portent des marques? Où les résidents s’assoient-ils et prennent-ils appui sur les accoudoirs?"),
                ("Entrée du garage", "Qui déneige cette zone et quels accès doivent rester ouverts pendant les travaux?"),
            ),
            "Préparer le vote sur les travaux dans la cour",
            "Si deux jardinières portent des marques récentes et qu’une troisième est intacte, faites chiffrer les deux premières dans l’offre de base. Présentez le coût de la troisième séparément. Joignez une image du fini des bloque-skate et les exclusions de l’entrepreneur à chaque option.",
            (
                ("Que joindre au dossier de la réunion?", "Fournissez un plan annoté, des photos datées sans résidents identifiables, un échantillon du fini et des soumissions détaillées portant sur les mêmes longueurs."),
                ("Peut-on procéder par étapes?", "Demandez un prix par emplacement et des frais de mobilisation distincts. Le conseil pourra comparer les travaux en une étape au coût d’une deuxième visite."),
                ("Comment garder une trace de la décision?", "Inscrivez sur le plan l’option retenue, les emplacements approuvés et le fini. Conservez la liste des pièces et les consignes d’entretien dans les dossiers de l’immeuble."),
            ),
        ),
    ),
    "/government-heritage": (
        ("heritage", "decorative"),
        (
            "Show what would remain after removal",
            "For a civic building or heritage plaza, the most useful drawing often shows the surface after a skate stopper comes off. Ask the project team to distinguish original material from later repairs and to identify where physical intervention is acceptable before choosing a finish.",
            ("Site feature", "Evidence for the review"),
            (
                ("Historic stone cap", "A condition photograph, a map of joints and repairs, and a description of any material the fixing would remove."),
                ("Memorial or sculpture base", "An annotated view identifying the custodian, sightlines and areas excluded from the proposal."),
                ("Public entrance", "A wide view of the approach, a side view of the profile and a sample under natural light."),
            ),
            "Compare patina samples without altering the stone",
            "For a limestone wall beside bronze doors, photograph two loose samples against the same background. Ask the reviewer to record which colour, texture and reflectivity they prefer. Keep that decision separate from approval of the fixing method.",
            (
                ("Does a removable fitting leave the surface intact?", "An unscrewed fitting can leave an insert, a hole or a colour difference. Ask for a written removal and reinstatement proposal for the specific material."),
                ("What if the custodian rules out drilling?", "State that constraint in the brief. Ask the conservation team to consider changes to the approach, signage or an adjacent modern element before specifying hardware."),
                ("How should I structure a public tender?", "Separate samples and review time, surface preparation, hardware, installation and making good. Identify who accepts each stage and what documentation bidders should include."),
            ),
        ),
        (
            "Montrer ce qui restera après le retrait",
            "Pour un bâtiment public ou une place patrimoniale, le dessin le plus utile montre souvent la surface après le retrait du bloque-skate. Avant de choisir un fini, demandez à l’équipe de distinguer les matériaux d’origine des réparations plus récentes et de préciser où une intervention est acceptable.",
            ("Élément du site", "Documents à examiner"),
            (
                ("Chaperon en pierre ancienne", "Photo de l’état actuel, relevé des joints et des réparations, description de la matière que la fixation enlèverait."),
                ("Socle de monument ou de sculpture", "Vue annotée indiquant le responsable de l’œuvre, les axes de vue et les zones exclues du projet."),
                ("Entrée publique", "Vue d’ensemble de l’approche, vue de profil du dispositif et échantillon à la lumière naturelle."),
            ),
            "Comparer les patines sans modifier la pierre",
            "Pour un muret de calcaire près de portes en bronze, photographiez deux échantillons non fixés sur le même fond. Demandez à la personne chargée de l’examen de préciser la couleur, la texture et le degré de brillance qu’elle préfère. Faites approuver le mode de fixation séparément.",
            (
                ("Une pièce amovible laisse-t-elle la surface intacte?", "Une fois la pièce dévissée, il peut rester une douille, un trou ou une différence de couleur. Demandez une proposition écrite de retrait et de remise en état adaptée au matériau."),
                ("Que faire si le perçage est exclu?", "Inscrivez cette contrainte au devis. Demandez à l’équipe de conservation d’étudier le parcours d’approche, la signalisation ou un élément moderne voisin avant de choisir la quincaillerie."),
                ("Comment structurer l’appel d’offres public?", "Distinguez les échantillons et le délai d’examen, la préparation des surfaces, les pièces, la pose et la remise en état. Précisez qui accepte chaque étape et quels documents doivent accompagner la soumission."),
            ),
        ),
    ),
}


def render(en_path, fr=False):
    """Render buyer guidance after the page's existing hero and before its call to action."""
    links, english, french = PAGES[en_path]
    heading, intro, labels, rows, example, body, questions = french if fr else english
    columns = ''.join(f'<th scope="col">{escape(label)}</th>' for label in labels)
    entries = ''.join(f'<tr><th scope="row">{escape(label)}</th><td>{escape(text)}</td></tr>'
                      for label, text in rows)
    faq = ''.join(f'<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>'
                  for q, a in questions)
    further = []
    for key in links:
        path, label = LINKS[key][int(bool(fr))]
        further.append(f'<li><a href="{escape(path)}">{escape(label)}</a></li>')
    title = 'Questions fréquentes' if fr else 'Frequently asked questions'
    guides = 'Pour aller plus loin' if fr else 'Further reading'
    return (
        '<section class="reading"><div class="wrap prose">'
        f'<h2>{escape(heading)}</h2><p>{escape(intro)}</p>'
        f'<table aria-label="{escape(heading)}"><thead><tr>{columns}</tr></thead>'
        f'<tbody>{entries}</tbody></table>'
        f'<h2>{escape(example)}</h2><p>{escape(body)}</p>'
        f'<h2>{title}</h2>{faq}'
        f'<h3>{guides}</h3><ul>{"".join(further)}</ul>'
        '</div></section>'
    )
