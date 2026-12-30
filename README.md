# studio-video-captiv

> Usage réservé aux élèves de la formation STUDIO CAPTIV : voir la [licence](LICENSE.md).

Kit du skill **Studio vidéo CAPTIV** : moteur de rendu et look book pour fabriquer des Reels, TikTok, Shorts et vidéos 16:9 (face caméra ou sans visage), avec voix IA, sous-titres et motion design.

**[▶ Regarde la vidéo de bienvenue](bienvenue.mp4)** (1 min) : face caméra, objets et personnages, produit, application en 3D, maison, chiffres, métiers, textes animés, passages, bruitages et voix. Faite avec ce kit. Voix : `captiv_femme_posee` (Voice Studio).

- `SKILL.md` : la méthode de travail et les instructions du skill
- `references/catalogue-styles.md` : les 15 styles par leur nom, avec deux images pour choisir
- `references/` : le look book en codes (`codes.md`), les styles, les cibles, les exemples de configuration et les vignettes de chaque code
- `references/mascotte.md` : créer sa propre mascotte avec ChatGPT ou Gemini (27 poses), la découper (`scripts/mascotte.py`), l'animer et la faire parler
- `voix-pretes/` : les voix IA prêtes à l'emploi choisies par STUDIO CAPTIV (`.pt` + échantillon `.mp3`, liste dans `voix.json`, `tts.py --liste-voix`). Leur modèle, OmniVoice, est en CC-BY-NC : pas d'usage commercial. Pour une pub ou un client, prends les voix de `voix-pretes/voicestudio/` (voxcpm2, Apache-2.0)
- `scripts/` : le moteur (`short.js`, `premium.js`, `motion.js` : motion design explicatif 9:16 et 16:9, `render.mjs`, `engine.html`), `motion_sfx.py` (feuille de sons automatique), `sons.py` (vrais bruitages libres de droits : UI SFX, Earshot, Openverse), `separe_voix.py` (récupère la voix off d’une vidéo), `sous_titres.py` (sous-titres « surligne » Merriweather + mot surligné orange sur une vidéo déjà faite, avec effacement des anciens), `rythme.py` (un changement visible toutes les 0,5 à 1 s, contrôlé avant le rendu ; toutes les vidéos bougent par défaut), les outils Python (`guide.py`, `prepare.py`, `tts.py` : voix IA OmniVoice en français et en wolof) et les polices
- `outils/` : outils complémentaires (`OUTILS.md`), le pack video-agent-skills et reanimate (licences MIT), et l'installateur de **VoiceStudio** (voix off de qualité, `scripts/voix_studio.py`, mode d'emploi `references/voicestudio.md`), et l'installateur de **gemini-api** (API Gemini de Google : transcription, analyse, voix, images ; clé personnelle, `references/gemini-api.md`)

Installation du moteur : voir la section 3 de `SKILL.md`.
