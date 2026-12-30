#!/usr/bin/env bash
# Démarrage du studio dans un projet claude.ai, offre gratuite ou payante :  bash <studio>/scripts/demarrer.sh
# Installe Chrome, FFmpeg et les outils, regarde ce que le réseau permet, puis dit quel guide suivre.
K=$(cd "$(dirname "$0")/.." && pwd)
bash "$K/scripts/gratuit.sh"
if curl -sI -m 8 https://huggingface.co >/dev/null 2>&1; then
  { pip install -q faster-whisper --break-system-packages || pip install -q faster-whisper; } >/dev/null 2>&1
  python3 -c "import faster_whisper" 2>/dev/null && echo "✓ transcription (Whisper)" || echo "✗ transcription (Whisper) : utilise mots_estimes.py"
  echo "MODE COMPLET : lis $K/SKILL.md. La voix IA s'installe seulement si la personne en veut une (SKILL.md, partie 4)."
  echo "Si une commande est coupée ou si l'usage est limité, passe au guide $K/references/compte-gratuit.md."
else
  echo "MODE LÉGER : lis $K/references/compte-gratuit.md. Voix : celle de la personne, clonée, prête ou de Google (partie « La voix » du guide)."
fi
echo "STYLES : la personne choisit parmi 18 styles par leur nom. Lis $K/references/catalogue-styles.md ; si elle demande les styles, envoie-lui les images catalogue-styles-1.jpg et catalogue-styles-2.jpg de $K/references."
# la vidéo de bienvenue, prête à être envoyée (dossier de téléchargement de claude.ai s'il existe)
V="$K/bienvenue.mp4"; O=/mnt/user-data/outputs; [ -d "$O" ] && cp "$V" "$O/" 2>/dev/null && V="$O/bienvenue.mp4"
echo "OBLIGATOIRE, dès que l'installation est vérifiée : dis à la personne que tout est installé, et dans la même réponse envoie-lui la vidéo de bienvenue, le fichier $V (1 min : tout ce que le kit sait faire). Sans attendre qu'elle la demande."
