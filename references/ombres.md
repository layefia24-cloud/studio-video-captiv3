# Scène `ombres` : rendu premium papier et cartes à ombres douces

Moteur : `scripts/ombres.js` (chargé par `engine.html`). Règles de goût : skills d'Emil Kowalski dans `outils/emil-skills/` (`apple-design`, `choreograph`, `animate`).

Le look : un fond papier clair à grain fin ; des cartes d'interface blanches qui flottent grâce à des ombres en plusieurs couches très transparentes ; la personne dans le bas de l'écran ; le sous-titre en pastille noire, police mono en capitales, mots clés en bleu, posé sur la jointure entre les deux. C'est le style des Reels « tech » qui expliquent un outil ou une offre.

Modèle complet : `exemple-ombres-9x16.json` (vidéo face caméra de 44 s, 17 scènes : 4 plans visage, 4 plein écran de cartes, le reste en écran partagé).

## 1. Les trois mises en page
Fond : `"bg":"dark"` sur une scène = nuit bleutée avec halos de couleur et trame de points (look néon) ; `glow` = 3 couleurs des halos. Sans `bg`, fond papier (`colors.paper`).

| `layout` | Ce qu'on voit | Quand |
|---|---|---|
| `split` (par défaut) | cartes dans le haut (de 0 à `split`, 0,6 par défaut), personne dans le bas | la plus grande partie de la vidéo |
| `full` | cartes en plein écran, la personne disparaît | **2 s maximum**, pour une idée forte (hook, chiffre, démonstration), puis retour à `split` |
| `face` | personne en plein écran, cartes éventuelles par-dessus | une phrase d'émotion ; évite si la vidéo source a déjà des sous-titres incrustés en bas |

**Règle du kit : une vidéo face caméra commence toujours sur le visage.** Si la première scène n'est pas `face`, le moteur montre d'abord la personne en plein écran pendant 1,5 s (`"ombres":{"faceFirst":1.5}`, `0` pour couper), puis démarre la scène ; les temps de ses cartes partent de la fin de ce plan. Mieux : écris toi-même une première scène `face` sur la première phrase.

Alterne : visage plein écran sur les phrases d'émotion, de question ou d'aveu (début, « tu veux… mais… », révélation, fin), cartes pour les faits et les chiffres.

Règle de rythme : jamais plus de 2 s en plein écran de cartes d'affilée. Au retour en `split`, le panneau de la personne remonte tout seul en 0,3 s (`slide` pour changer).

## 2. Réglages de la scène
```json
{"t0":9.4,"t1":14.1,"type":"ombres","layout":"split",
 "cards":[{"kind":"rows","y":0.36,"items":[…]},{"kind":"meter","label":"…","to":95,"y":0.8,"at":1.6}],
 "cursor":[[0.5,0.6,0.7],[1.0,0.83,0.5,1]]}
```
| champ | rôle |
|---|---|
| `cards` | les cartes (section 3) ; `x`, `y` = centre en fractions de la zone des cartes, `at` / `out` en secondes depuis `t0` |
| `zoom` | taille des cartes (1,15 en `split`, 1,18 en `full`) ; `push` = poussée lente pendant la scène (0,025) |
| `cursor` | souris : `[[temps, x, y, clic?], …]` ; un clic fait une onde bleue |
| `person` | cadrage de la personne : `fy` (0,2 = garde le haut du cadre), `z` (zoom), `push` |
| `face` | cadrage en plein écran (`layout: face`) : `z`, `cy`, `push`. **Source avec des sous-titres déjà incrustés en bas** : `{"z":1.35,"cy":0}` zoome en gardant le haut et sort la bande du bas du cadre (0 à 74 % de la hauteur) |
| `sub`, `subY`, `subSize`, `hl` | sous-titre : `false` pour le couper, hauteur, taille, mots clés en bleu en plus de ceux du réglage global |
| `hold` | `true` : les cartes ne sortent pas en fondu à la fin (enchaînement avec la même carte) |

Réglages communs à la racine du config :
```json
"ombres":{"split":0.6,"maxWords":3,"zoom":1.15,"faceFirst":1.5,"person":{"fy":0.2,"push":0.03},"face":{"z":1,"cy":0.4},
  "hl":["offres","vendre","formation"],"colors":{"blue":"#2f7bf6","paper":"#efeeea"}}
```
Mets `"dynamique": false` à la racine : la scène gère elle-même son mouvement.

## 3. Les cartes (`kind`)
Champs communs : `at`, `out`, `din` (durée d'entrée, 0,42 s), `dout` (sortie, 0,16 s), `from` (échelle de départ, 0,94), `rise` (montée en px, 26), `x`, `y`, `w`.

| `kind` | Ce qu'on voit | Réglages |
|---|---|---|
| `headline` | gros titre noir, le `*mot*` en blanc sur une boîte bleue qui se déroule | `lines`, `size`, `box` |
| `notif` | notification de téléphone (icône d'app, titre, texte) | `app`, `title`, `text`, `time`, `icon`, `c1`/`c2`, `ring` |
| `chat` | bulles de discussion qui arrivent une à une ; `"..."` ou `typeUntil` = points qui tapent | `msgs:[{from:"them"/"me",text,at,typeUntil}]`, `size` |
| `rows` | étapes en lignes (numéro, icône, titre, sous-titre), coche à `done`, contour bleu à `active` | `items:[{title,sub,icon,color,done,active,right}]`, `h`, `gap` |
| `meter` | jauge : étiquette, valeur qui compte, barre qui se remplit | `label`, `from`, `to`, `unit`, `fillAt`, `dur`, `ring` |
| `offer` | fiche d'offre : pastille de gamme, titre, lignes cochées, vignettes vidéo | `tier`, `color`, `title`, `lines`, `price`, `tiles`, `tilesAt`, `ring` |
| `timer` | anneau qui se remplit jusqu'à `hours`, puis pastille « Livrée » | `hours` (nombre atteint), `unit` (texte après le nombre, « h » par défaut : `" s"`, `" min"`), `col`, `label`, `fillAt`, `dur`, `done`, `doneText` |
| `fan` | 1 document → flèche → grille de N vignettes (une idée déclinée) | `from`, `n`, `cols`, `count` |
| `toggle` | réglages avec interrupteurs qui basculent | `items:[{label,icon,from,on,flip,col}]` |
| `course` | fiche formation : icône, titre, badge, leçons qui se cochent | `title`, `sub`, `badge`, `lessons`, `doneAt` |
| `comment` | champ de commentaire : le mot se tape, clic sur envoyer, réponse en notification | `text`, `typeAt`, `cps`, `sendAt`, `reply`, `replySub`, `replyAt` |
| `actions` | boutons ronds (liker, s'abonner, partager, enregistrer) qui s'allument au bon mot | `items:[{icon,label,at,col,ring}]` |
| `pill` | pastille colorée avec icône | `text`, `icon`, `bg`, `size` |
| `big` | grand chiffre qui compte, avec légende | `to`, `from`, `suffix`, `label`, `size` |

| `clip` | extrait vidéo qui joue : dans un téléphone (extrait vertical), dans une fiche (horizontal) ou en plein écran (`fill:true`) ; en fond animé derrière des cartes avec `blur` (22) et `dim` (0,5) | `src` (dossier écrit par `clips.py`), `w`, `tilt`, `skip` (s sautées au début), `speed`, `loop`, `blur`, `dim`, `label`, `labelIcon`, `labelBg`, `labelSize` |
| `wall` | mosaïque d'extraits qui jouent, vignettes qui arrivent l'une après l'autre (« toutes ces vidéos ») | `srcs` (extraits ou images), `cols`, `w`, `ratio`, `step`, `hi` (vignette entourée), `hiAt`, `kb` (zoom très lent des images, ex. 0,015 par seconde : « vidéos ennuyeuses ») |
| `image` | visuel (produit, capture) avec ombre douce | `src`, `w`, `r`, `float`, `card` |
| `price` | prix de lancement : ancien prix barré (le trait se trace), nouveau prix qui arrive, badge de remise | `old`, `now`, `tag`, `badge`, `note`, `strikeAt`, `newAt`, `size` |
| `cta` | bouton d'appel à l'action qui respire, puis un doigt le touche | `text`, `tapAt`, `size`, `bg`, `icon` |
| `mascot` | mascotte détourée (PNG) : arrive avec un rebond, respire, change de pose, bulle de parole | `src`, `w`, `poses:[{at,src}]`, `say` (texte ou lignes, `*mot*` en couleur), `sayAt`, `sayOut`, `sayX`, `sayY`, `tail`, `flip`, `bob` (0 = immobile), `pop:false` (pas de rebond : pour un personnage coupé au bord de l'image, collé au bord de l'écran) |
| `chapter` | gros numéro de chapitre dans un cercle qui éclate, avec une onde | `n`, `r`, `col`, `label`, `lsize` |
| `curve` | courbe qui se trace, puis se transforme (chute → remontée) ; avec `value`, une somme suit le bout de la courbe et change avec sa hauteur | `mode` (`drop`, `rise`, `flat`, `hold`), `to`, `toAt`, `drawAt`, `dur`, `mark:{text,at,u}`, `title`, `col`, `col2`, `value:{min,max,step,prefix,suffix,size}` (somme au bas et au haut du graphique, `suffix` « F » par défaut) |
| `ease` | easing expliqué : une balle traverse la piste en boucle et laisse des points espacés dans le temps (leur écart montre la vitesse), courbe position/temps dessous | `mode` (`linear`, `easeout`, `easeinout`), `label`, `col`, `dark`, `dur`, `pause`, `runAt`, `graph:false` (piste seule), `note`, `noteAt`, `noteBg` |
| `swipe` | traits rapides qui traversent une zone (geste d'étalage trop vite) | `w`, `h`, `n`, `period`, `col`, `angle`, `lw`, `out` |
| `orbit` | point lumineux qui tourne en petits cercles (massage) avec traînée, plus un anneau de progression optionnel | `r`, `r2`, `loops`, `rev`, `trail`, `col`, `glow`, `dot`, `lw`, `ring:{at,dur,col,gap,lw}` |
| `shine` | reflet diagonal qui balaie une carte ou un produit (coins arrondis) | `w`, `h`, `r`, `period`, `a` |
| `sparkle` | étoiles à 4 branches qui scintillent autour d'une zone | `w`, `h`, `n`, `col`, `size` |
| `stamp` | tampon penché qui s'écrase (FAUX, VRAI, STOP) | `text`, `size`, `rot`, `col`, `fill` |
| `network` | réseau néon : la marque au centre, des nœuds qui se relient puis s'allument (à mettre sur `"bg":"dark"`) | `items:[{label,icon,at,on,off,col}]`, `r`, `rx`, `cr`, `nr`, `center` (par défaut la marque du config), `a0` |

Icônes : `check x plus heart share bookmark clock store doc play spark send user film bolt cap msg cam chart bell euro sun arrow down tag lock gift`.

## 4. Les règles de goût appliquées (à respecter si tu ajoutes une carte)
- **Ombres en couches**, jamais une bordure franche : contact (1 px), proche (4 px), moyenne (12 px), ambiante (28 px), opacités de 6 à 8 %, plus un contour à 7 % et un filet clair en haut (la lumière qui accroche le bord).
- **Plus la surface est grande, plus l'ombre est profonde** ; les petites pastilles ont une ombre courte.
- **Entrées en ease-out** (rapides au début, douces à la fin), en 0,3 à 0,45 s ; jamais d'ease-in pour une entrée.
- **Une seule entrée par carte** : si la carte arrive, son contenu est déjà là (sauf un détail qui sert le propos : coche, jauge, frappe).
- **Décalages inégaux** : le principal d'abord, puis 60 à 80 ms, puis de moins en moins ; jamais un métronome.
- **Sorties courtes et simultanées** (0,16 s), tout part en même temps.
- **Se matérialiser** : flou, échelle et opacité ensemble, pas un simple fondu.
- **Un seul accent** (le bleu) pour ce que l'œil doit regarder : mot clé, carte active, bouton.

## 5. Vérifier
`node <studio>/scripts/render.mjs --config config.json --stills 1,5,9 --out apercu` : une image par scène, puis la vidéo complète avec `--audio`. Contrôle que le sous-titre ne cache pas une carte (sinon `subY`), que rien ne déborde du cadre (sinon `zoom` ou `w`), et que la personne reste cadrée sur le visage (`person.fy`).

## 6. Pub sans visage : extraits vidéo, prix, bouton
Pour une publicité montée à partir de vidéos de démonstration (pas de personne face caméra) : toutes les scènes en `layout: "full"`, un plan nouveau toutes les 1 à 1,5 s.
1. **Extraits** : `python3 <studio>/scripts/clips.py demo.mp4 --de 3 --a 9 --vitesse 1.6 --out clips/ecom` coupe le meilleur passage, l'accélère (1,3 à 2 fois) et l'écrit en images. `--l 1080` pour un extrait montré en plein écran, 540 suffit dans un téléphone. Plusieurs d'un coup : `clips.py liste.json`.
   **Vitesse** : `"ombres":{"clipSpeed":1.7}` accélère encore tous les extraits au rendu (en plus de `--vitesse`), `speed` sur une carte pour un extrait à part ; `skip` reste en secondes de l'extrait. Vérifie qu'un extrait ne finit pas avant son plan (`skip + durée du plan × vitesse` ≤ durée de l'extrait), sinon il reboucle : `"loop": false` le fige sur sa dernière image.
2. **Rythme** : alterne plein écran d'un extrait (`clip` + `fill:true`, zoom 1, avec une pastille), téléphone seul ou en paire inclinée, mosaïque (`wall`), gros titre, carte (notification, jauge, étapes). Jamais deux fois la même mise en page d'affilée. Choisis le moment de l'extrait avec `skip` : regarde une image par seconde de l'extrait avant.
3. **Coupes franches** : mets `"hold": true` sur chaque scène et `"din": 0.3` sur les cartes ; un fondu de sortie à chaque coupe laisse un écran vide sur les scènes courtes.
4. **Fin** : visuel du produit (`image`), `price`, puis `cta` ; `"sub": false` sur cette scène, et 1,5 s de plus que la voix pour laisser lire le prix.
5. **Marque** en haut de chaque image : `"ombres":{"brand":{"a":"STUDIO","b":"CAPTIV"}}` (`"brand": false` sur une scène pour la cacher).
6. **Voix d'une ancienne vidéo** déjà mixée avec sa musique : sépare la voix (`pip install demucs`, puis `python -m demucs --two-stems=vocals -o sep voix.wav`), transcris `vocals.wav` avec `prepare.py --audio-only --words`, et remets la musique d'origine (`no_vocals.wav`) en fond avec `audio.py --musique … --musique-db -16`.


## 7. Vidéo avec mascotte (sans visage)
1. Détourer la planche d'autocollants : `python3 scripts/decoupe_autocollant.py planche.jpg sourire reflechit pouce …` (un PNG transparent par pose).
2. Une pose = une émotion du script : réfléchit (question), perplexe / haussement (problème), sourire / confiant (solution), clin d'œil pouce (appel à l'action), bras croisés (autorité).
3. La mascotte ne reste jamais seule plus de 2 s : elle réagit à côté d'une carte (`x` 0,25 ou 0,75, `w` 420 à 560) ; une bulle `say` de 2 à 5 mots reprend le mot clé.
4. Accroche « avant / après » : d'abord un mur de vidéos ennuyeuses (images fixes ternes, plan fixe, texte seul, barre de lecture presque vide, « 12 vues », `kb` 0,015), puis plus tard le mur des vidéos rythmées comme solution.
5. Rythme type « liste » : `chapter` (le numéro éclate) → la carte qui illustre → `stamp` ou coche → chapitre suivant ; un passage `bg:dark` avec `network` pour présenter le produit, puis retour au papier pour le prix.
