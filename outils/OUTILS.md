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

## Ajouté : gemini-api (Google, licence Apache-2.0), installé à la demande
Outil officiel en ligne de commande de l'API Gemini (github.com/google-gemini/gemini-api-cli) : transcription en SRT, analyse d'une vidéo, voix (tts), images, courts plans vidéo, musique. Le kit n'en contient **aucune copie** : `bash outils/gemini-api/installer.sh` l'installe (version fixée v0.6.0) et pose le skill Claude Code `.claude/skills/gemini-api-cli/`. Il faut une **clé API personnelle** créée dans Google AI Studio (appels payants au-delà du quota gratuit). Outil d'appoint : le kit marche sans. Mode d'emploi : `references/gemini-api.md`.

## Ajouté : vrais bruitages (UI SFX, Earshot, Openverse)
Une seule commande pour les trois : `scripts/sons.py`. Mode d'emploi : `references/sons.md`.
- **UI SFX** (Yuki Capital, github.com/romainsimon/uisfx, version dans `sons/uisfx/VERSION`) : 936 sons d'interface, copiés dans `outils/sons/uisfx/` en mp3 (les doublons ogg sont retirés). Code MIT, sons CC0 : usage commercial, rien à citer.
- **Earshot** (Leon Lin, github.com/Leonxlnx/earshot, licence MIT) : fabrique un son décrit en mots, sans clé ni modèle IA. Installé à la demande par `bash outils/sons/installer.sh` (version fixée, environ 410 Mo). Les sons fabriqués appartiennent à celui qui les fabrique, usage commercial compris. Son skill est dans `.claude/skills/earshot/`. Ne fais pas `pip install earshot` : ce nom est pris par un autre projet.
- **Openverse** (WordPress, openverse.org) : moteur de recherche en ligne de sons et d'images libres. Rien à installer, le kit utilise son API officielle.

## Optionnel, non installé : Treg (treg.to)
Service payant en ligne, avec compte : télécharger des vidéos, auditer un compte Instagram, publier sur YouTube, Instagram et TikTok. Il demande une clé personnelle, donc chacun le connecte lui-même (`/studio-setup treg`). Télécharge seulement tes propres vidéos ou celles dont tu as l'accord.

## Ajouté : skills d'Emil Kowalski (licence MIT)
Copie de github.com/emilkowalski/skills (version dans `emil-skills/VERSION`), licence dans `emil-skills/LICENSE`. Ce sont des règles de goût pour les interfaces et le mouvement, écrites par un designer de Vercel et Linear : `apple-design` (matières, profondeur, ombres), `emil-design-eng`, `animate`, `choreograph` (ordre et décalages d'un groupe d'éléments), `review-animations`, `animation-vocabulary`, etc.

Dans le studio, elles servent au **rendu premium à ombres** : scène `ombres` (`scripts/ombres.js`, réglages `references/ombres.md`), qui applique ces règles à la vidéo — ombres en plusieurs couches très transparentes plutôt qu'une bordure, entrées en ease-out, une seule entrée par carte, décalages inégaux, sorties courtes et simultanées, surfaces qui se matérialisent (flou, échelle et opacité ensemble). Pour concevoir une nouvelle carte ou juger une animation, lis le `SKILL.md` du skill concerné dans `outils/emil-skills/skills/`. Sur ordinateur avec Claude Code, on peut aussi les installer tels quels : `npx skills@latest add emilkowalski/skills`.

## Ajouté : face caméra premium et maison 3D
- `facecam-premium/` : la personne parle et le décor change derrière elle (mur de vidéos, dossier, grand mot dans son dos, plans de coupe). Mode d'emploi : `facecam-premium/LISEZMOI.md`. Le modèle de détourage n'est pas fourni (licence GPL-3.0, lien dans le mode d'emploi).
- `maisons-3d/` : d'un plan à la maison meublée, en vidéo ou en visite interactive, et la pub « du terrain vide à la maison ». Mode d'emploi : `maisons-3d/README.md`. Demande Claude Code et Blender.
