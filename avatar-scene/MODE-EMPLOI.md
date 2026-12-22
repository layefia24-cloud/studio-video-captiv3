# Reel « avatar + scène » (code AS)
Toutes les commandes se lancent depuis `avatar-scene/`. La méthode générale du kit (brief, hooks, validation du script, revue finale) reste celle de `../SKILL.md`.

Lis d'abord `references/look-book.md` en entier : c'est la loi du style. Ensuite, selon le besoin : `references/projet-json.md` (écrire le projet), `references/avatar.md` (poses, mettre son avatar), `references/chronologies.md` (comment les références enchaînent), `references/valeurs.json` (chiffres).

## Règles non négociables
1. On reprend le langage, jamais la marque, l'avatar, les images ou le texte d'un créateur étudié. L'avatar est celui de l'utilisateur, ou le personnage neutre fourni.
2. Aucun chiffre, avis, prix ou preuve inventé. Un nombre d'illustration porte « exemple » à l'écran. Un fait sur un produit se vérifie avant d'écrire.
3. Une idée visuelle par mot clé ; un fil rouge visuel ; l'objet du hook revient à la fin.
4. Rien de figé plus de 1,5 s ; pas de coupe franche entre deux idées.
5. Français simple, tutoiement, phrases courtes ; prix en FCFA.

## Étapes
1. **Brief** : sujet, public, mot du CTA, ce qu'on envoie. Ne demande que ce qui manque vraiment.
2. **Script** (25 à 55 s) : hook ≤ 2,5 s → preuve → étapes comptées → réserve honnête → CTA. Une ligne = un groupe de sous-titres (≤ 5 mots), `*mot*` = mot encadré, ligne vide = respiration. **Fais valider le script** avant de fabriquer.
3. **Voix** : enregistrement de l'utilisateur, ou voix prête du kit (`../scripts/tts.py`, voir `../SKILL.md` § 4).
4. **Calage** : `python3 scripts/caler.py script.txt --voix voix.wav --out phrases.json`. Sans voix, l'option `--voix` se retire : cadence moyenne. Si le script annonce « APPROXIMATIF », vérifie les mots à l'oreille.
5. **Storyboard** : un tableau temps / mot / image / transition / pose / halo, puis `projet.json` à partir de `exemples/demo.json`. Les temps des plans viennent de `phrases.json` : chaque plan commence sur le premier mot de son idée.
6. **Contrôle en images** : `node scripts/rendu.cjs projet.json --images 0.5,2,4 --out apercu`, au moins une image par plan, et **regarde-les** : rien de coupé, rien sous l'avatar, texte lisible, scène remplie.
7. **Rendu** : `scripts/faire.sh projet.json video.mp4 voix.wav` (bruitages, nappe, −14 LUFS compris).
8. **Vérification** : `python3 scripts/etudier.py video.mp4 --controle` sans ✗ ; `--bande` sur chaque transition, regardée ; puis l'écoute par l'utilisateur.

## Étudier une nouvelle référence
`python3 scripts/etudier.py ref.mp4 --out etude` (planches, mesures, bruits), puis `--bande t1,t2…` sur chaque instant de `grands_mouvements`. Regarde toutes les planches, note chaque effet nouveau, mesure-le en images, ajoute-le à `look-book.md` et à `chronologies.md`, puis au moteur s'il manque.

## Ajouter un effet au moteur
Objet : une entrée dans `moteur/objets.js` (`{html, maj(el, s)}`). Effet plein écran : `effets()` dans `moteur/scene.js`. Décor : `moteur/decors.js`. Tout doit dépendre seulement du temps `t` (pas d'horloge ni de `Math.random`). Ajoute aussi son bruitage (`sons()`), une carte dans `index.html` et une ligne dans `projet-json.md`.

## Dépendances
`bash ../scripts/setup.sh --sans-voix` (navigateur, ffmpeg, mots minutés), puis `pip install numpy scipy opencv-python-headless`. `index.html` est le look book animé : à ouvrir depuis un petit serveur (`python3 -m http.server`, puis http://localhost:8000).
