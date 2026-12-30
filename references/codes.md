# Index des codes du look book

L'utilisateur choisit souvent une animation par son **code** (« mets du P03 », « la scène 5 en B14 »). Ce fichier donne, pour chaque code, la recette du moteur. Cherche d'abord le code ici, puis règle la scène avec `lookbook.md` (format court) ou `premium.md` (premium et nouvelles scènes).

Chaque code a sa vignette dans `vignettes/<code>.jpg` (ex. `vignettes/P3.jpg`, `vignettes/P3-produit.jpg`, `vignettes/L4.jpg`) : montre-la à l'utilisateur quand tu proposes ce code.

## Lire un code
- **Lettre = onglet du look book** : `L` = Format court (17 looks), `P` = Premium 16:9 (17 looks), `A` = Face caméra verticale (10 looks), `B` = Motion design éducatif (20 looks), `E` = Éditorial crème (15 looks, sans visage), `X` = Effets derrière toi (31 looks, face caméra), `O` = Objets illustrés (21 looks, face caméra), `SS` = interfaces Stageshow, `M` = Motion explicatif (24 looks, 9:16 et 16:9, scène `motion`, voir `motion.md`), `K` = Studio premium (88 looks, 16:9 et 9:16, voir `studio.md`), `C` = Cinéma (45 looks, 9:16, pubs et lancements d'application, voir `cinema.md`), `D` = Affiche vivante (44 looks, 9:16, objets détourés et grands titres, voir `affiche.md`).
- **Numéro** : `P3`, `P03` et `p3` désignent le même look. Dans le look book, l'onglet Format court numérote ses fiches sans lettre (« 4. Badge d'étape ») : c'est `L4`.
- **Fidélité** : ✅ le moteur refait le look ; ≈ le moteur s'en approche (dis-le à l'utilisateur) ; ↪ le moteur ne sait pas le faire, propose le remplacement indiqué et demande s'il convient avant de fabriquer.
- Les looks premium (`P`) marchent en 16:9 comme en 9:16. Les looks `L` et `A` sont pensés pour le 9:16.
- Un look **face caméra** demande une vidéo de la personne (`source`) ; sans vidéo, utilise la version **sans visage** indiquée.

## L · Format court (onglet « Format court »)
| Code | Look | Recette | Fidélité |
|---|---|---|---|
| L1 | Studio sombre + sous-titres mixtes | `short` + `captions.style:"mix"`, `look:"studio"` | ✅ |
| L2 | Carte d'interface sous le texte | `ui` `app` / `prompt` / `notif` / `video` / `comment` sur `short` ou `stage` | ✅ |
| L3 | Compteur d'argent, prix barré | `ui` `counter` (montants fournis par le client) ; `strike` (`old`, `new`) | ✅ |
| L4 | Badge d'étape en losange | `ui` `step` (`n`, `title`) ; sans visage : `stage` + `step:{n,title}` | ✅ |
| L5 | Plein écran bleu « Apple » | `stage` `bg:"blue"` + `layout` `single` / `stack` | ✅ |
| L6 | Écran partagé haut / bas | `stage` `split:0.5` | ✅ |
| L7 | Papier crème explicatif | `stage` `bg:"paper"`, `annot` (traits, grille, barres) | ✅ |
| L8 | Mur et carrousel de cartes | `stage` `layout:"wall"` ou `"carousel"` + `cards` | ✅ |
| L9 | Publication surlignée inclinée | `post` (`title` avec le *montant* surligné, `tilt`, `zoomTo`) | ✅ |
| L10 | Timeline verticale | `timeline` (`steps`) | ✅ |
| L11 | Profil construit ligne à ligne | `profile` (`bio` s'écrit ligne par ligne) | ✅ |
| L12 | Chrono circulaire | `ui` `timer` (`from`, `rate`, `unit`) | ✅ |
| L13 | Variante vert néon | `"look":"green"` | ✅ |
| L14 | Variante violet script | `"look":"violet"` (`hl` passe en script) | ✅ |
| L15 | Avant / après (deux cadres verticaux) | `ba` (`before`, `after`, `la`, `lb`, `ratio:1.6`) ; avec deux vidéos : deux rendus côte à côte au montage | ≈ |
| L16 | Transitions floues | `"fx":"blur"` (entrée) et `"out":"blur"` (sortie) sur toute scène | ✅ |
| L17 | Appel à commenter le mot-clé | `ui` `comment` (`text`:"MOT", `w`:0.62) | ✅ |

## P · Premium 16:9 (onglet « Premium 16:9 »)
| Code | Look | Recette | Fidélité |
|---|---|---|---|
| P1 | Sous-titres premium dans le tiers bas | `pface` + `captions:{style:"mix",band:true}` | ✅ |
| P2 | Losanges de chapitre | `chapter` (`kicker`, `title`) ou `ui` `step` | ✅ |
| P3 | Carte verticale dans un cadre arrondi | avec visage : `pside` (`src`, `label`) ; sans visage ou produit : `frame` (`src`, `title`, `logo`, `ui` autour) | ✅ |
| P4 | Podium de classement | `podium` (`items:[{rank,value,src,h}]`) | ✅ |
| P5 | Compte à rebours lumineux | `countdown` (`from`, `rate`) — seulement pour un vrai délai | ✅ |
| P6 | Fenêtre d'assistant qui tape | `window` (`hello`, `text`) | ✅ |
| P7 | Cubes lumineux des principes | `cubes` (`items`, `active`) | ✅ |
| P8 | Texte plein écran contrasté | `ptext` (`lines`, une ligne `big`) ; sur fond clair : `light:true` | ✅ |
| P9 | Un seul objet centré, ombre portée | `pobject` (`src` détouré, `text`, `light`, `logo`, `big`) | ✅ |
| P10 | Avant / après avec flèche | `ba` (`gray:true` grise l'avant ; `light:true` fond clair) | ✅ |
| P11 | Mur de cartes en perspective | `deck` (`cards`, `title`) | ✅ |
| P12 | Hook visage + texte + visuel | `pface` (`hook`, `callout:{name,role}`) | ✅ |
| P13 | Graphiques et chiffres | `graph`, `curve` (courbe qui monte puis chute), `podium` ou `ui` `counter` | ✅ |
| P14 | Interface néon | ↪ `phoneui` sur thème `tech`, ou démo Stageshow `hero-grid` | ↪ |
| P15 | Couleurs 60-30-10 | `palette` (`colors` : principale, secondaire, accent) | ✅ |
| P16 | B-roll cinématique + texte | `photo` (photo plein écran, zoom lent, titre, mot géant) ou `cutaway` | ✅ |
| P17 | Frise du processus | `timeline` ou `stage` `layout:"row"` ; liste qui se coche : `xlist` `mark:"check"` | ✅ |

## A · Face caméra verticale (onglet « Face caméra verticale »)
| Code | Look | Recette | Fidélité |
|---|---|---|---|
| A1 | Cartes vertes sur fond menthe | `cards` `layout:"checklist"` / `"nodes"`, thème `white` + `acc` vert ; sans visage : `xlist` `mark:"check"` `light:true` | ✅ |
| A2 | Mot-clé géant sur la personne | `face` (sous-titres karaoké) + `hl` | ✅ |
| A3 | Mot XXL derrière la personne | `face` `style:"editorial"` / `"signature"` (masques `--masks`) ; sur `short` : `ghost` + `masks` | ✅ |
| A4 | Vitrine freelance (petit / grand cadre) | ≈ `ba` avec deux images ; avec deux vidéos : deux rendus côte à côte au montage | ≈ |
| A5 | Présentatrice, mot jaune, flash orange | `short` + `punch` + `"fx":"leak"`, mot en `hl` | ✅ |
| A6 | Icônes et chiffres qui surgissent | `ui` `pill`, `counter`, `avatar` sur `short` | ✅ |
| A7 | Plein écran noir et orange | `kinetic` thème `pub`, `strike:true` sur la ligne barrée | ✅ |
| A8 | Papier blanc, étape en serif + vignette | `pip` (`number`, `big`, `small`) | ✅ |
| A9 | Éditorial en haut, visage en bas | `split` (`small`, `big`, `ghost`) | ✅ |
| A10 | Logiciel en vert | `phoneui` (capture, `tap`) ou démo Stageshow | ≈ |

## B · Motion design éducatif (onglet « Motion design éducatif »)
| Code | Look | Recette | Fidélité |
|---|---|---|---|
| B1 | Téléphone en main + boutique | ≈ `phoneui` avec la capture de la boutique et `tap` ; une vraie main filmée reste plus fidèle | ≈ |
| B2 | Téléphone 3D « disco » | ↪ `pobject` (produit détouré) + `ui` `pill` ; la 3D demande un logiciel 3D ou une IA vidéo | ↪ |
| B3 | Site sur ordinateur + flèche | ≈ `object` (capture détourée) + `cta` | ≈ |
| B4 | Sombre et orange, listes numérotées | `kinetic` thème `tech` ou `pub` | ✅ |
| B5 | Silhouettes de nuit | ↪ `daynight` (ciel qui passe du jour à la nuit, lune, étoiles) + titre | ↪ |
| B6 | Maquettes pédagogiques 3D | ↪ `timeline` ou `stage` `bg:"paper"` avec étapes numérotées | ↪ |
| B7 | Vue éclatée d'un objet | ↪ `annot` (photo + étiquettes reliées par des traits) | ↪ |
| B8 | Mécanique de jouets | ↪ `bento` tuiles `bar` / `stat`, ou `palette` pour une répartition | ↪ |
| B9 | Objet héros publicitaire | ≈ `pobject` (gros plan) puis `photo` avec `big` (slogan) | ≈ |
| B10 | Interface d'appli flottante | ≈ cartes `ui` `app` / `notif` sur `stage` clair, ou démo Stageshow | ≈ |
| B11 | Circuit, ballon, musée | ↪ `timeline` (chronologie) ou `deck` | ↪ |
| B12 | Éditorial violet | `kinetic` thème `poster` + `acc` violet | ✅ |
| B13 | Gris minimal | `kinetic` thème `mono` ; liste : `xlist` `light:true` | ✅ |
| B14 | Bento de widgets | `bento` (`tiles`) | ✅ |
| B15 | Courbe qui se trace | `graph` + `cta`, ou `curve` (montée puis chute en rouge) | ✅ |
| B16 | Crème et orange minimal | `object` thème `cream` / `studio`, ou `pobject` `light:true` | ✅ |
| B17 | Affiche rouge et noir | `kinetic` thème `poster` (`circle`, `img`, `bw`) | ✅ |
| B18 | Appli de paiement verte | `phoneui` ou démo Stageshow `payout-flow` | ≈ |
| B19 | Plage 3D, rangée de téléphones | ↪ `stage` `layout:"row"` avec des captures | ↪ |
| B20 | Désert 3D, maisons sur pilotis | ↪ `photo` (vraie photo de décor, zoom lent) + un mot blanc | ↪ |

## E · Éditorial crème (sans visage, scène `ed`, voir `editorial.md`)
| Code | Look | Recette | Fidélité |
|---|---|---|---|
| E1 | Question du jour sur fond sombre | `ed` `dark:true` + `kicker` + `title` centré | ✅ |
| E2 | Titre serif mot à mot + italique | `title` (`*mot*`, `__souligné__`, `~~barré~~`) | ✅ |
| E3 | Personnage qui présente des cartes | `char` + `cards` | ✅ (personnage fourni) |
| E4 | Compteur + pastille « validé » | `counter` (`pill`) | ✅ |
| E5 | Liste 1-2-3 à pastilles | `numlist` | ✅ |
| E6 | Lignes barrées / cochées | `pills` (`kind:"x"` / `"check"`) | ✅ |
| E7 | Calendrier qui se remplit | `calendar` | ✅ |
| E8 | Groupe / réseau de personnes | `people`, `network` | ✅ |
| E9 | Gros numéro d'étape « 01 » | `bignum` | ✅ |
| E10 | Pistes de montage images + voix | `tracks` | ✅ |
| E11 | Téléphone + bulles | `phone` (`notes`) | ✅ |
| E12 | Anneau de pourcentage | `donut` | ✅ |
| E13 | Pictogrammes (horloge, cadenas, coche, interdits) | `clock`, `lock`, `bigcheck`, `icons` (`no:true`) | ✅ |
| E14 | Volet olive / sable entre chapitres | `"wipe":"olive"` ou `"tan"` sur la scène | ✅ |
| E15 | Logo final + signature | `logo` | ✅ |

## X · Effets derrière toi (face caméra, scène `fx`, voir `effets.md`)
Toujours avec une vidéo de la personne détourée (`prepare.py --masks`). Un effet par vidéo (sauf démo d'effets avec `titre`).
| Code | Look | Recette | Fidélité |
|---|---|---|---|
| X1 | Une enveloppe tombe en tournant derrière la tête, rebondit, le rabat s'ouvre et 5 vidéos sortent en éventail | `fx` `enveloppe` | ✅ |
| X2 | Un dossier apparaît, un curseur clique, le dossier s'écrase, 7 vidéos jaillissent et se posent autour de la personne | `fx` `dossier` | ✅ |
| X3 | Un appareil instantané flashe, imprime deux photos qui partent sur les côtés et se développent en vignettes | `fx` `polaroid` | ✅ |
| X4 | Un tapis roulant passe derrière la personne ; les vidéos défilent et reçoivent une coche au milieu | `fx` `tapis` | ✅ |
| X5 | Une fenêtre « Mes vidéos » pleine de `final_FINAL.mp4` ; le curseur clique et chaque fichier se joue dans un aperçu | `fx` `fichiers` | ✅ |
| X6 | Un anneau fin se dessine, puis de grandes vignettes tournent autour de la tête, derrière puis devant | `fx` `orbite` | ✅ |
| X7 | Un mur de vignettes avec leur titre en serif italique | `fx` `mur` | ✅ |
| X8 | Fond lilas, la personne dans un cadre photo, sa tête en sort | `fx` `cadre` | ✅ |
| X9 | La vidéo devient un Reel dans un téléphone sur fond pastel | `fx` `telephone` | ✅ |
| X10 | Mur de unes : des feuilles de papier avec de gros titres et des étiquettes colorées | `fx` `titres` | ✅ |
| X11 | La caméra plonge dans le visage puis coupe net | `fx` `traversant` | ✅ |
| X12 | La caméra recule : la personne est dans une fenêtre d'immeuble la nuit | `fx` `immeuble` | ✅ |
| X13 | Fond vert remplacé : ciel de coucher de soleil, soleil derrière la tête, montagnes, pastille « CHROMA KEY ON » | `fx` `decor` | ✅ |
| X14 | Un couloir de cadres file vers l'arrière derrière la personne | `fx` `vertigo` | ✅ |
| X15 | Texte chromé en relief : 1re ligne derrière, 2e devant | `fx` `verre` | ✅ |
| X16 | Un anneau doré lumineux derrière la tête | `fx` `halo` | ✅ |
| X17 | UI World : des panneaux d'interface (calques, réglages, compteur, aperçu, timeline) flottent autour, le curseur clique « Appliquer » | `fx` `ui` | ✅ |
| X18 | Viseur de caméra : REC, timecode, mise au point sur le visage, zoom 2.0x | `fx` `zoomcam` | ✅ |
| X19 | Une carte blanche dont les cases se cochent et se barrent, compteur 03/17 | `fx` `checklist` | ✅ |
| X20 | Fond bleu nuit, des barres et une courbe grimpent derrière la personne | `fx` `courbe2` | ✅ |
| X21 | Des bandes de papier déchiré traversent l'écran, avec un titre | `fx` `papier` | ✅ |
| X22 | Gribouillis vivants : halo, flèches, étoiles et bulle dessinés à la main qui tremblent | `fx` `doodle` | ✅ |
| X23 | La personne fait la une d'un magazine (titre, badge rond, code-barres) | `fx` `magazine` | ✅ |
| X24 | Carte de fin en verre « COMMENTE [MOT] » sur rayons lumineux, grand mot final | `fx` `fin` | ✅ |
| X25 | Des points d'interrogation flottent autour de la tête | `fx` `questions` | ✅ |
| X26 | Un arc de drapeaux (ou d'icônes colorées) se déploie autour de la tête | `fx` `arc` | ✅ |
| X27 | De grandes photos surgissent au-dessus de la tête puis s'ouvrent en éventail | `fx` `photos` | ✅ |
| X28 | Un mot géant lumineux derrière la personne, avec un halo coloré | `fx` `motgeant` | ✅ |
| X29 | Des chiffres flottent autour de la personne | `fx` `chiffres` | ✅ |
| X30 | Une icône néon qui s'allume en clignotant derrière la personne | `fx` `neon` | ✅ |
| X31 | Une grande forme colorée ondule derrière la personne | `fx` `forme` | ✅ |

## O · Objets illustrés (face caméra sur fond crème, cabine ou nuit, scène `fx`)
La personne détourée en bas (`"bg":"creme","zoomP":0.85`), un objet au-dessus de sa tête, la phrase en haut à gauche avec un mot en serif italique. Fonds : `creme`, `cabine` (pastel perforé), `nuit2`. Options : `reperes`, `annot`, `trame`, `cap:"tuiles"` (voir `effets.md`).
| Code | Look | Recette | Fidélité |
|---|---|---|---|
| O1 | Un compteur qui défile dans une carte (abonnés, vues…) | `fx` `compteur` | ✅ |
| O2 | Un coffre-fort qui s'ouvre sur un mot | `fx` `coffre` | ✅ |
| O3 | Un tampon qui s'écrase (VALIDÉ, FAUX…) | `fx` `tampon` | ✅ |
| O4 | Des barres qui montent, la dernière en couleur | `fx` `barres` | ✅ |
| O5 | Des marches numérotées 1 à 5 | `fx` `marches` | ✅ |
| O6 | Une bulle de question qui s'écrit | `fx` `bulle` | ✅ |
| O7 | Gros titre rouge condensé qui claque (deux lignes : sépare-les par une barre verticale) | `fx` `grostitre` | ✅ |
| O8 | Trois autocollants épinglés avec icône et mot | `fx` `stickers` | ✅ |
| O9 | Une courbe pointillée monte dans une carte, un point rouge la parcourt | `fx` `courbe` | ✅ |
| O10 | Carte sombre de statistiques (vues sur 30 jours) qui défile | `fx` `stats` | ✅ |
| O11 | Carte de profil : photo, nom, 3 chiffres, compteur rouge | `fx` `profil` | ✅ |
| O12 | Fenêtre de chat « Que veux-tu créer ? », une ligne s'écrit, étiquette rouge | `fx` `chat` | ✅ |
| O13 | Un téléphone + un panneau « Claude construit ta vidéo » dont les étapes se cochent | `fx` `construit` | ✅ |
| O14 | Les commentaires + des lettres-tuiles qui forment le mot-clé | `fx` `motcle` | ✅ |
| O15 | Des options en pastilles, le curseur clique la bonne | `fx` `choix` | ✅ |
| O16 | Bulle numérotée « 1 D'ABORD » avec l'objection qui s'écrit et un grand « ? » | `fx` `objection` | ✅ |
| O17 | Des câbles numérotés descendent et se branchent dans une multiprise | `fx` `multiprise` | ✅ |
| O18 | Un terminal : des commandes s'écrivent, coches vertes | `fx` `terminal` | ✅ |
| O19 | Compteur mécanique à chiffres | `fx` `compteurmeca` | ✅ |
| O20 | Liste de tâches qui se cochent + horloge | `fx` `taches` | ✅ |
| O21 | Tableau de bord bleu nuit en verre lumineux | `fx` `tableau` | ✅ |

## SS · Interfaces Stageshow
Codes : `SS · <exemple>`, par exemple `SS · ai-chat`. Stageshow (MIT) est un projet séparé : copie l'exemple, traduis les textes, filme-le (capture CDP image par image) et place la vidéo dans une scène `clip` (`dir`, `count`, `fps`, `title`), `pside` ou `cutaway`. Sans Stageshow installé, prends l'équivalent du moteur.

| Code | Ce qu'il montre | Équivalent du moteur |
|---|---|---|
| SS · ai-chat, ai-cards | Une demande à une IA et sa réponse | `window` (P6) ou `ui` `prompt` |
| SS · chart-scrub, dark-hero | Une courbe de résultats | `graph`, `curve` |
| SS · payout-flow, subscriptions | Un paiement reçu, un retrait | `ui` `notif` (montants fournis par le client) |
| SS · table-edit, story | Une facture, un tableau modifié | `week`, `cards` |
| SS · form-error, upload, share | Une inscription, un envoi de fichier | `ui` `prompt` |
| SS · messages, imessage, telegram | Une conversation client | `cards` `layout:"chat"` |
| SS · phone-touch, dynamic-island, swipe | Une appli de téléphone | `phoneui` (`tap`) |
| SS · bento, staggered-bento, hero-grid | Une grille de fonctions | `bento` |

Les fausses interfaces servent à expliquer, jamais à tromper : pas de faux paiements, avis ou soldes présentés comme réels.

## N · La liste animée sans visage (nouvelle famille, rendu à venir)

Fond noir avec sol quadrillé, barre de progression segmentée en couleurs (un segment par point), pastille numérotée, sur-titre en petites capitales, titre avec mot-clé dans une étiquette blanche, carte sombre centrale où un schéma se construit sur la voix, grand numéro pâle dans le coin de la carte, sous-titres mot par mot surlignés, mascotte Capi en bas. Un point toutes les 8 à 10 s.

| Code | Look | Quand l'utiliser |
|---|---|---|
| N1 | Intro : titre + roue de pastilles numérotées autour de Capi | Annoncer « les 7 types de… » |
| N2 | Point numéroté + barre de progression | Chaque point d'une liste |
| N3 | Nœuds reliés (action → outil → services) | Montrer comment un outil se connecte |
| N4 | Chaîne de relais A → B → C | Étapes qui se passent le relais |
| N5 | Barres en parallèle | Plusieurs choses en même temps |
| N6 | Aiguillage : une route qui se sépare | Trier, orienter selon le cas |
| N7 | Brouillon + feu rouge / vert | Validation avant envoi |
| N8 | Chef + sous-tâches | Hiérarchie, délégation |
| N9 | Couverture du guide + téléphone avec mot-clé | Fin qui collecte des contacts |

## M · Motion explicatif « dossier sombre » et « toile blanche » (scène `motion`)

Tiré de l'analyse image par image d'un style de Reels éducatifs très regardé (`lecons-motion.md`). Cadre : titre cinématique en haut, animation au centre, personne en bas (`aroll:"bottom"`), un seul accent rouge. Marche en 9:16 et en 16:9. Réglages : `motion.md`. Exemples : `exemple-motion-9x16.json`, `exemple-motion-16x9.json`.

| Code | Look | Recette | Fidélité |
|---|---|---|---|
| M1 | Titre cinématique souligné rouge, un mot en italique | `title` (`top`, `main` avec `*mot*`) | ✅ |
| M2 | Entonnoir de disques rouges 3D (chapitres) | `funnel` (`items`) | ✅ |
| M3 | Foule en anneaux + icône centrale + pilule | `crowd` `mode:"ring"`, `center`, `label`, `red` | ✅ |
| M4 | Grille d'audience + point d'interrogation | `crowd` `mode:"grid"`, `q` | ✅ |
| M5 | Pipeline de nœuds reliés (système, parcours) | `flow` (`nodes`, `links`) | ✅ |
| M6 | Échange entre deux personnes (thème clair) | `bg:"light"` + `flow` en ronds + `icon` money | ✅ |
| M7 | Document ou objet réel aux coins arrondis | `card` (`src`) ou `card` + `script` | ✅ |
| M8 | Téléphone / vidéo arrondie | `card` `phone:true` (`src` ou `aroll:true`) | ✅ |
| M9 | Avatars en orbite autour d'un objet | `orbit` (`imgs`, `center`) | ✅ |
| M10 | Boîte de script, mots forts en couleur | `script` (`lines` avec `*mot*`) | ✅ |
| M11 | Courbe de croissance lumineuse | `chart` (`points`, `value`) | ✅ |
| M12 | Compteur / profil qui grimpe | `counter` (+ `icon` user ou `card` profil) | ✅ |
| M13 | Prompt d'IA qui s'écrit | `prompt` (`text`) | ✅ |
| M14 | Options en tuiles, la bonne en rouge | `icon` × 3, `accent:true` sur le choix | ✅ |
| M15 | Objet focal lumineux (cerveau, idée) | `image` (PNG fourni) ou `icon` `tile:"glow"` | ≈ (pas de 3D) |
| M16 | Chronomètre | `clock` (`label`) | ✅ |
| M17 | Pilule d'emphase | `pill` | ✅ |
| M18 | Grand mot en capitales sur la personne | `aroll:"full"` + `word` (`text`, `small`) | ✅ |
| M19 | Toile blanche, phrase qui s'écrit, mot clé en boîte bleue (16:9) | `bg:"canvas"` + `typeline` (`[mot]`) | ✅ |
| M20 | Pastilles numérotées au bout de fils (chapitres) | `badges` `lines:true` | ✅ |
| M21 | Anneau de pourcentage, personne décalée à droite | `aroll:"right"` + `donut` | ✅ |
| M22 | Mur de références + balayage bleu | `grid` (`imgs`, `sweep`) + `cam` | ✅ |
| M23 | Annotations à trait courbe autour d'un exemple | `card` + `callout` × 3 | ✅ |
| M24 | Fin « commente le mot » + visuel du cadeau | `title` + `card`/`script` + `pill` | ✅ |

Transitions de la famille : `tin` = `zoomblur` (le plus fréquent), `wipeup` (feuille blanche qui monte), `slideup`, `whip`, `pop`, `dip` (retour à la personne).

## C · Cinéma : pubs et lancements d'application (moteur `cine.html`)

Du relief, une scène par phrase, le mot-clé en très grand. Se monte avec `cine_lib.py` : réglages et méthode dans `cinema.md`, exemples `exemple-cinema-voix.py`, `exemple-cinema-appli.py` et `exemple-cinema-silence.py`. Format 9:16, sans visage. C1 à C24 : pub racontée par une voix. C25 à C31 : lancement ou démo d'application, bruitages seulement. C32 à C45 : effets forts et passages d'une scène à l'autre.

| Code | Look | Recette | Fidélité |
|---|---|---|---|
| C1 | Code qui se tape au rythme de la voix, vu de biais | `code` (`lignes`) | ✅ |
| C2 | Mots suspendus que la caméra traverse | `espace` (`mots`) | ✅ |
| C3 | Nombre ou mot géant formé de photos | `mosaique` (`texte`, `imgs`) | ✅ |
| C4 | Panneau de terminal qui monte avec le résultat | `code` + `terminal` | ✅ |
| C5 | Demande écrite à une IA, clic, le résultat se dresse en 3D | `demande` (`texte`, `site`) | ✅ |
| C6 | Armée de téléphones qui se retournent en vague | `armee` (`a`, `b`, `flip`) | ✅ |
| C7 | Viseur d'appareil photo, puis mur de téléphones | `viseur` (`img`, `mur`) | ✅ |
| C8 | Photo ou vidéo plein écran, flash, photo tirée | `photo` (`img`, `film`, `flash`, `tirage`) | ✅ |
| C9 | La lumière s'allume | `lampe` (`img`, `allume`) | ✅ |
| C10 | Le cadre se resserre sur le sujet | `cadre` (`img`, `boite`) | ✅ |
| C11 | Le mot sort de la ligne | `ligne` (`mots`) | ✅ |
| C12 | Tuiles alignées : A + B = C | `egal` (`items`) | ✅ |
| C13 | Ordinateur dans le noir, les écrans défilent | `ordi` (`ecrans`) | ✅ |
| C14 | La phrase s'écroule lettre par lettre | `chute` (`texte`, `tombe`) | ✅ |
| C15 | La carte se retourne : son plan est derrière | `retourne` (`site`, `code`) | ✅ |
| C16 | Faute soulignée, puis corrigée par un curseur | `code` + `faute` | ✅ |
| C17 | Le plan se dessine, des curseurs posent les blocs | `plan` (`site`, `aides`) | ✅ |
| C18 | L'application se remplit de données | `appli` (`titre`, `valeur`, `lignes`) | ✅ |
| C19 | La ligne s'ouvre et découvre une image | `ligne` + `ouvre` | ✅ |
| C20 | Badge qui se balance au bout du cordon | `badge` (`nom`, `sous`, `g`) | ✅ |
| C21 | Commentaire épinglé qu'on touche | `epingle` (`texte`, `lien`) | ✅ |
| C22 | Un seul reste en couleur dans la foule | `seul` (`img`, `masque`) | ✅ |
| C23 | Cases des jours qui se remplissent | `code` + `cases` | ✅ |
| C24 | Fiche finale sobre | `fiche` (`g`, `lignes`) | ✅ |
| C25 | Une notification sort de l'écran et flotte | `sort` (`ecran`, `bloc`) | ✅ |
| C26 | Titre géant, le fond change de couleur à chaque temps | `pop` (`lignes`, `ecrans`) | ✅ |
| C27 | Pastilles qui tombent et s'empilent dans le téléphone | `pastilles` (`items`) | ✅ |
| C28 | Nom en arc, l'emblème saute dedans | `logo` (`nom`, `g`) | ✅ |
| C29 | Cartes de couleur empilées en 3D | `pile` (`items`, `choisi`) | ✅ |
| C30 | Démo d'application : gestes, zooms, bouton qui charge | `demoapp` (`ecrans`, `gestes`, `zooms`) | ✅ |
| C31 | Deux téléphones géants en biais | `duo` (`ecrans`) | ✅ |
| C32 | Un mot seul : la couleur le balaie, ou on traverse une lettre | `mot` | ✅ |
| C33 | Les jours ou les années défilent, le dernier arrive en géant | `annees` | ✅ |
| C34 | La notification sort, le décor change autour d’elle, elle devient la carte de l’écran suivant | `passe` | ✅ |
| C35 | L’illustration est seule, on recule : elle était dans le téléphone | `rentre` | ✅ |
| C36 | La discussion : question, réflexion, réponse avec image | `discute` | ✅ |
| C37 | Un vrai site en plein écran, puis la page défile | `page` | ✅ |
| C38 | La carte en relief : la signature se trace, puis la coche | `signe` | ✅ |
| C39 | Le nom sort de derrière l’emblème | `logo` + `cache=1` | ✅ |
| C40 | La couleur part du bouton et remplit l’écran | `demoapp` + `effet` | ✅ |
| C41 | On plonge dans une case de couleur du mur de photos | `mosaique` + `plonge` | ✅ |
| C42 | Le code en brouillon prend ses couleurs, puis on recule sur tout le fichier | `code` + `recul` | ✅ |
| C43 | Les téléphones mélangés, on avance, les lumières sautent | `armee` + `eteint` | ✅ |
| C44 | Cinq façons de faire arriver le mot-clé | `entree=` (toute scène avec un mot-clé) | ✅ |
| C45 | Les pastilles flottent en grand, puis tombent dans le téléphone | `pastilles` + `flotte=1` | ✅ |

## D · Affiche vivante : objets détourés et grands titres (moteur `affiche.html`)

Une feuille de papier (ou un fond nuit, ou une couleur pleine), un objet en photo avec son ombre, un titre en escalier. Se monte avec `affiche_lib.py` : réglages dans `affiche.md`, exemples `exemple-affiche.py` et `exemple-affiche-nuit.py`. Format 9:16, sans visage, avec ou sans voix. D1 à D35 : scènes et effets. D36 à D44 : passages. D45 à D73 : décors, écriture magazine, croquis, bonhomme, tableaux (exemples `exemple-affiche-magazine.py` et `exemple-affiche-bonhomme.py`).

| Code | Look | Recette | Fidélité |
|---|---|---|---|
| D1 | Titre en escalier (petit, géant, noir) et objet détouré qui entre avec son ombre | `affiche` | ✅ |
| D2 | Le mot s’écrit dans un cadre de sélection tiré par le curseur | `[mot]` dans la phrase | ✅ |
| D3 | Le mot est barré d’un trait | `~mot~` | ✅ |
| D4 | Vieilles télés empilées qui s’allument, un mot par écran | `teles` | ✅ |
| D5 | La loupe projette un faisceau où le texte s’écrit | `faisceau` | ✅ |
| D6 | Les marches montent, une étape à chaque fois | `marches` | ✅ |
| D7 | Les questions apparaissent autour de l’objet | `autour` | ✅ |
| D8 | La loupe passe et grossit vraiment le texte | `loupe` | ✅ |
| D9 | Un cercle se trace, les mots se posent dessus | `autour` + `cercle=1` | ✅ |
| D10 | Des cases en pointillés se rejoignent en un seul mot | `accolade` | ✅ |
| D11 | Le grand voyage : la caméra suit les pointillés d’une étape à l’autre | `voyage` | ✅ |
| D12 | Les questions se déplient en bandes | `bandes` | ✅ |
| D13 | La bascule : l’idée pèse plus lourd | `bascule` | ✅ |
| D14 | Le ruban file derrière l’objet | `ruban` | ✅ |
| D15 | Pastille de couleur et cercle de tirets qui tourne | `pastille` | ✅ |
| D16 | Carte de verre, le curseur pose les boutons | `verre` | ✅ |
| D17 | Les lettres tombent en vague | `entree='vague'` | ✅ |
| D18 | Tes photos tournent autour de l’objet | `manege` | ✅ |
| D19 | Le classeur : les fiches se rabattent une à une | `classeur` | ✅ |
| D20 | Les cercles se croisent, le centre s’allume | `cercles` | ✅ |
| D21 | Les ciseaux coupent ce qui est en trop | `ciseaux` | ✅ |
| D22 | Le podium monte, la coupe tombe dessus | `podium` | ✅ |
| D23 | La feuille pliée s’ouvre sur ton plan | `deplie` | ✅ |
| D24 | Le mot dans le grand zéro, puis la caméra passe au travers | `zero` + `plonge` | ✅ |
| D25 | Un seul objet en couleur sort du lot | `lot` | ✅ |
| D26 | Le tampon s’écrase sur la photo | `tampon` | ✅ |
| D27 | La flèche à boucle mène au mot | `fleche` | ✅ |
| D28 | Le sol quadrillé en perspective, l’objet posé dessus | `sol` | ✅ |
| D29 | La grosse touche qu’on enfonce | `bouton` | ✅ |
| D30 | La carte de fin s’ouvre par blocs | `contact` | ✅ |
| D31 | Le budget s’envole avec des ailes | `ailes` | ✅ |
| D32 | La foule de dos regarde l’objet | `foule` | ✅ |
| D33 | Le calendrier s’effeuille jusqu’au bon jour | `calendrier` | ✅ |
| D34 | La liste s’écrit sur l’ardoise ou le bloc | `ardoise` | ✅ |
| D35 | L’objet fait un tour complet en 3D | `O(…, tour=1)` | ✅ |
| D36 | Passage : le fouet, l’image part vers le haut avec du flou | `tr='fouet'` | ✅ |
| D37 | Passage : le grand chevron de couleur | `tr='chevron'` | ✅ |
| D38 | Passage : les blocs de couleur | `tr='blocs'` | ✅ |
| D39 | Passage : les anneaux s’ouvrent | `tr='anneaux'` | ✅ |
| D40 | Passage : une bande s’élargit et devient la scène suivante | `tr='bande'` | ✅ |
| D41 | Passage : le rond flou s’ouvre | `tr='iris'` | ✅ |
| D42 | Passage : la pellicule brûle | `tr='pellicule'` | ✅ |
| D43 | Passage : l’image tourne et plonge | `tr='vrille'` | ✅ |
| D44 | Passage : la page pousse l’autre | `tr='pousse'` ou `tr='monte'` | ✅ |
| D45 | L’ombre d’une fenêtre (ou de feuilles) glisse sur le mur | `ombre='fenetre'` ou `'feuilles'` | ✅ |
| D46 | La soie noire, lumière qui ondule | `th='nuit'` + `ombre='soie'` | ✅ |
| D47 | Astérisques noirs découpés, ils tournent dans les coins | `coin='asterisque'` | ✅ |
| D48 | Étoiles en papier plié | `coin='origami'` | ✅ |
| D49 | De gros traits flous se tracent en haut et en bas | `coin='courbes'` | ✅ |
| D50 | Fleurs floues ou soleils à pointes, couleur de la marque | `coin='fleur'` ou `'soleil'` | ✅ |
| D51 | Écriture de magazine : italique élégant, mots à la main, étiquette noire, lettres qui s’effacent | `police='magazine'`, `&à la main&`, `{étiquette}` | ✅ |
| D52 | Le mot se répète et s’efface vers le bas | `echo` | ✅ |
| D53 | Un trait passe derrière l’objet : pinceau, ruban fin, cercle de tirets, lignes croisées | `affiche` + `trait=` | ✅ |
| D54 | Photo en carte arrondie, un objet déborde devant | `photo` | ✅ |
| D55 | Photos en bandeaux arrondis, l’une après l’autre | `bandeaux` | ✅ |
| D56 | Photo plein écran sous un voile, le texte respire | `voile` | ✅ |
| D57 | Le viseur : quatre coins, le produit change à chaque mot | `viseur` | ✅ |
| D58 | Un seul mot à la fois, le dernier surligné | `mots` | ✅ |
| D59 | Le croquis se dessine tout seul | `croquis` | ✅ |
| D60 | Les personnages à la tête en bloc jouent la phrase (41 poses d’homme, 22 de femme) | `bonhomme` | ✅ |
| D61 | La barre de recherche reliée à tes cartes par des fils | `relie` | ✅ |
| D62 | La boucle d’objets et ses flèches | `boucle` | ✅ |
| D63 | La chaîne d’étapes, la lumière passe de l’une à l’autre | `chaine` | ✅ |
| D64 | Les cases du plan se remplissent de haut en bas | `cases` | ✅ |
| D65 | Avant / après avec un volet qui glisse | `volet` | ✅ |
| D66 | Un objet, un fil en pointillés, les résultats en liste | `releve` | ✅ |
| D67 | On tape une recherche sur le téléphone, les propositions tombent | `recherche` | ✅ |
| D68 | Le tableau de bord penché, chiffres et barres montent | `tableau` | ✅ |
| D69 | Le chiffre géant et ses deux mots | `chiffre` | ✅ |
| D70 | La coche se pose, des ronds s’ouvrent | `valide` | ✅ |
| D71 | Le profil se construit : compteurs et publications | `profil` | ✅ |
| D72 | Passage ou ouverture : la caméra part de tout près et recule | `tr='recul'` (très bon en première scène) | ✅ |
| D73 | Passage : la scène file en diagonale | `tr='diagonale'` | ✅ |

## K · Studio premium : longues 16:9 et courtes 9:16 (moteur `studio.html`)

Fond calme, une seule couleur déclinée, textes fins avec un mot fort. Se monte avec `studio_lib.py` : réglages dans `studio.md`, règles dans `conseils-premium.md`, exemples `exemple-studio-long.py` et `exemple-studio-court.py`. Vignettes `K1.jpg` (9:16) et `K1-long.jpg` (16:9).

| Code | Look | Recette | Fidélité |
|---|---|---|---|
| K1 | La phrase sort du flou, un trait fin se tire dessous | `titre` | ✅ |
| K2 | Un numéro géant qui s'efface, le titre, des photos floues aux coins | `chapitre` | ✅ |
| K3 | Des volets s'allument un par un | `parcours` | ✅ |
| K4 | Les cartes des parties défilent | `carrousel` | ✅ |
| K5 | Une photo annotée à la main, flèches fines | `schema` | ✅ |
| K6 | Des cubes de verre lumineux | `cles` | ✅ |
| K7 | Des images rondes tournent autour d'un objet ou d'un mot | `anneau` | ✅ |
| K8 | Des colonnes de verre montent, la valeur compte | `colonnes` | ✅ |
| K9 | Des jetons montent et passent la ligne | `seuil` | ✅ |
| K10 | Des disques posés, longue ombre en diagonale | `jetons` | ✅ |
| K11 | Ce qui entre, le cœur, ce qui sort, des points voyagent | `reseau` | ✅ |
| K12 | Une fenêtre, ses dossiers, le curseur clique | `fenetre` | ✅ |
| K13 | Les lignes s'écrivent, le total tombe | `recu` | ✅ |
| K14 | L'ancien prix est barré, le vrai arrive | `prix` | ✅ |
| K15 | La barre avance, chaque phase reçoit sa coche | `phases` | ✅ |
| K16 | La courbe avance, la phrase en cours s'éclaire | `courbe` | ✅ |
| K17 | Une répartition en blocs | `parts` | ✅ |
| K18 | Un cadre trouve le sujet dans la photo, une flèche le nomme | `cible` | ✅ |
| K19 | Photo plein écran assombrie, phrase en escalier, arc fin, nom | `cinema` | ✅ |
| K20 | Les mots d'un côté, la personne de l'autre | `citation` | ✅ |
| K21 | La personne filmée ; une moitié s'assombrit pour le texte | `visage` | ✅ |
| K22 | Un mur d'images défile derrière la phrase | `mur` | ✅ |
| K23 | Noir et blanc découpé, contour de couleur, mot géant derrière | `collage` | ✅ |
| K24 | Un mot seul, l'un remplace l'autre | `eclats` | ✅ |
| K25 | Le chiffre et ses petits carrés | `compte` | ✅ |
| K26 | Fond : barres de lumière verticales | `fond=` ou `th=` `rideau` | ✅ |
| K27 | Fond : nuit et lueurs douces | `fond=` ou `th=` `nuages` | ✅ |
| K28 | Fond : gris foncé, grille à peine visible | `fond=` ou `th=` `charbon` | ✅ |
| K29 | Fond : blanc chaud, formes floues dans deux coins | `fond=` ou `th=` `creme` | ✅ |
| K30 | Fond : blanc et grille fine | `fond=` ou `th=` `blanc` | ✅ |
| K31 | Fond : la couleur de la marque, rayons doux | `fond=` ou `th=` `plein` | ✅ |
| K32 | Passage : on avance dans l'image, elle se floute, la suivante arrive nette | `tr=` `zoom` | ✅ |
| K33 | Passage : la scène se ramasse en un point de lumière, puis un éclair doux : pour un chapitre ou un prix | `tr=` `lumiere` | ✅ |
| K34 | Passage : la suivante pousse par la droite | `tr=` `glisse` | ✅ |
| K35 | Passage : la caméra plonge vers la suivante | `tr=` `plonge` | ✅ |
| K36 | Chapitre : deux grands arcs de couleur entrent en haut et en bas | `arcs` | ✅ |
| K37 | Une vignette sort de la grille, le reste se floute | `isole` | ✅ |
| K38 | La pile se distribue dans des colonnes | `tableau` | ✅ |
| K39 | Un mur d’images aspiré dans un dossier qui compte | `aspire` | ✅ |
| K40 | Des images flottent autour de la phrase, nettes devant, floues derrière | `flotte` | ✅ |
| K41 | Les plans se posent un par un sur une ligne, puis on recule pour tout voir | `frise` | ✅ |
| K42 | La demande s’écrit dans une fenêtre, le curseur l’envoie | `demande` | ✅ |
| K43 | La loupe prend les vraies couleurs dans la photo | `palette` | ✅ |
| K44 | Le trait passe de l’avant à l’après | `avantapres` | ✅ |
| K45 | Des messages montent, le centre s’assombrit pour la phrase | `messages` | ✅ |
| K46 | Une fenêtre en perspective, bord lumineux, la page défile | `ecran` | ✅ |
| K47 | Le mois, les jours cochés un par un | `calendrier` | ✅ |
| K48 | Un texte : les mots en trop barrés, les bons surlignés | `corrige` | ✅ |
| K49 | Deux cartes, l’une s’éteint, l’autre gagne | `compare` | ✅ |
| K50 | Le banc de montage, les pistes se remplissent | `pistes` | ✅ |
| K51 | Trois marches de verre, la première s’allume en dernier | `podium` | ✅ |
| K52 | La caméra va d’une zone à l’autre d’un grand tableau, puis recule | `plan` | ✅ |
| K53 | Des cercles partent du centre, les mots se posent autour | `ondes` | ✅ |
| K54 | Une chose + une autre = le résultat | `equation` | ✅ |
| K55 | Un téléphone, le fil défile et s’arrête | `telephone` | ✅ |
| K56 | Un compte à rebours lumineux | `decompte` | ✅ |
| K57 | Des outils sur un rail de lumière, allumés un par un | `rampe` | ✅ |
| K58 | Une silhouette de lumière devient la personne, le cadre se trace | `decoupe` | ✅ |
| K59 | Le programme : ce qui est fait se coche, la ligne en cours s’éclaire | `liste` | ✅ |
| K60 | Le dossier s’ouvre, les fichiers en sortent | `dossier` | ✅ |
| K61 | On lit la page : la ligne en cours est nette, les autres s’effacent | `document` | ✅ |
| K62 | Le début de la phrase reste, le dernier mot tourne | `roue` | ✅ |
| K63 | Des rangées, chaque image vole vers la sienne | `classement` | ✅ |
| K64 | Fond : noir doux, grille de points qui avance lentement | `fond=` ou `th=` `nuit` | ✅ |
| K65 | Fond : brume de la couleur en haut, blanc en bas | `fond=` ou `th=` `brume` | ✅ |
| K66 | Passage : la scène se ramasse, des rayons fins, l’écran devient blanc, la suivante sort de la lumière | `tr=` `rayons` | ✅ |
| K67 | Passage : un disque blanc part d’un point et remplit l’écran | `tr=` `cercle` | ✅ |
| K68 | Passage : une brume claire recouvre tout, puis se lève | `tr=` `voile` | ✅ |
| K69 | Passage : deux arcs de la couleur se ferment puis s’ouvrent | `tr=` `paupiere` | ✅ |
| K70 | Passage : la suivante recouvre par le bas, l’ancienne ne bouge pas | `tr=` `store` | ✅ |
| K71 | Passage : pareil, par la droite | `tr=` `cote` | ✅ |
| K72 | Passage : tout monte, une bande de couleur passe entre les deux | `tr=` `degrade` | ✅ |
| K73 | Passage : le contenu file à gauche, le fond reste | `tr=` `pousse` | ✅ |
| K74 | Passage : le contenu file vers le haut, le fond reste | `tr=` `monte` | ✅ |
| K75 | Passage : la suivante est une petite carte qui grandit jusqu’au bord | `tr=` `ouvre` | ✅ |
| K76 | Passage : l’écran devient une carte qui rapetisse et disparaît dans un point | `tr=` `reduit` | ✅ |
| K77 | Effet : Une lumière douce traverse la scène | `fuite=1` | ✅ |
| K78 | Effet : Des poussières de lumière montent | `poussiere=1` | ✅ |
| K79 | Effet : Un éclair doux au moment d’un mot | `eclat='@mot'` | ✅ |
| K80 | Effet : L’image tremble 0,4 s, pour un mot fort | `choc='@mot'` | ✅ |
| K81 | Effet : Tout passe en noir et blanc : phrase négative | `gris='@mot'` | ✅ |
| K82 | Effet : La caméra zoome sur un point de la scène | `loupe=[x, y, 1.8, '@mot']` | ✅ |
| K83 | Effet : La caméra : `avance` (par défaut), `recule`, `gauche`, `droite`, `monte`, `descend`, `fixe` | `cam='recule'` | ✅ |
| K84 | Effet : Le texte arrive en couleur vive, puis prend sa couleur | `entree='lumiere'` | ✅ |
| K85 | Effet : Les lettres se posent en dansant | `entree='danse'` | ✅ |
| K86 | Effet : Le texte s’écrit à la machine | `entree='machine'` | ✅ |
| K87 | Effet : Le texte monte de derrière une ligne | `entree='monte'` | ✅ |
| K88 | Effet : Scène `visage` : des photos flottent autour de la personne | `autour=[images]` | ✅ |
| K89 | Fin de pub : produit, prix barré, vrai prix, garantie, bouton et flèche | `offre` | ✅ |
| K90 | Un chiffre géant plein écran | `numero` | ✅ |
| K91 | Le produit tourne sous un projecteur | `tourne` | ✅ |
