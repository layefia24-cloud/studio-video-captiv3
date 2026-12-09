# gemini-video — faire regarder une vidéo entière par Gemini

Claude ne peut pas regarder une vidéo en continu avec le son. Ce script envoie la vidéo à Gemini,
qui la regarde du début à la fin (images + son) et rend un compte rendu en texte que Claude exploite.

```bash
# compte rendu complet horodaté (plans, texte à l'écran, transcription, musique, rythme, problèmes)
python3 outils/gemini-video/gemini_video.py module_01.mp4

# question précise
python3 outils/gemini-video/gemini_video.py pub_03.mp4 -p "À quel moment l'attention décroche ? Le prix est-il lisible ?"

# montage rapide : plus d'images analysées par seconde ; ou seulement un passage
python3 outils/gemini-video/gemini_video.py pub.mp4 --fps 4
python3 outils/gemini-video/gemini_video.py module.mp4 --debut 2:00 --fin 4:30

# vidéo YouTube publique, réponse en JSON
python3 outils/gemini-video/gemini_video.py "https://www.youtube.com/watch?v=..." --json -p "..."
```

- Clé : `GEMINI_API_KEY` (ou `GOOGLE_API_KEY`). Aucune dépendance.
- Modèles essayés dans l'ordre : gemini-3.8-flash, 3.7-flash, 3.5-flash, flash-latest, 3.5-flash-lite
  (`-m` pour en forcer un). Les modèles Pro demandent l'offre payante.
- La vidéo est supprimée des serveurs Google après l'analyse (`--garder` pour la conserver ; sinon Google l'efface après 48 h).
- Par défaut Gemini échantillonne 1 image/seconde : un texte affiché moins d'une seconde peut lui échapper → `--fps`.
- Limites constatées au test : texte, couleurs et découpage temporel exacts ; en revanche il s'est trompé
  sur la hauteur de deux bips (grave/aigu inversés). Pour mesurer le son (volume, crêtes, silences),
  garder les mesures ffmpeg ; Gemini sert pour le sens (paroles, ambiance, musique, rythme).
