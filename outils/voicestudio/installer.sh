#!/usr/bin/env bash
# Installe VoiceStudio (github.com/debpalash/VoiceStudio, AGPL-3.0) sans interface,
# pour que scripts/voix_studio.py puisse créer des voix off. Linux ou Mac Apple Silicon.
# Sur Windows, ou pour avoir l'interface : installe l'application (voir references/voicestudio.md).
#   bash outils/voicestudio/installer.sh            (dossier : ~/voicestudio)
#   VOICESTUDIO_DIR=/chemin bash outils/voicestudio/installer.sh
set -euo pipefail
VERSION="${VOICESTUDIO_VERSION:-v0.5.9-beta.12}"
DIR="${VOICESTUDIO_DIR:-$HOME/voicestudio}"
ICI="$(cd "$(dirname "$0")" && pwd)"

for outil in git bun uv ffmpeg; do
  command -v "$outil" >/dev/null || { echo "Il manque « $outil ». bun : npm i -g bun · uv : pip install uv · ffmpeg : apt/brew install ffmpeg"; exit 1; }
done

if [ -d "$DIR/.git" ]; then
  echo "▸ VoiceStudio déjà téléchargé dans $DIR (je garde tes voix et réglages)."
else
  echo "▸ Téléchargement de VoiceStudio $VERSION dans $DIR…"
  git clone --depth 1 --branch "$VERSION" https://github.com/debpalash/VoiceStudio.git "$DIR"
fi
cd "$DIR"

echo "▸ Environnement Python de VoiceStudio (PyTorch, plusieurs Go, quelques minutes)…"
bun run setup:api

echo "▸ Moteur VoxCPM2 (licence Apache-2.0 : usage commercial permis, français, voix décrite)…"
uv pip install --python .venv "voxcpm>=2.0.3"

echo
echo "✓ Installé. Démarre-le avec : bash $ICI/demarrer.sh"
echo "  La première voix télécharge le modèle VoxCPM2 (plusieurs Go) depuis Hugging Face."
