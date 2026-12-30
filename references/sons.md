# Vrais bruitages : `sons.py`

Trois sources, toutes utilisables dans une vidéo commerciale. Dans cet ordre :

| Besoin | Source | Commande |
|---|---|---|
| Un clic, une notification, une validation, un écran qui change | **UI SFX**, déjà dans le kit | `sons.py ui` (liste), `sons.py ui success --pack minimal --out ok.mp3` |
| Un bruit de la vraie vie : caisse, porte, clavier, pas, verre, pluie | **Earshot**, à installer une fois : `bash outils/sons/installer.sh` | `sons.py creer "a cash register" --out caisse.wav` (en anglais) |
| Un bruit rare, ou une photo libre de droits | **Openverse**, en ligne | `sons.py openverse "door slam"`, puis `--prendre 2 --out porte.mp3` (`--images` pour une photo) |

## Les poser sur la vidéo
`bruitages.json` accepte trois sortes de sons, chacun ramené à la même force :
```json
[[1.2, "pop"], [2.4, "ui:minimal/success"], [3.8, "caisse.wav", -4]]
```
`python3 <studio>/scripts/sfx.py voix.wav bruitages.json --out son.wav`. Un fichier se cherche à côté du `.json`.
`pop`, `clic`, `whoosh`, `ding` et `choc` sont de vrais enregistrements adoucis (`scripts/sons_doux/`). `sfx.py` trie tout seul : un seul son à la fois, 0,7 s d'écart au moins, le plus important gagne. `tic` ne joue plus : répété, il fait un cliquetis pénible.
**Vidéo sans voix** : les bruitages restent discrets (`--niveau -17`). Ne les remonte jamais au volume d'une voix : ils deviennent agressifs.
`--pack minimal` remplace d'un coup clic, pop, whoosh, ding et tic par ceux d'un pack UI SFX.

Packs discrets sous une voix : `minimal`, `soft`, `mechanical`, `organic`, `studio`. Plus mélodiques, à éviter si on ne veut aucune musique : `arcade`, `dreamy`, `glass`, `zen`.

## Règles
- Un son = une chose visible à l'écran. Pas de son pour chaque mot. Deux à cinq vrais bruits suffisent dans une vidéo courte.
- Le moment fort d'un son peut arriver après son début : Earshot l'écrit (`peak at 2.20 s` pour l'ouverture de la caisse). Pose le son plus tôt d'autant.
- Si `sons.py creer` affiche ⚠, le son demandé n'existe pas : ne le fais pas passer pour le vrai, change les mots ou cherche ailleurs.
- **Openverse** : par défaut, seulement CC0 et domaine public. Avec `--credit`, l'auteur doit être **cité dans la description** ; la ligne à copier est dans `credits_sons.txt`. Openverse ne garantit pas les licences : ouvre la page d'origine affichée avant une pub. Pour une photo où l'on reconnaît une personne ou une marque, la licence ne remplace pas son accord.
- **« Trop de recherches »** : Openverse limite les recherches sans compte, et la limite est partagée entre les sessions en ligne. Réessaie plus tard, ou crée ton propre accès (api.openverse.org) et mets `OPENVERSE_CLIENT_ID` et `OPENVERSE_CLIENT_SECRET` dans les réglages de l'environnement, jamais dans le chat.
