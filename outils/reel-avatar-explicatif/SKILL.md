---
name: reel-avatar-explicatif
description: Fabrique des reels 9:16 explicatifs « avatar + scène » (personnage en bas qui réagit, scène sombre animée, sous-titres mot à mot avec cadre de sélection, transitions, bruitages, CTA « commente MOT »), dans deux styles mesurés image par image sur 17 références - « néon citron » (accent vert citron, ondes de choc) et « halo bleu ». À utiliser quand l'utilisateur veut une vidéo courte de ce style, une vidéo sans se filmer avec la mascotte, ou veut étudier une nouvelle vidéo de référence pour compléter le look book.
---
# Reel « avatar + scène »

**Choisis le style**, puis lis son look book en entier : c'est la loi.

| Style | Look book | Projet modèle | Contrôle |
|---|---|---|---|
| **Néon citron** (par défaut) | `references/look-book-neon.md` | `exemples/demo_neon.json` | `--controle --look neon` |
| Halo bleu | `references/look-book.md` | `exemples/demo.json` | `--controle` |

On ne mélange pas les deux dans une vidéo. Ensuite, selon le besoin : `references/projet-json.md` (écrire le projet), `references/mascotte.md` (poses), `references/chronologies-neon.md` ou `chronologies.md` (comment les références enchaînent), `references/valeurs.json` (chiffres).

## Règles non négociables
1. On reprend le langage, jamais la marque, l'avatar, les images ou le texte d'un créateur étudié. L'avatar est la mascotte de l'utilisateur s'il en a une (`references/mascotte.md`), sinon le **personnage neutre** du kit.
2. Aucun chiffre, avis, prix ou preuve inventé. Un nombre d'illustration porte « exemple » à l'écran. Un fait sur un produit se vérifie avant d'écrire.
3. Une idée visuelle par mot clé ; un fil rouge visuel ; l'objet du hook revient à la fin.
4. Rien de figé plus de 1,5 s (0,6 s en néon) ; pas de coupe franche entre deux idées.
5. Français simple, tutoiement, phrases courtes ; prix en FCFA.

## Étapes
1. **Brief** : sujet, public, mot du CTA, ce qu'on envoie. Ne demande que ce qui manque vraiment.
2. **Script** (25 à 55 s) : hook ≤ 2,5 s → preuve → étapes comptées → réserve honnête → CTA. Une ligne = un groupe de sous-titres (≤ 5 mots, 7 en néon), `*mot*` = mot encadré, ligne vide = respiration. **Fais valider le script** avant de fabriquer.
3. **Voix** : enregistrement de l'utilisateur, ou voix prête du kit (`../../scripts/tts.py`, étape 1 du § 4 de `../../SKILL.md`).
4. **Calage** : `python3 scripts/caler.py script.txt --voix voix.wav --out phrases.json`. Sans voix, l'option `--voix` se retire : cadence moyenne. Si le script annonce « APPROXIMATIF », vérifie les mots à l'oreille.
5. **Storyboard** : un tableau temps / mot / image / transition / pose / halo, puis `projet.json` à partir du projet modèle du style. Les temps des plans viennent de `phrases.json` : chaque plan commence sur le premier mot de son idée.
6. **Contrôle en images** : `node scripts/rendu.cjs projet.json --images 0.5,2,4 --out apercu`, au moins une image par plan, et **regarde-les** : rien de coupé, rien sous l'avatar, texte lisible, scène remplie.
7. **Rendu** : `scripts/faire.sh projet.json video.mp4 voix.wav` (bruitages, nappe, −14 LUFS compris).
8. **Vérification** : `python3 scripts/etudier.py video.mp4 --controle` (avec `--look neon` pour ce style) sans ✗ ; `--bande` sur chaque transition, regardée ; puis l'écoute par l'utilisateur.

## Étudier une nouvelle référence
`python3 scripts/etudier.py ref.mp4 --out etude` (planches, mesures, bruits), puis `--bande t1,t2…` sur chaque instant de `grands_mouvements`. Regarde toutes les planches, note chaque effet nouveau, mesure-le en images, ajoute-le au look book et aux chronologies du style (ou crée un troisième style), puis au moteur s'il manque.

## Ajouter un effet au moteur
En néon : objets dans `moteur/neon-objets.js`, effets et transitions dans `moteur/neon.js`, carte dans `look-neon.js`. Sinon, objet : une entrée dans `moteur/objets.js` (`{html, maj(el, s)}`). Effet plein écran : `effets()` dans `moteur/scene.js`. Décor : `moteur/decors.js`. Tout doit dépendre seulement du temps `t` (pas d'horloge ni de `Math.random`). Ajoute aussi son bruitage (`sons()`), une carte dans `index.html` et une ligne dans `projet-json.md`.

## Dépendances
Node + Playwright (Chromium), ffmpeg, Python 3 avec `numpy scipy opencv-python-headless` ; `faster-whisper` facultatif. `index.html` est le look book animé : l'ouvrir depuis un petit serveur (`python3 -m http.server`).
