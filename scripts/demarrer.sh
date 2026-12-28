#!/usr/bin/env bash
# Démarrage du studio dans un projet claude.ai, offre gratuite ou payante :  bash <studio>/scripts/demarrer.sh
# Installe Chrome, FFmpeg et les outils, regarde ce que le réseau permet, puis dit quel guide suivre.
K=$(cd "$(dirname "$0")/.." && pwd)
bash "$K/scripts/gratuit.sh"
echo "VIDÉO D'ACCUEIL : envoie $K/bienvenue.mp4 à la personne si elle découvre le studio (43 s : styles, effets, bruitages, mascotte, voix)."
if curl -sI -m 8 https://huggingface.co >/dev/null 2>&1; then
  { pip install -q faster-whisper --break-system-packages || pip install -q faster-whisper; } >/dev/null 2>&1
  python3 -c "import faster_whisper" 2>/dev/null && echo "✓ transcription (Whisper)" || echo "✗ transcription (Whisper) : utilise mots_estimes.py"
  echo "MODE COMPLET : lis $K/SKILL.md. La voix IA s'installe seulement si la personne en veut une (SKILL.md, partie 4)."
  echo "Si une commande est coupée ou si l'usage est limité, passe au guide $K/references/compte-gratuit.md."
else
  echo "MODE LÉGER : lis $K/references/compte-gratuit.md. Voix : celle de la personne, clonée, prête ou de Google (partie « La voix » du guide)."
fi
