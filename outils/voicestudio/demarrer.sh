#!/usr/bin/env bash
# Démarre VoiceStudio sans interface sur http://127.0.0.1:3900, moteur VoxCPM2.
# Laisse ce terminal ouvert (ou ajoute « & » à la fin), puis :
#   python3 scripts/voix_studio.py --sante
set -euo pipefail
DIR="${VOICESTUDIO_DIR:-$HOME/voicestudio}"
PORT="${OMNIVOICE_PORT:-3900}"
[ -d "$DIR/backend" ] || { echo "VoiceStudio n'est pas installé dans $DIR : lance d'abord installer.sh"; exit 1; }
cd "$DIR"
export OMNIVOICE_PORT="$PORT"
export OMNIVOICE_TTS_BACKEND="${OMNIVOICE_TTS_BACKEND:-voxcpm2}"
echo "▸ VoiceStudio sur http://127.0.0.1:$PORT (moteur $OMNIVOICE_TTS_BACKEND). Ctrl+C pour arrêter."
exec uv run uvicorn main:app --app-dir backend --host 127.0.0.1 --port "$PORT"
