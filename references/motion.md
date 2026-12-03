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
| `card` | carte arrondie (document, photo, vidéo), téléphone, ou la personne dans une carte | `src` ou `aroll:true`, `w`, `ratio`, `phone`, `push`, `tilt`, `fill`, `caption`, `r` | M7, M8 |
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
| `grid` | mur de cartes qui apparaît en vague, balayage bleu | `imgs` ou `n`, `cols`, `w`, `ratio`, `sweep`, `stagger` | M22 |
| `callout` | annotation : texte qui s'écrit + trait courbe vers un point | `text`, `to` [x,y], `size` | M23 |

Icônes disponibles (`icon`, `flow`, `crowd.center`) : user, users, cart, hourglass, recycle, mail, play, check, cross, money, bulb, lock, star, chart, heart, phone, doc, clock, bolt, target, gift, chat, search, gear, camera, home, eye, fire, bell, calendar, mic, rocket, sparkle, link, question. Elles sont dessinées par le moteur (aucune marque, aucun logo d'une autre société). Pour un vrai logo ou un objet 3D, utilise `image` avec le fichier fourni par l'utilisateur.

## 4. Son
`python3 <studio>/scripts/motion_sfx.py config.json --out bruitages.json` écrit la **feuille de sons** (`feuille_sons.md` : temps, ce qu'on voit, son) et `bruitages.json`. Montre la feuille, puis `python3 <studio>/scripts/sfx.py son.wav bruitages.json --out son.wav`.

## 5. Limites honnêtes
- Les objets 3D réalistes (cerveau, machine à sous, chevaux) ne sont pas dessinés par le moteur : `image` avec un PNG fourni, ou une icône `glow` à la place (dis-le).
- La personne « détourée » en bas est un recadrage avec fondu, pas un vrai détourage. Pour la passer devant un fond, `prepare.py --masks` et la scène `remake`.
- Les chiffres affichés (abonnés, chiffre d'affaires) viennent de l'utilisateur ; un chiffre d'exemple est marqué « exemple ».
