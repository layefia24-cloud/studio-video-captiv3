# studio-video-captiv

> Usage réservé aux élèves de la formation STUDIO CAPTIV : voir la [licence](LICENSE.md).

Kit du skill **Studio vidéo CAPTIV** : moteur de rendu et look book pour fabriquer des Reels, TikTok, Shorts et vidéos 16:9 (face caméra ou sans visage), avec voix IA, sous-titres et motion design.

- `SKILL.md` : la méthode de travail et les instructions du skill
- `references/familles.md` : **le menu des styles**, rangés en 7 familles (face caméra, mascotte, sans visage, e-commerce, pub de service, démo d'application, YouTube), avec une planche d'images par famille
- `references/` : le look book en codes (`codes.md`), les styles, les cibles, les exemples de configuration et les vignettes de chaque code
- `outils/reel-avatar-explicatif/` : le look book **Reel avec mascotte** (17 vidéos étudiées image par image, codes R1–R9), avec son moteur, ses bruitages, ses exemples et son agent
- `voix-pretes/` : les voix IA prêtes à l'emploi choisies par STUDIO CAPTIV (`.pt` + échantillon `.mp3`, liste dans `voix.json`, `tts.py --liste-voix`)
- `scripts/` : le moteur (`short.js`, `premium.js`, `motion.js` : motion design explicatif 9:16 et 16:9, `render.mjs`, `engine.html`), `motion_sfx.py` (feuille de sons automatique), `separe_voix.py` (récupère la voix off d’une vidéo), `sous_titres.py` (sous-titres « surligne » Merriweather + mot surligné orange sur une vidéo déjà faite, avec effacement des anciens), `rythme.py` (un changement visible toutes les 0,5 à 1 s, contrôlé avant le rendu ; toutes les vidéos bougent par défaut), les outils Python (`guide.py`, `prepare.py`, `tts.py` : voix IA OmniVoice en français et en wolof) et les polices
- `avatar-scene/` : style « avatar + scène » (code `AS`) : look book animé (`index.html`), règles mesurées sur 5 vidéos, moteur, bruitages, démo, personnage neutre remplaçable par ton avatar
- `outils/` : outils complémentaires (`OUTILS.md`), le pack video-agent-skills et reanimate (licences MIT), et l'installateur de **VoiceStudio** (voix off de qualité, `scripts/voix_studio.py`, mode d'emploi `references/voicestudio.md`)

Installation du moteur : voir la section 3 de `SKILL.md`.
