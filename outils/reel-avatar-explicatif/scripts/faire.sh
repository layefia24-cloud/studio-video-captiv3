#!/usr/bin/env bash
# Tout d'un coup : faire.sh projet.json sortie.mp4 [voix.wav] [nappe|aucune|musique.mp3]
set -euo pipefail; ici=$(cd "$(dirname "$0")" && pwd); tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
node "$ici/rendu.cjs" "$1" --sons "$tmp/s.json"
D=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['duree'])" "$1")
python3 "$ici/sons.py" "$tmp/s.json" --duree "$D" --out "$tmp/a.wav" ${3:+--voix "$3"} --musique "${4:-nappe}"
node "$ici/rendu.cjs" "$1" --audio "$tmp/a.wav" --out "$2"
