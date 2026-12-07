# gemini-api : l'API Gemini de Google en ligne de commande

Outil officiel de Google (github.com/google-gemini/gemini-api-cli, **Apache-2.0**, version fixée v0.6.0). Le kit n'en contient pas de copie : `bash outils/gemini-api/installer.sh` l'installe et pose le skill `gemini-api-cli` dans `.claude/skills/` (déjà présent dans ce dépôt).

## Clé API (obligatoire)
Chacun crée **sa propre clé** dans Google AI Studio (aistudio.google.com → Get API key). Claude ne la crée pas et ne la demande jamais dans la discussion :
- sur ordinateur : `export GEMINI_API_KEY=…` ou `gemini-api configure` ;
- dans une session Claude Code dans le cloud : la clé s'ajoute comme secret réseau de l'environnement pour l'hôte `generativelanguage.googleapis.com` (en-tête `x-goog-api-key`), par le formulaire sécurisé que Claude peut ouvrir.
Les appels sont payants au-delà du quota gratuit de Google : regarde la facturation de ton compte.

## Ce qu'il apporte au studio
| Besoin du studio | Commande | Quand l'utiliser |
|---|---|---|
| Sous-titres de secours | `gemini-api transcribe -i voix.wav --format srt --out voix.srt` | Quand Whisper bute sur des noms ou un accent ; le kit garde Whisper par défaut (gratuit, hors ligne, mot par mot). |
| Relecture d'une vidéo finie | `gemini-api analyze video.mp4 "…"` | Deuxième avis sur le rythme, la lisibilité, la compréhension sans le son, en plus de `revue.py` et de l'agent critique. |
| Voix off de secours | `gemini-api tts -f voix.txt --voice Kore --style "…" --language fr-FR --out voix.wav` | Si VoiceStudio n'est pas installé. La voix de marque reste `captiv_femme_pub` (VoiceStudio). Toujours passer `scripts/voix_cri.py` dessus. |
| Image d'illustration | `gemini-api image "…" --out img.png` | Fond, objet, décor. Jamais le visage d'une vraie personne ni le logo d'une autre marque. |
| Plan vidéo généré | `gemini-api video "…"` | Courte illustration (plan de coupe) ; vérifie les droits d'usage commercial dans les conditions de Google. |
| Musique | `gemini-api music "…"` | Seulement si la vidéo prévoit une musique. |

Avant un appel coûteux, ajoute `--dry-run` pour voir la requête sans l'envoyer. Les fichiers envoyés avec `files upload` restent 48 h chez Google : n'envoie pas de vidéo de client sans son accord.

## Ce qui ne change pas
Le rendu, les sous-titres mot par mot, les sons et les contrôles qualité restent ceux du kit (`render.mjs`, `prepare.py`, `sfx.py`, `qa.py`, `revue.py`). gemini-api est un outil d'appoint, pas une dépendance : tout le kit marche sans clé.
