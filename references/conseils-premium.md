# Règles de montage « premium » : vidéos longues et courtes

Des règles de professionnels, réécrites avec nos mots. À appliquer à **toutes** les familles du look book, et surtout à la famille K (`studio.md`).
Lis ce fichier avant d'écrire un montage. Le but : simple, classe, une idée à la fois.

## 1. Préparer avant de monter
1. **Une ligne du script = une décision.** Pour chaque phrase : « est-ce qu'il faut la montrer pour la comprendre ? »
   - Oui : une animation qui l'explique.
   - Non (transition, respiration) : le visage et une phrase à l'écran, ou un simple titre. Le spectateur se repose.
2. **Fais le plan en deux colonnes** : à gauche la phrase, à droite ce qu'on voit. Montre-le à la personne avant de fabriquer.
3. **Des images fixes d'abord** : `--stills` pour chaque scène, on corrige, et seulement après on lance le rendu.
4. **Vidéo longue : par morceaux.** L'introduction d'abord, terminée et validée ; puis le corps, partie par partie. Les bruitages viennent en dernier.
5. **Corrections précises** : le moment, ce qui gêne, ce qu'on veut à la place. Une seule liste, pas dix allers-retours.

## 2. Que montrer ? La phrase choisit la scène
| La phrase dit… | On montre | Famille K |
|---|---|---|
| un nombre, une comparaison | des colonnes, un compteur | `colonnes`, `compte` |
| un prix, un coût | un reçu, une carte prix | `recu`, `prix` |
| un trajet, des étapes | des volets, des phases avec coches | `parcours`, `phases` |
| une progression dans le temps | une courbe liée au texte | `courbe` |
| une répartition | des blocs proportionnels | `parts` |
| un outil, un rangement | sa fenêtre, le curseur qui clique | `fenetre` |
| « tout passe par… », « ça relie… » | un cœur et des fils | `reseau` |
| « il faut dépasser… », un niveau | une ligne à franchir | `seuil` |
| un objet précis, un détail | la photo et des flèches fines | `schema`, `cible` |
| une émotion, une ambiance | la photo plein écran, assombrie | `cinema` |
| une phrase d'une autre personne | ses mots, et elle à côté | `citation` |
| un mot à retenir | un mot seul, ou un titre | `eclats`, `titre` |
| « choisis », « garde la meilleure » | une image sort du lot, deux versions face à face | `isole`, `compare`, `classement` |
| « range », « organise », « tout est là » | des colonnes, un dossier | `tableau`, `aspire`, `dossier` |
| « demande », « écris » | la fenêtre où le texte s'écrit | `demande`, `corrige`, `document` |
| ce que disent les clients | leurs messages qui montent | `messages`, `telephone` |
| « ceci plus cela » | une addition | `equation` |
| « d'abord, ensuite, enfin » (avec des images) | une frise, un grand plan de travail | `frise`, `plan`, `liste` |
| « avant, après » | le trait qui passe sur la photo | `avantapres` |
| une date, une régularité, une fin d'offre | un calendrier, un compte à rebours | `calendrier`, `decompte` |
Une image doit **soutenir la phrase**. Si elle ne l'explique pas et ne la prouve pas, enlève-la.

## 3. Couleurs : une seule, bien déclinée
- **Prends-la dans l'image** : le vêtement, une lampe, le mur, le produit. `accent('photo.jpg')` la trouve.
- **Une couleur, quatre versions** : vive (mots forts), sombre et riche (fonds, cadres), blanc teinté, noir teinté. Le moteur K les calcule.
- **60 / 30 / 10** : 60 % de calme (fond), 30 % de la marque, 10 % d'accent. L'accent va seulement sur ce qu'il faut regarder.
- Jamais deux couleurs vives qui se battent, jamais de dégradé arc-en-ciel. Un deuxième objet important : garde sa couleur au premier, passe l'autre en gris (`gris=1`).
- Vidéo longue avec schémas ou écrans : **fond clair, texte foncé**. Le fond sombre va aux titres, aux chapitres et aux photos.

## 4. Textes : fin, puis fort
- La phrase en **fin** (graisse 300), le mot important en **fort** (600 à 700), en couleur. **Un seul mot fort par écran.**
- **Deux polices au plus** : une sans empattement pour 80 % du texte, une spéciale (italique élégant, écriture à la main) pour un mot.
- **6 à 8 mots** par écran. Une phrase longue = deux scènes.
- Plus petit fait souvent plus classe, tant qu'on lit bien sur un téléphone : 34 px au moins en 1080 × 1920.
- Le texte se révèle mot après mot, du flou au net, en 0,3 s, **sans rebond**, au moment où le mot est dit.

## 5. Placer les choses
- **Grille de 3 × 3.** Le sujet principal est au centre ou sur un tiers, jamais entre les deux.
- **16:9** : équilibre gauche / droite. Objet sur un tiers, texte sur l'autre. Pour un écran, ce qu'on clique est au milieu.
- **9:16** : équilibre haut / bas. Objet en haut et texte en bas, ou titre en haut et animation au centre.
- **Diagonale** : deux ou trois objets, le premier grand, les autres plus petits ou plus loin.
- **Contraste** : par la taille, la couleur, la forme ou la matière. S'il n'y en a pas, on ne sait pas quoi regarder.
- **Écran trop vide** : des formes floues dans deux coins opposés (haut gauche, bas droite). Jamais plus : trop d'éléments sur les bords fatiguent.
- Mêmes arrondis, mêmes ombres, même vitesse d'animation dans toute la vidéo. C'est ça, une « marque ».

## 6. La personne filmée
- **Accroche** : le visage en haut (les yeux sur le tiers du haut), le texte en bas. Le plus fort au milieu : une grande question ou un mot négatif.
- **9:16** : les 40 % du bas s'assombrissent et se floutent, le texte se pose dessus.
- **16:9** : la personne d'un côté, l'autre moitié sombre et floue pour le texte, la liste ou la carte. Mêmes marges des deux côtés.
- Une carte ou une icône sous le texte : pas plus large que le texte, et l'ensemble reste centré.
- **Phrase négative** : noir et blanc (`nb=1`) et cadre plus serré, puis retour à la couleur sur la solution.
- **Dose** : dans une courte très animée, environ un quart de visage et trois quarts d'animation. `studio_lib.py` affiche le pourcentage. Dans une longue, garde plus de visage : c'est lui qui crée la confiance.
- Avant tout : enlève les silences, les hésitations et les prises ratées (`coupe.py`).

## 7. Garder l'attention
- **Première seconde** : quelque chose de fort à l'image, et un vrai changement de plan avant la deuxième phrase.
- **Une animation impressionnante tôt**, puis on alterne : expliquer, respirer, expliquer.
- **Courte** : un nouvel élément toutes les 0,5 à 1 s pendant les animations. **Longue** : un changement toutes les 2 à 4 s, et de vraies respirations.
- **Longue** : annonce les parties au début (`carrousel`), puis reprends la même image à chaque chapitre (`chapitre`). On sait toujours où on en est.
- Les bons moments au bon endroit : la preuve au moment où on doute, le prix après la valeur.
- **Mouvement** : tout bouge un peu (zoom très lent), rien ne saute. Entrées de 0,3 à 0,5 s, passages de 0,2 à 0,4 s. Deux sortes de passages au plus dans une vidéo.

### Les durées qui font « pro » (mesurées image par image)
| Ce qui bouge | Durée | Comment |
|---|---|---|
| un mot qui apparaît | 0,3 à 0,4 s | du flou au net, sans rebond |
| une série de cartes | une nouvelle toutes les 0,03 à 0,1 s | chacune met 0,4 s à se poser |
| une carte qui s'ouvre | 0,55 à 0,8 s | la moitié du trajet dans les 0,15 premières secondes, puis très doucement |
| le fond qui se floute derrière elle | 0,1 à 0,15 s | avant qu'elle ait fini de grandir |
| une sortie | 0,2 à 0,3 s | plus rapide que l'entrée |
| un grand passage de lumière | 1,3 s en tout | l'écran reste blanc 0,1 à 0,2 s |
| une image qui « attend » | toute la scène | elle grossit de 3 %, jamais immobile |
Entre deux animations, laisse du calme : même dans un montage très animé, l'image ne bouge vraiment qu'un quart à un tiers du temps.

## 8. Les bruitages (sans musique)
1. Écris la liste : le moment, ce qui bouge, le son.
2. Le pic du « whoosh » tombe pile sur la coupe. Un clic ou un « pop » pour une interface, une cloche douce pour un résultat.
3. Plus fort sur l'élément important, très discret sur le reste. Jamais plus fort que la voix.
`studio_lib.py` les pose tout seul.

## 9. S'inspirer sans copier
- Range tes captures d'écran préférées par type : un objet, deux objets, diagonale, interface, chiffres, titre.
- Pour refaire une scène, décompose-la : **1. les éléments** (fond, objet, forme, texte), **2. les effets** (flou, ombre, grain, noir et blanc), **3. l'animation** (fondu, lettre après lettre, rotation lente).
- Reprends une idée de mise en page, de couleurs ou de rythme. Jamais le visage, le logo, les textes ou les images de quelqu'un d'autre.

## 10. Relire comme un juge
Trois notes sur 10 : **l'idée** (ça surprend ?), **l'animation** (c'est fluide ?), **l'ensemble** (c'est propre et clair ?). Puis :
- [ ] On comprend chaque écran en une seconde, sans le son.
- [ ] Une seule couleur d'accent, un seul mot fort par écran.
- [ ] Aucun texte sur un visage, rien de coupé au bord.
- [ ] Pas deux scènes du même type à la suite.
- [ ] Une respiration après chaque explication difficile.
- [ ] Le volume des bruitages ne gêne jamais la voix.

## Images et extraits d'illustration (Pinterest et autres)
Une vidéo captivante montre ce que la voix dit. Dans une vidéo face caméra, la personne quitte l'écran 1 à 3 secondes pour laisser la place à une illustration, puis revient dans un autre plan (large, moyen, serré).

**Où chercher, dans l'ordre** : les photos et vidéos de la personne, les 396 objets du kit, une banque libre (Pexels, Pixabay), puis Pinterest quand c'est plus juste ou plus beau :
```
node scripts/images_web.cjs pinterest "african boutique owner aesthetic" boutique   # une planche numérotée, à regarder
node scripts/images_web.cjs telecharger boutique 2,8 proj/i                         # les images choisies
node scripts/images_web.cjs pinterest-video "sewing workshop hands" atelier          # des vidéos : numéro et durée sur chaque vignette
node scripts/images_web.cjs extrait atelier 3 proj/i 4 3                            # la n° 3 : 3 s à partir de la 4e seconde, sans le son
```
**Image ou vidéo ?** Une vidéo quand il y a un geste (coudre, verser, emballer, marcher) ; une image quand un objet ou un lieu suffit. Regarde plusieurs moments de l'extrait avant de le monter : la vignette ne montre que le début.
Une recherche précise en anglais, avec le lieu et l'ambiance (« african », « warm light », « aesthetic »), donne de bien meilleures images.

**Les règles**
- **Haut de gamme d'abord** : cherche avec « luxury », « cinematic », « commercial », « aesthetic », compare 2 ou 3 planches et garde les plus belles. Une vidéo de marque, logo visible, est permise si elle illustre bien la phrase : c'est la personne qui décide.
- **Court** : le temps de la phrase, en général 1 à 5 secondes. Jamais la vidéo entière de quelqu'un, jamais son montage recopié.
- **Au service de la phrase** : elle illustre ou prouve ce qui est dit. Sinon, on l'enlève.
- **Filigrane de banque d'images** (Adobe Stock, Shutterstock…) : prends une autre image, ça gâche la vidéo, et on ne l'efface pas. Le logo d'une marque dans la scène, lui, ne gêne pas.
- **Pas de fausse recommandation** : une marque ou une personne filmée ne doit pas avoir l'air de recommander le produit. Dans une pub, préfère les mains, les gestes, les lieux, les silhouettes.
- **Regarde les détails** en grand avant de monter : textes, marques, billets, alcool, symboles.
- **Largeur d'au moins 700 pixels**, en vertical si possible.

**À dire à la personne, une fois** : une image ou une vidéo vue sur Pinterest appartient toujours à son auteur, même pour 3 secondes. Une durée courte réduit le risque, elle ne donne pas un droit. Pour une publicité payante ou la vidéo d'un client, le plus sûr reste une image libre, achetée, créée par IA ou fournie par le client. La décision lui revient. Garde les liens dans `sources.txt`, et retire une image si son auteur le demande.
