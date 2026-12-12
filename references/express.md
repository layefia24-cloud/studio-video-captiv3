# Mode express : un sujet ou un rush, une seule question, la vidéo livrée dans tous les formats

Pour les gens pressés : entrepreneurs, créateurs qui publient tous les jours, freelances qui enchaînent les clients.
Le mode complet (brief, 3 hooks à choisir, guide A/B/C par scène, récapitulatif) reste là pour les vidéos qui comptent
(pub payante, lancement, premier client). **La revue finale ne change pas** : l'express gagne du temps sur les
questions, jamais sur la qualité.

## Quand le prendre
- La personne dit « vite », « express », « fais-moi la vidéo », « comme d'habitude », ou envoie juste un sujet ou un rush.
- Un `marque.json` existe déjà (sa marque, ou `clients/<nom>/marque.json` pour un freelance).
- Sinon propose-le : « Je peux la faire en express (je choisis tout, tu valides le texte en une fois) ou sur mesure. »

## 0. La marque, une seule fois
Sans `marque.json`, crée-la en une question (nom, @compte, logo ou couleurs) :
`python3 <studio>/scripts/marque.py nouvelle . --nom "…" --handle @… --logo logo.png` (couleurs tirées du logo),
ou `marque.py client "<nom>"` pour un client (dossier `clients/<nom>/` avec `sources/`, `videos/`, `livraisons/`,
`historique.md`). Puis `marque.py voir marque.json` et complète ce qui manque au fil des vidéos (mot à commenter,
voix, formats). Ensuite, plus jamais ces questions.

## 1. Deviner le type de vidéo (sans demander)
| Ce qu'on reçoit | Vidéo | Moteur |
|---|---|---|
| Un rush face caméra | Face caméra animée, sous-titres de la marque | `coupe.py` puis `engine.html` |
| Un sujet, une idée, une actu, un outil | Sans visage dynamique avec la mascotte | `dyn.html` (skill `videos-educatives-dynamiques`) |
| Des photos de produit, un prix | Produit sans visage (e-commerce) | `dyn.html` (variante e-commerce du skill) |
| Des vidéos de démonstration | Pub rythmée | scène `ombres` |
| Une vidéo longue (live, interview, podcast) | Plusieurs courts | `courts.py` (transcrire, moments, fabriquer) |
| Un tableau de produits (CSV) | Une vidéo par produit | `catalogue.py` (preparer, fabriquer) |
| Une capture d'écran | Tutoriel avec zooms et étapes | `tutoriel.py` |
| Un titre, un .md de diapos ou une ressource | Miniature + couverture, carrousel, fiche en image | `visuels.py` (miniature, carrousel, fiche) |
| Une vidéo finie | La même vidéo dans une autre langue | `traduire.py` (preparer, fabriquer) |
| 5 sujets pour la semaine | 5 dossiers, planning, légendes, livraison | `lot.py` (nouveau, etat, legendes, livrer) |

## 2. La seule question
Écris le script toi-même (3 hooks notés en interne, tu gardes le meilleur ; `ig_fr.py` comme d'habitude), puis
envoie **un seul message** :
- le hook retenu et le script complet (ou, pour un rush, les coupes proposées) ;
- en une ligne : le style, la voix et les formats de livraison pris dans `marque.json` ;
- la question : **« Je lance ? Oui, ou dis-moi ce que tu changes. »**

Pas de guide A/B/C, pas de récapitulatif séparé. Si la personne change quelque chose, corrige et lance sans redemander.

## 3. Les choix par défaut
| Point | Par défaut |
|---|---|
| Durée | 30 à 45 s (sujet court), 60 s au plus (liste, tutoriel) |
| Voix | celle de `marque.json` (sinon `captiv_femme_pub`), vérifiée par `voix_cri.py` |
| Style | `marque.json` → `style` ; dyn : palettes en alternance d'une vidéo à l'autre |
| Couleurs | `marque.py appliquer marque.json <config>` (couleur rendue lisible sur chaque fond) |
| Sous-titres | `marque.json` → `sous_titres` (« surligne » par défaut) |
| Fin | `marque.json` → `cta` ; « commente MOT » seulement si quelque chose est vraiment envoyé |
| Musique | aucune, sauf si `marque.json` → `musique` est vrai |
| Formats | `marque.json` → `formats` (9:16 et 4:5 par défaut) |

## 4. Fabriquer, revoir, livrer
1. Fabrication habituelle (`SKILL.md` § 4), avec la marque appliquée au config.
2. `qa.py`, puis **la revue finale complète** (planches à 4 images par seconde, images en grand, transcription de la fin).
3. `python3 <studio>/scripts/zones_sures.py video.mp4` : aucun texte sous l'interface de Reels, TikTok ou Shorts
   (regarde la planche ; la détection est un repère).
4. `python3 <studio>/scripts/livrer.py video.mp4 --nom <client>_<sujet> --marque marque.json --words work/words.json
   --script voix.txt --legende legende.txt --titre "<hook>" --cta "<appel>" [--config <config> --audio <son>]`
   → `livraisons/<nom>_v1/` : tous les formats, `.srt` et `.vtt`, couverture, légende, `LISEZMOI.txt`.
   Regarde les aperçus de `_revue/` avant d'envoyer. Pour un client : ajoute `--validation <ton numéro WhatsApp>`
   (page où il laisse ses retours minutés).
5. Envoie les fichiers avec, en deux lignes, ce que tu as vérifié. Pour un client, ajoute une ligne à `historique.md`.

## 5. Plusieurs vidéos d'un coup (lot)
« Fais-moi mes 5 vidéos de la semaine » : écris les 5 scripts, envoie-les **dans un seul message** avec une seule
question (« Je lance les 5 ? Change ce que tu veux par numéro. »), puis fabrique-les l'une après l'autre en alternant
les palettes. Chaque vidéo a sa propre revue et son propre dossier de livraison. Termine par un planning
(jour, heure, format, légende) avec le skill `ig-plan`.
