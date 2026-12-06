# Les pubs d'une formation

But d'une pub : **faire cliquer la bonne personne vers la page**, pas faire des vues. Chaque pub = une cible + une douleur + une preuve + une action.

## La série de lancement (3 à 5 pubs, chacune un angle différent)
| Pub | Angle | Structure (30 à 45 s, 9:16) | Exemple STUDIO CAPTIV |
|---|---|---|---|
| **A · Sortir du lot** | identité / désir | hook contre une croyance → avant/après → ce qu'on apprend → offre | « Sortir du lot » |
| **B · 3 choses** | storytelling éducatif | « 3 choses que j'aurais aimé savoir » : chaque chose = une démo visible → la formation qui les réunit | « 3 choses » |
| **C · Stop** | interruption / douleur | « Arrête de… » → coût caché → la nouvelle façon montrée → offre | « Stop » |
| **D · Démo** | preuve | le résultat d'abord (la plus belle vidéo faite avec la méthode), puis « voilà comment » en 3 étapes accélérées | démo d'appli dans un téléphone |
| **E · Objection** | levée de frein | « Pas d'ordinateur ? Pas de caméra ? Pas le temps ? » → une réponse montrée pour chaque | les 5 bonus contre les 5 excuses |

## Règles
- **Hook en 1 seconde** : image qui intrigue + texte écran 3 à 6 mots + phrase de 12 mots maximum. 3 variantes par pub, notées sur 10 (grille de `<studio>/references/script-captivant.md`), la meilleure proposée en premier.
- **Montrer, pas dire** : chaque promesse a sa démo (vidéos faites avec la méthode, dans des téléphones, accélérées ×1,5 à ×2), jamais d'image générique.
- **Preuves vraies uniquement** : résultats réels des élèves ou de l'utilisateur, avec leur accord. Aucun chiffre inventé.
- **Prix** : prix barré seulement si l'ancien prix est réel (le prix d'après-lancement l'est). Le prix en FCFA est lisible au moins 3 s.
- **Une seule action** à la fin : « Clique sur le lien » ou « Écris FORMATION en commentaire » (seulement si quelqu'un répond vraiment aux commentaires).
- **Voix** : la voix de l'utilisateur (vocal enregistré au téléphone, nettoyé par `audio.py`), sinon une voix prête du studio. Sous-titres toujours (80 % regardent sans le son).
- **Formats** : 9:16 (Reels, TikTok, Stories) ; 4:5 pour le fil Facebook/Instagram si demandé ; les 3 premières secondes et le texte restent dans la zone sûre centrale.

## Fabrication avec le studio (`<studio>` = le kit STUDIO CAPTIV)
1. Script : `<studio>/references/script-captivant.md` + `python3 <studio>/scripts/script_check.py script.txt --duree 40`.
2. Voix : vocal de l'utilisateur ou `<studio>/scripts/tts.py`, puis `prepare.py --audio-only --words`.
3. Scènes : scène `ombres` (cartes, clips plein cadre, téléphones) et `motion` (pub premium, prix barré, clips accélérés dans les téléphones) : `<studio>/references/ombres.md`, `<studio>/references/motion.md` § 5.
4. Illustrations manquantes : l'équipe d'illustrations du studio (`<studio>/agents/README.md`) ; les vidéos de la formation passent toujours avant Pinterest.
5. Rendu, `audio.py`, `qa.py --format 9:16`, planche de vérification, puis envoi.

## Après la mise en ligne
Demande à l'utilisateur, au bout de 3 à 5 jours : coût par clic, taux de clic, ventes par pub. Garde la pub gagnante, refais un nouveau hook pour les 2 autres (le hook explique l'essentiel des écarts).
