# L'équipe d'agents illustrations

Cinq agents qui travaillent ensemble pour que chaque image ou vidéo d'illustration (Pinterest ou autre) soit **pertinente au mot près, belle et cohérente**, jamais du remplissage.

| Agent | Rôle | Il écrit |
|---|---|---|
| `directeur-artistique` | Découpe le script en moments à illustrer, écrit ce qu'on doit voir, fait travailler les autres, tranche | `illus/brief.json` |
| `chercheur-visuel` | Cherche sur Pinterest (15 à 30 candidats par plan), écarte l'inutilisable, prépare les planches | `illus/<plan>/…`, `planches/` |
| `curateur` | **Regarde** les planches, note avec la charte, choisit la meilleure source et son meilleur passage | `illus/selection.json` |
| `monteur-illustrations` | Découpe au format, harmonise, cale sur les mots de la voix, rend la vidéo | `illus/plans/`, `illus/montage.json` |
| `critique-qualite` | Regarde la vidéo rendue aux moments illustrés et renvoie des corrections précises ou « OK » | sa liste de corrections |

Grille commune : `agents/charte-qualite.md` (refus immédiats, note sur 10, règles de montage).

## Le circuit
```
brief (directeur) → recherche + planches (chercheur) → choix vus à l'œil (curateur)
      ↑  rien ≥ 7/10 : nouvelle recherche (2 tours max)  ↓
                         découpe + pose + rendu (monteur) → revue (critique)
                                  ↑  corrections (2 tours max)  ↓
                                  OK → compte rendu à l'utilisateur, avec les sources
```

## Comment les agents « voient »
- `scripts/planche.py` transforme vidéos et images en **planches** : une image par seconde (ou plus fin), minutage écrit en gros, changements de plan marqués, mesures de netteté et passages exploitables dans `candidats.json`. Les agents les ouvrent avec l'outil de lecture d'image : ils jugent ce qu'ils voient.
- `scripts/pinterest.py` ramène les candidats et leurs sources.
- `scripts/extrait.py` découpe le passage choisi au format final, recadré autour du point choisi par le curateur, et refait des planches de vérification.

## Les installer
- **Claude Code (ordinateur ou session cloud)** : copie le dossier dans le projet, une fois : `mkdir -p .claude/agents && cp <studio>/agents/*.md .claude/agents/` (sans `README.md` ni `charte-qualite.md` s'ils gênent ; ils ne servent qu'à être lus). Ensuite : « utilise le directeur-artistique pour illustrer cette vidéo ».
- **Téléphone ou projet claude.ai (sans sous-agents)** : Claude joue les cinq rôles à la suite, en lisant chaque fichier avant son étape. Le résultat est le même, en un peu plus de temps.

Toutes les commandes s'écrivent avec `<studio>` = le dossier du kit (celui qui contient `SKILL.md`).
