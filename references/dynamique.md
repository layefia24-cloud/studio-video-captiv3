# Style « dynamique » : contenus quotidiens non publicitaires

C'est le style par défaut des **2 à 3 vidéos par jour** qui construisent l'audience (veille « Challenge IA », astuces, listes d'outils), quand il n'y a ni produit à vendre ni bouton d'achat à la fin.

## À quoi ça ressemble
- Le personnage de la personne, si elle en a un, est en bas de l'écran (`references/mascotte.md`) ; sinon le contenu se recentre. Il change de pose à chaque scène, avec un léger mouvement et un petit rebond. Il est seul : jamais deux personnages en même temps, ni deux fois le même visage à l'écran en même temps.
- Les sous-titres s'affichent mot à mot. Le mot dit est en couleur pleine, les mots déjà dits sont atténués. Les mots-clés sont dans une boîte avec des poignées de sélection.
- En haut, une interface animée change toutes les 0,5 à 1 s : cartes numérotées qui se retournent, avant/après avec volet, fenêtre de chat qui tape, liste qui se coche, réseau d'applis, terminal, compteur, courbe, tampon.
- La fin est toujours la même :
  1. la carte de profil, dont le bouton « S'abonner » se fait toucher, avec la grille du challenge ;
  2. le mot-clé se tape dans la case de commentaire, sur un clavier AZERTY ;
  3. les notifications de messages s'empilent.
- Pas de musique. La voix et des bruitages discrets suffisent.

## Les deux palettes, à alterner d'une vidéo à l'autre
| Palette | Fonds | Sous-titres | Pour |
|---|---|---|---|
| `neon` | noir, accent vert citron lumineux | au milieu (sous l'interface) | outils, codes, « secret », tech |
| `terra` | terracotta / crème / anthracite en coupes franches | en haut | listes de projets, méthodes, finances |

Change de fond à chaque scène (`bg`) : c'est la coupe franche qui donne le rythme.

## Le personnage (facultatif)
Le kit n'en fournit pas : chacun crée le sien avec ChatGPT ou Gemini, puis `mascotte.py` le découpe dans `proj/mascotte/`.
Textes à copier, noms des 27 poses, bouche qui parle, `gestes` : `references/mascotte.md`. La pose suit le sens de la phrase
(`pensive` pour une question, `serieuse` pour une mise en garde, `mains` pour expliquer, `pouce` pour le résultat).
Sans `proj/mascotte/`, écris quand même une pose dans `B(…)` : elle est ignorée.

## Le script : challenge 21 jours
Chaque vidéo quotidienne fait partie du **challenge « 21 jours pour maîtriser l'IA et ses secrets »**. Demande le numéro du jour, ne le devine pas : plusieurs vidéos peuvent partager le même jour.

Ordre du script :
1. **Le hook**, en premier, sans « Challenge IA. » devant.
2. Une ou deux phrases, puis le rappel du jour : « N'oublie pas : on est au premier jour du challenge vingt et un jours pour maîtriser l'IA et ses secrets. » Si une autre vidéo du même jour est déjà sortie : « on est toujours au premier jour ».
3. Le corps.
4. La fin, toujours en deux temps : « Abonne-toi et regarde les autres vidéos du challenge. Et commente mot pour recevoir les cinq skills (le lien, les onze prompts…) tout de suite, si t'es abonné. »

### Le mot à commenter : bien prononcé, en grand
- Dans `voix.txt`, écris le mot **en minuscules** (« commente photo »), jamais en capitales : la voix lit les capitales lettre par lettre ou les déforme (« commande peu d'auto », « comment te skiller »). Dans le build, `t = T(W); mot_cta(W, t)` l'affiche en MAJUSCULES dans les sous-titres.
- **Vérifie toujours la prononciation** : transcris la voix finie (`prepare.py --words`) et lis la fin. Si le mot n'est pas reconnu (« clone » entendu « Claude »), change la tournure (« commente clone, comme un clone d'appli, … »), régénère et retranscris.
- Pour remplacer seulement la fin d'une voix déjà validée : génère la nouvelle phrase seule, coupe l'ancienne voix juste avant « Et si t'es… » et colle la nouvelle 0,25 s après ; puis contrôle « cri », `prepare.py`, alignement, et recale les mots de la fin sur la transcription brute.
- Les 3 dernières secondes au moins : le mot en très grand et l'illustration de ce que la personne reçoit :
  ```python
  fin, tf = fin_recompense(t, 'MOT')
  b.append(B(t('commente') - .2, 'cream', 'pouce', [comment('MOT', y=.4, type=.3)]))
  b.append(B(tf, 'char', 'pouce', recompense('MOT', [dict(t='Le lien', icon='🔗'), ...], tf, y=.2, sous='le lien, en DM, tout de suite'), flash=True))
  ecrire(..., fin=fin)
  ```
  `y=.2` en terra, `y=.1` en neon (les sous-titres neon sont plus haut). Des noms de carte courts (10 lettres environ).

### Skills, agents, personnes citées
- **Chaque skill ou agent a son identité** : `persona(emo='🦥', name='Ponytail', role='le dev senior paresseux', r=20)` (pastille + emoji + nom + rôle), montrée en grand quand on le présente. Pour une liste (« onze skills, chacun son travail »), une grille de petites identités (`r=6` à `9`).
- **Toujours la photo des personnes citées** (Hormozi, Jobs, Thiel…) au moment où leur nom est dit : `persona(img='gens/hormozi.jpg', name='Alex Hormozi', role='Offres', r=21)`. Recadre la photo sur le visage (carré, 480 px).
- `at` est toujours un temps absolu de la vidéo (`t('mot')`), jamais relatif à la scène.

### Rythme
Très dynamique, comme les vidéos de référence : une nouvelle scène toutes les 1,5 à 2 s, chacune déclenchée par un mot (`t('mot')`). La caméra bouge à chaque scène (zoom, glissé, petite rotation, alternés) et un « whoosh » marque chaque changement. Une scène qui reste plus de 3 s doit recevoir un nouvel élément.

À l'écran :
- au rappel du jour : `big('JOUR N')` et `days(N)` (grille des 21 jours : jours passés cochés, jour en cours qui pulse) ;
- à « Abonne-toi » : `follow(...)`, la carte de profil dont le bouton « S'abonner » se fait toucher ; l'avatar est un badge « IA », jamais le visage de la mascotte, qui est déjà à l'écran ;
- au commentaire : `comment(...)` puis le plan final `recompense(...)` (voir ci-dessus).

## Les vraies images
Montre ce dont on parle avec de vraies images, pas seulement des interfaces dessinées.

**Images envoyées par la personne** (logos, icônes des réseaux) : utilise-les en premier.

**Dépôt GitHub, skill, site d'un outil** : capture-les toi-même avec `scripts/images_web.cjs`.
- `node images_web.cjs page <url> page.png` donne la page en format téléphone, en thème sombre.
- `node images_web.cjs section <url> "Install" install.png 400` donne une section du README : installation, liste des skills.
- `shot(...)` affiche une capture haute qui défile dans un cadre.

**Illustrations** (graphiques, bureau, studio, agenda) :
1. `node images_web.cjs pinterest "<requête>" <nom>` donne une planche numérotée.
2. Regarde la planche et choisis.
3. `node images_web.cjs telecharger <nom> 3,7 <dossier>` télécharge les images choisies.
4. Affiche-les avec `photo(...)`, ou en haut d'une carte avec `card(..., img=...)`, 1 à 3 secondes chacune. Règles complètes : `conseils-premium.md`, « Images et extraits d'illustration ».

Règles :
- pas de visage de tiers : prends des objets, des écrans, des mains ;
- un site qui bloque les robots (par exemple l'aide d'OpenAI) : n'insiste pas, prends l'image envoyée par la personne ;
- une page qui demande un compte (claude.ai, réglages de ChatGPT) : ne te connecte pas, dessine l'interface avec `chat`, `lst` ou `term`.

## Extraits vidéo et animations d'interface

Une illustration animée vaut mieux qu'un texte. Le moteur n'affiche que des images, mais `seq(...)` les enchaîne comme une petite vidéo.

**Extrait vidéo (`seq`).** Découper l'extrait en images, puis les poser avec `seq` :
```
ffmpeg -ss 11.2 -t 1.2 -i demo.mp4 -vf "fps=15,scale=432:768" -q:v 4 proj/vb_halo_%03d.jpg
seq(sorted(fichiers), y=.23, w=.38, fps=15)   # fps plus bas = ralenti ; la dernière image reste affichée
```
- Un extrait qui part de l'écran Claude Code (« /effects … ») et s'ouvre sur le résultat prouve la promesse « une commande ».
- Un seul visage à l'écran à la fois : un extrait par moment, jamais en même temps que la photo de la personne.
- Une maquette 3D rendue image par image passe aussi par `seq`.

**Animations prêtes à l'emploi (`dyn_lib.py`) :**

| Fonction | Ce qu'on voit | Pour illustrer |
|---|---|---|
| `bascules([dict(t='Un seul clip', at=), dict(t='Chat classique', off=True)])` | interrupteurs iOS qui passent au vert | conditions, « oui / non », réglages |
| `checklist([dict(t='Visage trouvé', r='0,4 s', at=)], title='Claude édite ta vidéo')` | liste qui se coche une ligne après l'autre, barre de progression | ce que fait l'IA, étapes |
| `led('ZÉRO\nMONTEUR')` | enseigne à ampoules qui s'allument | phrase choc courte |
| `halo(n=56, sub='EFFETS GRATUITS')` | gros chiffre doré dans un halo, rayons, étincelles | un chiffre clé (sur fond sombre) |
| `murmots('texte…', hl=['Claude'])` | mur de mots qui défile, mots surlignés en rouge | fond d'affiche, mot répété |
| `verre([dict(k='stat', v='197K', l='Vues', dx=-.2, dy=-.08), dict(k='anneau', p=.29), dict(k='barres'), dict(k='courbe', v='+31%')])` | cartes en verre dépoli qui flottent | statistiques, résultats (chiffres d'exemple marqués « Exemple ») |

## Fabriquer
1. **Script** : comme pour toute vidéo non publicitaire (pack `ig-*`, `ig_fr.py hook / beats / human / detect`, voir SKILL.md, étape 2).
2. **Voix** : `voix_studio.py voix.txt --voix-prete captiv_femme_pub`, puis `voix_cri.py`.
3. **Mots minutés** :
   - `prepare.py voix_finale.wav --audio-only --words --out work`.
   - Recale ensuite les mots du script sur ces temps (orthographe du script, pas celle de la transcription).
4. **Config** : un `build.py` par vidéo, qui utilise `scripts/dyn_lib.py`.
   - **Mots** : `mots(...)` lit les mots minutés.
     - `fusions=` recolle « slash clean up » en `/cleanup`.
     - `corr=` corrige l'affichage, par exemple `ChatGPT`.
   - **Repères** : `t('mot', n)` donne le début de la n-ième occurrence d'un mot.
     - `n=-1` donne la dernière occurrence.
     - Les élisions sont ignorées : `t('installer')` trouve « l'installer ».
   - **Scènes** : `B(t, fond, pose, [éléments], flash=True)` crée une scène.
     - Éléments : `big`, `card`, `wipe`, `pill`, `app`, `lst`, `chips`, `stamp`, `chat`, `comment`, `notifs`, `photo`, `shot`, `days`, `follow`.
     - Autres éléments, à passer en `dict(k=...)` : `network`, `dash`, `docs`, `brand`, `chart`, `term`, `counter`, `price`, `repo`.
   - **Réglages communs à tous les éléments** :
     - `at` : apparition ;
     - `until` : disparition sèche ;
     - `out` : sortie en fondu ;
     - `sc` : agrandir ;
     - `x` / `y` : position en fraction de l'écran ;
     - `w` : largeur.
   - **Fin** : `fin_cta(t, 'MOT', notifs=3)` donne la durée et l'heure de la première notification.
   - **Écriture** : `ecrire(...)` écrit le config. `bruitages(cfg, path)` place les bruitages d'après les éléments.
   - Modèle complet : `references/exemple-dynamique.py`.
5. **Rendu** : `bash scripts/dyn_rendu.sh <dossier> <nom>`. Il enchaîne :
   1. son à -14 LUFS, voix allongée jusqu'à la fin, bruitages ;
   2. rendu avec `render.mjs --engine dyn.html` ;
   3. `qa.py --rythme dynamique` ;
   4. planches de revue à 4 images par seconde.

## Revue (avant chaque envoi)
Regarde toutes les planches, puis quelques images en taille réelle.

Points qui ont posé problème et qu'il faut vérifier :
- Aucun texte sur le visage d'une photo ou de la mascotte : un tampon va sur le vêtement, une pastille au-dessus de la tête.
- Les éléments qui ont `sc` ne doivent pas sortir de l'écran : réduis `w` en même temps.
- Une scène ne reste jamais vide plus de 0,5 s : mets un élément dès le début de la scène, puis le suivant avec `at`.
- La fin ne dépasse pas le dernier mot de plus de 1,4 s, sauf le plan de récompense (au moins 3 s, calculé par `fin_recompense`).
- Le mot à commenter est bien entendu dans la transcription, et en MAJUSCULES à l'écran.
- Les identités et photos sont grandes (pastille `r` ≥ 15 quand elle est seule) et aucun sous-titre ne passe dessus.
- Un chiffre inventé pour illustrer (chances, prix) est marqué « Exemple ».
- Les notifications de fin restent neutres (« Nouveau commentaire », « Nouveau message ») : pas de faux témoignage, pas de faux nom de client.
