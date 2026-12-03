# Scène `motion` : motion design explicatif, en 9:16 comme en 16:9

Moteur : `scripts/motion.js` (chargé par `engine.html`). Codes du look book : **M1 à M24** (`codes.md`, vignettes `vignettes/M*.jpg`). Leçons de montage qui vont avec : `lecons-motion.md`.

Une scène `motion` = **un fond** + **la personne (A-roll)** + **une caméra** + **des calques minutés** + **un sous-titre minimal**. Les positions sont en fractions du cadre (`x`, `y` de 0 à 1), les tailles en `m` = 1 % du petit côté : la même scène marche en 1080×1920, 1920×1080, 1080×1350 ou 1080×1080. Les temps des calques (`at`, `out`) sont en secondes depuis `t0`.

Exemples complets à copier : `exemple-motion-9x16.json` (codes M1 à M18 et M24) et `exemple-motion-16x9.json` (M19 à M23). Vérifie toujours avec `render.mjs --stills`.

## 1. Le cadre de base (à respecter dans chaque scène)
En 9:16 (« dossier sombre ») :
- **tiers haut** : titre cinématique (`title`), 6 à 7 mots, une police sans-serif, **un** mot en italique serif, souligné rouge ;
- **centre** : l'animation (un seul objet focal en couleur d'accent) ;
- **bas** : la personne (`"aroll":"bottom"`, de 70 % à 100 % de la hauteur, fondu vers le fond) ;
- entre les deux : le sous-titre de 1 ou 2 mots (`sub`, automatique depuis `words.json`).

En 16:9 (« toile blanche ») : fond `canvas` quadrillé, phrases qui s'écrivent mot à mot avec le mot fort dans une boîte bleue (`typeline`), objets posés sur la toile, caméra qui glisse et zoome de l'un à l'autre (`cam`), retours réguliers à la personne en plein écran.

## 2. Champs de la scène
```json
{"t0":0,"t1":2.4,"type":"motion","bg":"dark","aroll":"bottom","tin":"zoomblur",
 "colors":{"accent":"#e3262d"},
 "title":{"top":"Chaque business se résume à","main":"3 choses *simples*"},
 "cam":[[0,1,0.5,0.5],[2.4,1.08,0.5,0.45]],
 "sub":{"max":2},
 "layers":[{"kind":"funnel","items":["Trafic","Tunnel","Offre"],"at":0.2}]}
```
| champ | rôle |
|---|---|
| `bg` | `dark` (gris très sombre pointillé + vignette), `light` (blanc cassé, trame et grille qui s'effacent au centre), `canvas` (toile quadrillée 16:9), `paper`, `black`, ou une couleur `#hex` |
| `colors` | `accent` (le seul objet que l'œil doit regarder), `ink`, `paper`, `dark`, `blue` (surlignage), `green` (courbes). Valeurs de la marque : `palette.py logo.png`. Réglage commun : `"motion":{"bg":…,"colors":…,"sub":…}` à la racine du config |
| `aroll` | `bottom` (par défaut en 9:16 si `source` existe), `full` (plein écran), `right` (personne décalée à droite, côté gauche assombri pour un graphique), `none`. Objet : `{"mode":"bottom","y":0.7,"fy":0.25,"z":1.1,"fade":7,"dim":0.2}` |
| `title` | titre cinématique de la scène (même réglages que le calque `title`) ; une chaîne suffit : `"title":"Le *trafic*"` |
| `cam` | caméra `[[temps, zoom, cx, cy], …]` (cx, cy = point mis au centre) ; mouvement adouci entre deux clés |
| `tin` | entrée : `cut`, `zoomblur`, `whip`, `wipeup`, `slideup`, `pop`, `fade`, `dip`, `flash` ; `tinD` = durée (0,32 s par défaut) |
| `tout` | sortie : `dip` (vers le noir) ou `flash` ; `toutD` |
| `sub` | sous-titre minimal : `false` pour le couper, ou `{"max":2,"y":0.655,"size":4.2,"pill":false}` |
| `srcOffset` | comme partout : image source = t + srcOffset |
| `push` | zoom continu de la scène quand il n'y a pas de `cam` (0,03 par défaut, 0 = fixe) |
| `faceFirst` | réglage commun (`"motion":{"faceFirst":1.5}`) : une vidéo face caméra commence toujours sur le visage ; la première scène montre la personne en plein écran pendant ce temps si son `aroll` n'est pas déjà `full` (`0` pour couper) |
| `punch` | `false` coupe le recadrage serré/large automatique de la personne plein écran |

Sans `tin`, la transition est choisie automatiquement (voir « Mouvement automatique » dans `config.md`) ; `"dynamique": false` à la racine coupe tout le mouvement automatique.

Transitions vues dans la vidéo étudiée : `zoomblur` (zoom flou d'une scène à l'autre, le plus fréquent), `wipeup` (une feuille blanche monte et recouvre la personne : passage au thème clair), `slideup` (le contenu glisse vers le haut en flou), `whip` (filé horizontal), `dip` (fondu au noir pour revenir à la personne), `pop`.

## 3. Les calques (`layers`)
Champs communs : `at`, `out`, `x`, `y`, `in` (`pop`, `grow`, `rise`, `drop`, `left`, `right`, `blur`, `fade`, `none`), `din`, `dout`.

| `kind` | Ce qu'on voit | Réglages principaux | Code |
|---|---|---|---|
| `title` | petite ligne + grande ligne, un *mot* en italique serif, soulignement rouge qui se trace | `top`, `main` (`*mot*`), `size`, `ts`, `al`, `underline`, `itCol` | M1 |
| `funnel` | disques rouges 3D qui tombent l'un après l'autre (entonnoir, chapitres) | `items`, `w`, `gap`, `h`, `stagger`, `taper` | M2 |
| `crowd` | foule d'icônes en anneaux ou en grille, une part en rouge, icône centrale, point d'interrogation | `mode` (`ring`/`grid`), `n`, `red`, `center`, `label`, `q` (temps du ?), `r`, `cols`, `spin` | M3, M4 |
| `flow` | nœuds (icônes en tuiles ou ronds, photos) reliés par des traits courbes qui se tracent | `nodes` [{`icon`/`img`,`x`,`y`,`label`,`tile`,`accent`,`dashed`,`s`,`at`}], `links` [[a,b,at]], `step`, `s` | M5, M6 |
| `card` | carte arrondie (document, photo, vidéo), téléphone, ou la personne dans une carte | `src`, `clip` (vidéo qui joue, voir plus bas) ou `aroll:true`, `w`, `ratio`, `phone`, `push`, `tilt`, `fill`, `caption`, `r` | M7, M8 |
| `orbit` | avatars ronds qui tournent autour d'un objet | `imgs`, `n`, `center`/`centerImg`, `r`, `s`, `speed` | M9 |
| `script` | boîte de script : lignes qui s'écrivent, mots forts en couleur, ou barres de texte | `title`, `lines` (`*mot*`) ou `bars`, `hl`, `w`, `step` | M10 |
| `chart` | courbe de croissance qui se trace avec lueur, valeur qui compte | `points` (0 à 1), `value`, `label`, `col`, `panel`, `dur` | M11 |
| `counter` | grand nombre qui compte (abonnés, ventes, vues) | `from`, `to`, `prefix`, `suffix`, `label`, `size`, `accent`, `dur` | M12 |
| `prompt` | boîte de prompt d'IA qui s'écrit, curseur, bouton d'envoi | `text`, `title`, `cps`, `w`, `lines` | M13 |
| `icon` | icône au trait dans une tuile, un rond, une lueur | `name`, `s`, `tile`, `accent`, `float`, `col` | M14 |
| `image` | image détourée (objet réel, cerveau, logo) avec lueur et flottement | `src`, `w`, `glow`, `float`, `spin`, `round` | M15 |
| `clock` | chronomètre qui tourne | `label`, `r`, `dur` | M16 |
| `pill` | pilule d'emphase rouge | `text`, `size`, `col`, `ink` | M17 |
| `word` | grand mot en capitales sur la personne + petite ligne | `text`, `small`, `size`, `accent` | M18 |
| `typeline` | phrase qui s'écrit mot à mot ; mot fraîchement apparu en bleu clair ; `[mot]` dans une boîte bleue | `text`, `size`, `maxw`, `al`, `wps` ou `times`, `hlCol` | M19 |
| `badges` | pastilles numérotées en dégradé de bleus, fils qui tombent du haut | `items` ou `n`, `s`, `lines`, `labels`, `colors`, `stagger` | M20 |
| `donut` | anneau de pourcentage qui se remplit par segments, chiffres qui comptent | `segments` [[valeur, étiquette, couleur]], `r`, `th`, `dur`, `pause` | M21 |
| `grid` | mur de cartes qui apparaît en vague, balayage bleu | `imgs`, `clips` (vidéos qui jouent) ou `n`, `cols`, `w`, `ratio`, `sweep`, `stagger` | M22 |
| `carousel` | 5 vidéos ou plus qui défilent en boucle, 3 visibles (une au centre en grand, deux sur les côtés, inclinées et assombries) | `clips`, `step` (secondes par cran), `w`, `gap`, `y`, `tilt` | M22 |
| `perso` | personnage détouré (mascotte 3D, avatar, vraie personne) qui joue ses propres mouvements et en ajoute : entrée, respiration, sauts, gestes calés sur les mots, changement de pose, cercle derrière le buste, ombre au sol | `clip` (dossier de `perso.py`), `x`, `y` (bas du personnage), `h` (hauteur), `in` (`rise`, `pop`, `drop`, `left`, `right`, `fade`, `none`), `gestes` [[t,`saut`/`punch`/`penche`/`tremble`/`zoom`/`glisse`/`flip`, valeur]], `poses` [[t, clip, {x,y,h}]], `vivant`, `ombre`, `disque` {`col`,`r`,`y`} | — |
| `appli` | tutoriel d'appli : un téléphone avec les écrans **recréés** (pas une capture), qui glissent d'un écran à l'autre, et un anneau violet qui pulse là où il faut appuyer (avec une bulle « Appuie ici »), puis l'appui et une onde | `ecrans` [{`at`, `tr` slide/up/fade/none, `fond`, `scroll`, `els`}], `taps` [[t, x, y, texte]], `dp` (360 = largeur d'écran de référence), `w`, `ratio` (2.18 = Android), `depuis` + `in:"none"` pour continuer la même maquette d'une scène à l'autre, `avance` (s d'anneau avant l'appui). Éléments en dp : `rect`, `text`, `img`, `icon`, `btn`, `damier`, `scan`, `fond`, `toast` ; `fixe:true` = ne défile pas | clic à chaque tap, whoosh à chaque écran, ding sur détourage et message |
| `detour` | démo de détourage (appli photo, e-commerce) : la photo d'origine, un trait lumineux qui descend et retire le fond (damier transparent), puis des fonds qui s'ouvrent en cercle sous le produit avec leur nom ; étiquettes Avant / Après | `photo`, `cut` (même cadrage, fond transparent : rembg `u2net` pour un objet tenu en main), `w`, `ratio`, `scan` [début, fin], `fonds` [[t, image ou `#hex`, nom]], `avant`, `apres` (`null` pour masquer), `col` | — |
| `price` | prix de lancement : étiquette, ancien prix barré par un trait rouge qui se trace, nouveau prix qui surgit avec lueur | `label`, `old`, `now`, `cur`, `note`, `size`, `big` | — |
| `callout` | annotation : texte qui s'écrit + trait courbe vers un point | `text`, `to` [x,y], `size` | M23 |

**Vidéos dans les cartes** (`clip` sur `card`, `clips` sur `grid`) : un dossier d'images `0001.jpg…` à 30 i/s, tiré d'une vidéo avec
`ffmpeg -ss 0 -t 8 -i demo.mp4 -vf "setpts=PTS/1.5,fps=30,scale=540:-2" -q:v 4 clips/demo/%04d.jpg` (`setpts=PTS/1.5` = accéléré ×1,5). Dans le config : `"clip":"clips/demo"` ou `{"dir":"clips/demo","n":160,"from":1.2}` (`n` = nombre d'images pour boucler, `from` = départ en secondes). C'est la base des **pubs premium** : téléphones qui jouent les meilleurs moments, mur de démos qui s'allume en vague.

Les titres trop longs rétrécissent seuls pour tenir dans 90 % de la largeur (`maxw` pour changer).

Icônes disponibles (`icon`, `flow`, `crowd.center`) : user, users, cart, hourglass, recycle, mail, play, check, cross, money, bulb, lock, star, chart, heart, phone, doc, clock, bolt, target, gift, chat, search, gear, camera, home, eye, fire, bell, calendar, mic, rocket, sparkle, link, question. Elles sont dessinées par le moteur (aucune marque, aucun logo d'une autre société). Pour un vrai logo ou un objet 3D, utilise `image` avec le fichier fourni par l'utilisateur.

## 4. Son
`python3 <studio>/scripts/motion_sfx.py config.json --out bruitages.json` écrit la **feuille de sons** (`feuille_sons.md` : temps, ce qu'on voit, son) et `bruitages.json`. Montre la feuille, puis `python3 <studio>/scripts/sfx.py son.wav bruitages.json --out son.wav`.

## 5. Pub premium à partir d'une voix off existante (méthode testée)
1. `python3 <studio>/scripts/separe_voix.py ancienne_pub.mp4 --out voix.wav` récupère la voix (musique et bruitages enlevés), puis `audio.py voix.wav --out voix.wav` (-14 LUFS).
2. `prepare.py voix.wav --audio-only --words` pour les mots minutés ; corrige les noms de marque dans `words.json`.
3. Démos de l'utilisateur → clips accélérés ×1,5 (voir plus haut), seulement les moments où ça bouge.
4. Une scène par idée, coupée sur les mots : titre en haut (mot fort en italique), objet focal au centre (téléphone qui joue un clip, mur de clips, icône lumineuse, compteur, foule), sous-titre en bas ; logo de la marque en petit en haut de chaque scène.
5. Fin : visuel du produit (1 à 1,5 s), puis `price` (au moins 3 s à l'écran) + pilule « Clique sur le bouton ».
6. `rythme.py`, `motion_sfx.py` (le prix a son clic et son ding), `sfx.py`, rendu, `qa.py`.

Règles tenues pour les pubs : extraits accélérés ×2,2 ou plus, jamais deux fois la même personne à l'écran en même temps (étiqueter chaque extrait par personne et vérifier chaque scène), style Apple (scène `ombres`) pour les moments d'explication et de vente, revue finale de la planche contact de chaque vidéo avant de la donner.

## 5 bis. Vidéo avec personnage (mascotte ou avatar) : la rendre rythmée
1. Détourer les poses : `python3 scripts/perso.py video.mp4 --poses poses.json --out perso` (fond retiré image par image avec `u2net_human_seg`, recadré sur le personnage, images WebP transparentes). Couper chaque pose **après** ses fondus et **avant** qu'un autocollant ou un texte ne touche le personnage, sinon il reste collé (`zone` pour ignorer une partie de l'image).
2. Un calque `perso` par scène, la pose qui colle à la phrase (bras croisés = affirmation, main tendue = « je te montre », main au menton = « sinon… », haussement d'épaules = « mais attention »).
3. Un geste sur chaque mot fort : `saut` sur le verbe clé, `punch` sur le chiffre ou le nom, `tremble` sur « attention », `penche` pour relancer une phrase longue. Avec la respiration automatique, le personnage ne reste jamais figé.
4. Le personnage en bas (pieds ou taille coupés par le cadre), l'illustration en haut, le sous-titre en pilule par-dessus la jupe ou les jambes, jamais sur le visage.
5. Fond clair : une couleur `#hex` claire par scène (crème, sable, sauge) en alternance ; le cercle `disque` blanc derrière le buste le détache du fond.
6. Couleur de la tenue : `python3 scripts/teinte.py perso/pose perso2/pose` (voile vert en vieux rose par défaut) ; à faire aussi sur les extraits où le personnage apparaît, pour qu'il ait la même tenue partout.
7. Les infos de compte d'une personne (pseudo, abonnés) se floutent sur l'image avant de l'utiliser (PIL `GaussianBlur` sur la zone).

## 5 ter. Tutoriel d'appli « où cliquer » (méthode testée)

1. Prendre des captures de l'appli (enregistrement d'écran) et **recréer** chaque écran en éléments `appli` (coordonnées en dp = pixels de la capture / 2 pour un écran de 720 px). Les vignettes réelles (photos d'accueil) peuvent être recadrées depuis la capture.
2. Une scène par étape, titre « Étape N » + action (« Appuie sur *Exporter* »), sous-titres coupés (`sub:false`) : le titre et la bulle du tap suffisent.
3. La même maquette passe de scène en scène : `depuis` = début de la scène − début du téléphone, `in:"none"`, `tin:"cut"`. Les écrans et les taps sont écrits sur l'horloge du téléphone.
4. Le tap tombe sur le mot de la voix (« appuie sur **Exporter** ») ; l'anneau apparaît 1,1 s avant pour que l'œil le trouve. L'écran suivant arrive 0,35 s après le tap.
5. Si un écran n'est pas dans l'enregistrement, le recréer de façon plausible et le dire au client.
6. **Voix IA : vérifier qu'elle ne crie pas** avant le montage : `python3 voix_cri.py voix.wav --words words.json`. Les voix « pub » s'emballent sur les noms de boutons, les « ! » et les guillemets. Pour un tuto, prendre une voix « décontractée » et écrire le texte sans « ! » ni guillemets.

## 6. Limites honnêtes
- Les objets 3D réalistes (cerveau, machine à sous, chevaux) ne sont pas dessinés par le moteur : `image` avec un PNG fourni, ou une icône `glow` à la place (dis-le).
- La personne « détourée » en bas est un recadrage avec fondu, pas un vrai détourage. Pour la passer devant un fond, `prepare.py --masks` et la scène `remake`.
- Les chiffres affichés (abonnés, chiffre d'affaires) viennent de l'utilisateur ; un chiffre d'exemple est marqué « exemple ».
