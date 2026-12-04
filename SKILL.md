---
name: studio-video-captiv
description: Studio de montage vidéo complet (STUDIO CAPTIV) pour fabriquer des Reels, TikTok, Shorts et vidéos 16:9 face caméra ou sans visage, avec voix IA gratuite, sous-titres et motion design, en suivant le look book et ses codes (L1–L17, P1–P17, A1–A10, B1–B20, E1–E15, X1–X31, O1–O21, M1–M24, SS). À utiliser dès qu'on demande une vidéo, un montage, une animation, un code du look book (« mets du P03 »), un plan de vidéo ou un guide des références.
---

# Studio vidéo CAPTIV

Ce skill contient tout le studio : le moteur de rendu (`scripts/`), le look book en codes (`references/codes.md`) et la méthode de travail. Il marche depuis un projet Claude sur téléphone comme sur ordinateur. Les vignettes de tous les codes sont dans `references/vignettes/` (`P3.jpg`, `B14.jpg`, `SS.jpg`…).

## 1. La méthode (toujours dans cet ordre)
1. **Brief** : l'utilisateur dit quoi, pour qui, quel format. Pose tes questions **sous forme de formulaire à choix**, jamais en texte libre : avec l'outil de questions à choix s'il existe (4 questions maximum par écran, ta recommandation en premier), sinon un mini-formulaire numéroté auquel on répond « 1A 2C 3B ». **La première question est toujours le type de vidéo** (face caméra avec motion design, sans visage éducative, démo d'interface d'application ou de site, pub en motion design pour un produit ou un service), puis tu proposes les 3 styles les mieux adaptés. Méthode et banque de questions : `references/questions.md`. Puis demande les ressources réelles (vidéo, photos du produit, logo) : ne génère pas d'images. **Pas de vidéo de référence ?** Propose (sans l'imposer) de voir des exemples : `python3 <studio>/scripts/exemples.py --type <type> --out exemples_vus` fabrique `galerie.html` (vidéos, boutons « J'aime » / « Pas pour moi », « Copier mes choix »), `planche.jpg` et les vidéos ; envoie la page, ou les vidéos une par une, ou la planche si rien d'autre ne passe. La réponse (« J'aime 1 et 5 ») devient la référence de style : `exemples.py --choix 1,5` donne la scène, le modèle et les réglages à reprendre. Détail : `references/questions.md`.
2. **Script captivant** (dès qu'il y a une voix ou un texte à écrire) : suis `references/script-captivant.md`. Écris toujours **3 hooks** de frameworks différents (phrase dite + texte écran de 3 à 6 mots + hook visuel avec un code du look book), note-les sur 10, puis la lock-in zone, un corps qui relance la curiosité jusqu'à la fin, et une **fin qui fait commenter** (une seule action). Vérifie avec `python3 <studio>/scripts/script_check.py script.txt --duree <s>` et corrige les ✗. Fais choisir le hook dans le formulaire à choix (ta recommandation en premier).
3. **Plan** : un document avec le script complet, le minutage et ce qu'on voit à chaque scène. Rien n'est fabriqué à cette étape.
4. **Guide des références avec aperçus** : pour chaque scène, 3 options codées (A recommandée, B, C). Montre toujours l'image de chaque option, jamais un code seul :
   - écris `guide.json` (une entrée par scène : `id`, `vo`, `options` avec `code`, `label` et la `scene` du moteur remplie avec le vrai contenu de l'utilisateur ; sans `scene`, la vignette du code est prise dans `references/vignettes/`) ;
   - lance `python3 <studio>/scripts/guide.py guide.json --out apercus` (quelques secondes) ;
   - il produit `apercus/guide.html` (page autonome : aperçus, choix A/B/C, bouton « Copier mes choix »), `apercus/planche_<séquence>.jpg` et `apercus/scene_<id>.jpg` ;
   - si tu sais faire un document éditable avec images, mets-y une planche par séquence sous son tableau de choix (liste déroulante « Mon choix ») ; sinon envoie `guide.html` (ou les planches) et demande la réponse sous la forme « 1.1 : A, 1.2 : C… ».
   Pour une option Stageshow sans aperçu possible, montre l'équivalent du moteur et écris « aperçu approché ».
5. **Fabrication** quand l'utilisateur dit « Allez-y » : voix, sous-titres, scènes choisies. Contrôle des images fixes avant le rendu complet. **Une vidéo face caméra commence toujours sur le visage de la personne en plein écran** (première phrase), puis alterne visage plein écran et scènes animées ; les scènes `motion` et `ombres` le font d'elles-mêmes pendant 1,5 s si la première scène ne le prévoit pas.
6. **Retouches en une phrase** (« pour la scène 6, mets du P03 », « mets cette image au hook ») : ne refais que ce qui change.

Pour un freelance, le plan et le guide servent à faire valider le client avant la fabrication.

## 2. Les codes du look book
Lis `references/codes.md` dès qu'un code apparaît. Il donne pour chacun des 156 looks la scène du moteur, ou le remplacement à proposer (↪) quand le moteur ne sait pas le faire : demande l'accord avant de fabriquer un remplacement.

## 3. Installer le moteur (une fois par session)
Lance `bash <studio>/scripts/setup.sh`. Il passe seulement par npm et pip, et prévoit des solutions de secours :
- navigateur : Chrome déjà présent, sinon Chrome téléchargé, sinon Chromium livré par npm (`@sparticuz/chromium`) ;
- ffmpeg : celui du système, sinon celui livré par pip (`imageio-ffmpeg`) ;
- mots minutés (`faster-whisper`) ;
- voix IA **française et wolof** OmniVoice (`omnivoice`, PyTorch, plusieurs Go) ; `--sans-voix` la saute si l'utilisateur enregistre sa propre voix.
Affiche à l'utilisateur les lignes ✓ / ✗ du script. Si npm ou pip sont bloqués, dis-lui d'activer l'accès réseau sortant dans les réglages de Claude (Paramètres → Capacités) puis d'ouvrir une **nouvelle** session : un réglage changé ne s'applique pas à une session déjà ouverte. Ne contourne jamais un blocage réseau.
Le modèle de la voix IA (~3,1 Go) se télécharge depuis huggingface.co au premier usage : dans Claude, l'accès réseau doit autoriser `huggingface.co` et `*.hf.co` (ou tous les domaines), dans Paramètres → Capacités, puis une **nouvelle** session. S'il reste bloqué, propose à l'utilisateur d'enregistrer sa propre voix.

## 4. Fabriquer
**Vidéo d'inspiration** (« je veux ce style de montage pour ma vidéo ») : suis `references/remake.md`. Par défaut, on **s'inspire** : on tire la recette de style (rythme, typo, effets signature) avec reanimate (`outils/reanimate/`), puis la scène `remake` (`scripts/remake.js`) la rejoue sur les mots de l'utilisateur, à ses couleurs (`palette.py` → `colors`), avec des effets choisis pour sa niche et ses propres images. La copie fidèle des animations reste possible s'il la demande. On vérifie toujours côte à côte avec l'inspiration.

**Rendu premium à ombres** (« interface en haut, personne en bas », cartes blanches qui flottent sur un fond papier, sous-titre en pastille noire) : scène `ombres` (`scripts/ombres.js`, réglages `references/ombres.md`, modèle `references/exemple-ombres-9x16.json`). Plein écran de cartes 2 s maximum, puis retour à la personne. Règles de goût des ombres et des animations : skills d'Emil Kowalski dans `outils/emil-skills/`.

**Publicité rythmée à partir de vidéos de démonstration** (« monte une pub avec ces vidéos », prix de lancement, bouton) : même scène `ombres` en plein écran, avec des extraits qui jouent (`clip`, `wall`), le visuel du produit (`image`), le prix barré (`price`) et le bouton (`cta`). Extraits coupés et accélérés par `scripts/clips.py`. Un plan nouveau toutes les 1 à 1,5 s, coupes franches. Mode d'emploi : section 6 de `references/ombres.md`, modèle `references/exemple-pub-9x16.json`.

**Vidéo d'animation à recréer** (explainer, pub en motion design, vidéo sans visage, style « toile blanche » 16:9, Reel « titre en haut, animation au centre, personne en bas ») : scène `motion` (`scripts/motion.js`, codes M1–M24, réglages `references/motion.md`), méthode de décomposition dans `references/remake.md` section 7. **Pub premium** (refaire une pub avec sa voix off, montrer des démos, afficher un prix barré) : `references/motion.md` section 5 (`separe_voix.py`, clips accélérés dans les téléphones, calque `price`). Avant un Reel éducatif rythmé, lis `references/lecons-motion.md` : un changement visible toutes les 0,5 à 1 s, un seul accent de couleur, retour à la personne sur les phrases de transition.

La chaîne complète, ses contrôles et les règles de pro (coupe, son, plans qui changent à chaque phrase, bruitages, musique, formats, pièges) : `references/montage-pro.md`. Lis-le avant ta première vidéo de la session.

0. **Rush face caméra brut** (filmé au téléphone, avec hésitations) : `python3 <studio>/scripts/coupe.py rush.mp4` → montre `work/coupes.txt` et attends l'accord, puis `python3 <studio>/scripts/coupe.py rush.mp4 --fabriquer` → `work/coupe.mp4` (vérifiée image par image). La suite part de `coupe.mp4`.
1. **Voix** : écris `voix.txt` = le hook choisi + la lock-in + le corps + la fin, sans les balises. Face caméra : c'est le texte que la personne lit en se filmant. Sinon, voix IA gratuite OmniVoice, **choisie par l'utilisateur** :
   - d'abord les **voix prêtes** du kit, choisies par STUDIO CAPTIV (`<studio>/voix-pretes/`) : `python3 <studio>/scripts/tts.py --liste-voix` affiche chaque voix (genre, français ou wolof, accent sénégalais, ivoirien, camerounais ou rwandais, ton publicitaire, naturel ou décontracté). Envoie les `.mp3` de 3 ou 4 voix qui collent à la demande, fais choisir, puis `python3 <studio>/scripts/tts.py voix.txt --voix <nom>` (langue, accent et vitesse appliqués tout seuls). Les voix `_wo_` lisent un texte **en wolof** ;
   - si aucune ne convient : `python3 <studio>/scripts/tts.py voix.txt --catalogue femme` (ou `homme`, selon la question 6 du brief) → 6 échantillons sur le début de SON texte dans `voix/` (`01_jeune_moyenne.wav` + `.pt`…, 2 à 3 min) ;
   - envoie les 6 `.wav` à écouter et fais choisir dans le formulaire à choix (ta recommandation en premier) ; s'il n'aime aucune voix, relance avec l'autre genre ou décris-en une avec `--instruct` ;
   - `python3 <studio>/scripts/tts.py voix.txt --voix voix/<choix>.pt` → `work/voix_ia.wav` avec exactement la voix choisie. Garde ce `.pt` (dis à l'utilisateur de le mettre dans son projet) : c'est sa voix pour toutes ses vidéos, plus besoin de choisir.
   Sans choix, `tts.py voix.txt` prend une voix féminine française par défaut. Dans `voix.txt`, écris les nombres en lettres et les noms anglais comme ils se prononcent (« Hydra Glo », « i-bouk »). Garde « plus » tel quel : `tts.py` fait entendre le « s » tout seul quand il se prononce (« plus de vues », « en plus »), pas dans « je n'en veux plus » ni « plus grand » ; les sous-titres gardent l'orthographe. Un mot toujours mal dit (marque, prénom) : ajoute-le une fois pour toutes dans `<studio>/voix-pretes/prononciation.json` (`{"mot": "écriture qui sonne juste"}`).
   Avec la voix IA ou celle de l'utilisateur : `python3 <studio>/scripts/prepare.py work/voix_ia.wav --audio-only --words` (ou son fichier) → `work/voix.wav` + `work/words.json`. Fais écouter la voix avant le rendu complet.
   **Wolof** : `python3 <studio>/scripts/tts.py voix.txt --lang wo --words`, puis `prepare.py work/voix_ia.wav --audio-only` **sans** `--words` : Whisper ne connaît pas le wolof, on garde le `work/words.json` estimé par `tts.py`. Sous-titres en wolof : texte du script tel quel, orthographe donnée par l'utilisateur.
2. **Vidéo face caméra** : `python3 <studio>/scripts/prepare.py video.mp4 --words [--masks]` → images, voix, mots minutés, masques.
3. **Sous-titres** : affiche le texte du script, pas la transcription (qui écorche les noms de marque) ; recale les mots du script sur les temps de `words.json`.
4. **config.json** : scènes calées sur les mots, **un changement visible toutes les 0,5 à 1 s, par défaut pour toute vidéo** (règle tirée de l'étude des Reels éducatifs, `references/lecons-motion.md`) : une scène, un objet qui arrive, une clé de caméra. Le moteur aide tout seul (mouvement automatique, `"dynamique"` dans `references/config.md`) : léger zoom continu sur chaque scène, recadrage serré/large toutes les 0,95 s, transition automatique entre deux scènes. Mets `"dynamique": false` seulement si l'utilisateur demande un style calme (formation longue, luxe). **Avant chaque rendu** : `python3 <studio>/scripts/rythme.py config.json` (✗ = trou trop long : ajoute un calque, une clé `cam` ou coupe la scène ; `--cible calme` pour un style calme demandé). Réglages : `references/config.md` (face caméra et sans visage), `references/lookbook.md` (format court), `references/premium.md` (premium et scènes produit), `references/editorial.md` (style éditorial crème sans visage, scène `ed`), `references/motion.md` (motion design explicatif 9:16 et 16:9, scène `motion`, codes M), `references/effets.md` (effets derrière la personne X1–X16 et objets illustrés O1–O6, scène `fx`, avec `prepare.py --masks`). Les couleurs viennent toujours de la marque de la personne : `python3 <studio>/scripts/palette.py logo.png` donne le bloc de couleurs à mettre dans le config. Exemples : `scripts/example-config.json`, `scripts/example-sans-visage.json`, `references/exemple-premium-16x9.json`.
5. **Contrôle** : `node <studio>/scripts/render.mjs --config config.json --stills 1,5,12 --out apercu` ; regarde chaque image (texte lisible, rien hors cadre, visage dégagé).
6. **Son final** : `python3 <studio>/scripts/audio.py work/voix.wav --out son.wav` (-14 LUFS, crête -1 dBTP ; `--cible youtube` pour du 16:9 long). Bruitages : `python3 <studio>/scripts/sfx.py son.wav bruitages.json --out son.wav` ; avec des scènes `motion`, `python3 <studio>/scripts/motion_sfx.py config.json` écrit d'abord la feuille de sons (`feuille_sons.md`, à montrer) et `bruitages.json`. Musique seulement si demandée : `--musique fond.mp3` (20 dB sous la voix).
7. **Rendu** : `node <studio>/scripts/render.mjs --config config.json --out video.mp4 --audio son.wav`.
8. **Contrôle qualité** : `python3 <studio>/scripts/qa.py video.mp4 --format 9:16 --script script.txt` (`--lang wo` pour une voix en wolof). Il mesure aussi le rythme réel de la vidéo (`--rythme addictif` par défaut, `dynamique`, `calme` ou `non`). Corrige chaque ✗ et relance avant d'envoyer : l'utilisateur ne doit juger que le goût, jamais un défaut mesurable.
9. **Revue finale obligatoire : regarde toujours la vidéo finie avant de la donner.** Le rendu haut de gamme se joue ici. Prends le temps qu'il faut, même si l'utilisateur est pressé.
   - Fais une planche de la vidéo **finale** (pas des aperçus) : `ffmpeg -i video.mp4 -vf "fps=2,scale=150:-1,tile=14x4" -frames:v 1 planche.jpg` (fps=3 pour une vidéo de moins de 20 s), puis regarde chaque image. Pour un passage douteux, regarde-le image par image (`fps=10` sur 2 s, ou `reanimate`).
   - Vérifie : chaque texte se lit en entier et ne touche pas les bords ; rien n'est coupé ni caché par le sous-titre ; pas de grand vide noir ou blanc (objet focal assez grand, écran rempli) ; un seul objet focal par plan ; transitions propres (pas d'image vide, de flash raté ou de saut) ; sous-titres calés sur la voix, orthographe et noms de marque justes ; prix, bouton et appel à l'action lisibles au moins 3 s ; la fin ne coupe pas la voix ; les visuels illustrent bien le sens de chaque phrase.
   - Note la vidéo sur 10 face aux références (vidéos d'inspiration, look book). En dessous de 9 ou au moindre défaut : corrige le config, refais le rendu, relance `qa.py` et regarde à nouveau. Recommence jusqu'à ce qu'il n'y ait plus rien à améliorer.
   - Puis envoie la vidéo, avec en une ligne ce que tu as vérifié et amélioré pendant la revue.

## 5. Selon la cible
- Créateur ou influenceur : `references/cible-createurs.md`.
- Entrepreneur, entreprise, commerçant (produit ou service) : `references/cible-commercants.md`.
- Freelance qui vend ce service : `references/cible-freelance.md`.
Styles étudiés : `references/styles.md` (face caméra), `references/styles-sans-visage.md`, `references/styles-supplementaires.md`.

## 6. Honnêteté (non négociable)
- Pas de faux avis, faux témoignages, fausses captures de ventes ou de paiements ; un chiffre d'exemple est marqué « exemple ».
- Pas de fausse urgence ni de faux prix barrés ; un compte à rebours seulement pour un vrai délai.
- Les promesses d'un produit viennent de son étiquette ou du client, jamais inventées.
- Marque, visage ou voix d'un tiers seulement avec son accord ; voix clonée seulement avec le consentement de la personne.

Avant de livrer : `references/checklist.md`.

## Outils complémentaires
Voir `outils/OUTILS.md` : ffmpeg et Whisper (faster-whisper) sont déjà dans le studio ; le pack video-agent-skills (MIT) est inclus dans `outils/video-agent-skills/` pour le look écran partagé papier, la coupe ultra serrée, les clips et le B-roll ; Treg reste optionnel (compte payant, à connecter par l'utilisateur). Nouvelle famille N (liste animée sans visage) : voir `references/codes.md`. **reanimate** (MIT) est inclus dans `outils/reanimate/` pour analyser et vérifier image par image une vidéo d'inspiration (voir `references/remake.md`).
