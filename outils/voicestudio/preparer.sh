#!/usr/bin/env bash
# Prépare VoiceStudio en une commande, seulement quand on veut des voix IA :
# l'installe s'il n'est pas là, le lance s'il ne tourne pas, attend qu'il réponde.
# On peut le relancer sans risque : ce qui est déjà fait n'est pas refait.
#   bash outils/voicestudio/preparer.sh
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
DIR="${VOICESTUDIO_DIR:-$HOME/voicestudio}"
URL="${VOICESTUDIO_URL:-http://127.0.0.1:3900}"
JOURNAL="${VOICESTUDIO_JOURNAL:-$DIR/voicestudio.log}"

repond() { curl -s -m 5 "$URL/health" 2>/dev/null | grep -q '"ok"'; }

if repond; then
  echo "✓ VoiceStudio tourne déjà ($URL)."
  exit 0
fi

if [ ! -x "$DIR/.venv/bin/python" ] || ! "$DIR/.venv/bin/python" -c "import voxcpm" 2>/dev/null; then
  echo "▸ Première fois : installation de VoiceStudio (environ 10 minutes)…"
  bash "$ICI/installer.sh"
fi

echo "▸ Démarrage de VoiceStudio (journal : $JOURNAL)…"
nohup bash "$ICI/demarrer.sh" > "$JOURNAL" 2>&1 &
for i in $(seq 1 90); do
  if repond; then
    echo "✓ VoiceStudio est prêt ($URL)."
    echo "  Voix prêtes : python3 $(dirname "$(dirname "$ICI")")/scripts/voix_studio.py --voix-pretes"
    exit 0
  fi
  sleep 2
done
echo "✗ VoiceStudio ne répond pas après 3 minutes. Fin du journal :"
tail -20 "$JOURNAL"
exit 1
