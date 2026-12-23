# Outils complémentaires du studio

## Déjà dans le studio
| Outil | Rôle | Dans le kit |
|---|---|---|
| ffmpeg | Coupes, export, son | Installé à chaque session (scripts/coupe.py, audio.py, qa.py) |
| Whisper | Sous-titres mot par mot, coupe des rushs | Version faster-whisper (même modèle Whisper), installée par pip. whisper.cpp n'est utile que pour le moteur ci-dessous, qui l'installe lui-même |
| Moteur de rendu Chrome | Vidéos et motion design | scripts/engine.html + render.mjs |

## Ajouté : video-agent-skills (Melvyn Malherbe, licence MIT)
Copie du dépôt github.com/Melvynx/video-agent-skills (version dans VERSION), sans les vidéos d'exemple de l'auteur. Licence et copyright conservés dans `video-agent-skills/LICENSE`.

Ce qu'il apporte en plus : le look « écran partagé papier + caméra » (`short-editing`), un découpage ultra serré (pauses > 0,3 s retirées), des scripts de la semaine (`studio-script`), le découpage d'une longue vidéo en shorts (`clips`), une bibliothèque de B-roll (`broll`), l'animation collage façon documentaire (`vox`), l'analyse du style de montage d'une vidéo (`steal`, pour s'inspirer d'un rythme, jamais pour copier une marque ou une personne).

Utilisation : sur ordinateur avec Claude Code, `npx skills add Melvynx/video-agent-skills -a claude-code`, puis `/studio-setup`. Depuis le studio sur téléphone, demande « utilise le skill short-editing des outils complémentaires » : Claude lit `outils/video-agent-skills/skills/<nom>/SKILL.md` et installe son moteur (Node, Chrome, ffmpeg, whisper.cpp) dans la session. Ce moteur est plus lourd que le nôtre : compte quelques minutes d'installation la première fois.

## Ajouté : reanimate (Niaz Morshed, licence MIT)
Copie du skill `skills/reanimate` de github.com/NiazMorshed2007/reanimate (version dans `reanimate/VERSION`), licence dans `reanimate/LICENSE`. Il reproduit une animation à partir d'une vidéo, d'un gif, d'un Lottie ou d'un site : il découpe la référence image par image, écrit la fiche du mouvement, puis compare la copie à l'original jusqu'à ce qu'elles correspondent.

Dans le studio, il sert à refaire une **vidéo d'inspiration** sur la vidéo brute de l'utilisateur : méthode complète dans `references/remake.md`, moteur `scripts/remake.js` (scène `remake`). Il demande Bun (`npm i -g bun`) ; pour une vidéo, seuls `frames.ts`, `sheet.ts` et `compare.ts` servent, sans télécharger Playwright.

Modification locale : `sheet.ts` et `capture.ts` acceptent la variable `REANIMATE_CHROME` (chemin d'un Chrome déjà installé, par exemple celui trouvé par `scripts/setup.sh`), pour fonctionner quand le téléchargement du navigateur de Playwright est bloqué.

## Ajouté : VoiceStudio (Palash Deb, licence AGPL-3.0), installé à la demande
Application libre de voix IA locale : voix décrite en mots, clonage d'une voix autorisée, doublage, transcription. Le kit n'en contient **aucune copie** : `outils/voicestudio/preparer.sh` (une commande, seulement si on veut des voix IA) la télécharge depuis github.com/debpalash/VoiceStudio (version fixée dans `installer.sh`) et la lance sans interface ; 8 voix prêtes et le clonage de sa propre voix sont dans `voix-pretes/voicestudio/`, et `scripts/voix_studio.py` lui envoie le texte de la voix off. Moteur par défaut : **VoxCPM2** (Apache-2.0, usage commercial permis). Le moteur OmniVoice a des poids **non commerciaux** (CC-BY-NC). Mode d'emploi : `references/voicestudio.md`.

## Optionnel, non installé : Treg (treg.to)
Service payant en ligne, avec compte : télécharger des vidéos, auditer un compte Instagram, publier sur YouTube, Instagram et TikTok. Il demande une clé personnelle, donc chacun le connecte lui-même (`/studio-setup treg`). Télécharge seulement tes propres vidéos ou celles dont tu as l'accord.

## Ajouté : skills d'Emil Kowalski (licence MIT)
Copie de github.com/emilkowalski/skills (version dans `emil-skills/VERSION`), licence dans `emil-skills/LICENSE`. Ce sont des règles de goût pour les interfaces et le mouvement, écrites par un designer de Vercel et Linear : `apple-design` (matières, profondeur, ombres), `emil-design-eng`, `animate`, `choreograph` (ordre et décalages d'un groupe d'éléments), `review-animations`, `animation-vocabulary`, etc.

Dans le studio, elles servent au **rendu premium à ombres** : scène `ombres` (`scripts/ombres.js`, réglages `references/ombres.md`), qui applique ces règles à la vidéo — ombres en plusieurs couches très transparentes plutôt qu'une bordure, entrées en ease-out, une seule entrée par carte, décalages inégaux, sorties courtes et simultanées, surfaces qui se matérialisent (flou, échelle et opacité ensemble). Pour concevoir une nouvelle carte ou juger une animation, lis le `SKILL.md` du skill concerné dans `outils/emil-skills/skills/`. Sur ordinateur avec Claude Code, on peut aussi les installer tels quels : `npx skills@latest add emilkowalski/skills`.

## Ajouté : Pinterest (illustrations vidéo et image)
Script `scripts/pinterest.py`, qui s'appuie sur gallery-dl et yt-dlp (licences libres, installés par `setup.sh` ou au premier usage). Il récupère les vidéos et images d'une épingle (lien long ou `pin.it`), d'un tableau ou d'une recherche par mots-clés, convertit les vidéos en .mp4 et écrit `sources.json` (épingle, auteur, titre, site d'origine) à côté des fichiers.

```bash
python3 scripts/pinterest.py --cherche "boutique de sacs" --videos --max 10 --out illus   # vidéos d'une recherche
python3 scripts/pinterest.py https://pin.it/xxxx https://www.pinterest.com/compte/tableau/ --images --out illus
```

Réseau : la session doit joindre `www.pinterest.com`, `pinterest.com`, `fr.pinterest.com`, `pin.it`, `i.pinimg.com` et `v1.pinimg.com` (à ajouter aux hôtes autorisés de l'environnement).

Droits : ces contenus appartiennent à leurs créateurs. Sers-t'en comme illustration de travail, maquette ou inspiration ; pour une vidéo publiée ou vendue à un client, garde la source (`sources.json`) et préfère les contenus dont l'auteur est d'accord ou qui ont une licence claire.

## Ajouté : voir et découper les illustrations (pour l'équipe d'agents)
- `scripts/planche.py` : transforme un dossier de vidéos et d'images en planches lisibles par Claude (`index.jpg`, une planche par vidéo avec une image par seconde, minutage, changements de plan marqués en rouge) et `candidats.json` (netteté, mouvement, passages exploitables).
  ```bash
  python3 scripts/planche.py illus/s03 --pas 1                 # planches du plan s03
  python3 scripts/planche.py clip.mp4 --pas 0.25 --out zoom    # regarder une seconde de près
  ```
- `scripts/extrait.py` : découpe les passages choisis (`selection.json` : fichier, de, a, focus, vitesse, zoom) au format final, recadrés autour du point choisi, puis refait des planches de vérification.
  ```bash
  python3 scripts/extrait.py illus/selection.json --format 9:16 --out illus/plans
  ```
Le mode d'emploi complet (rôles, fichiers échangés, charte qualité) est dans `agents/README.md`.
