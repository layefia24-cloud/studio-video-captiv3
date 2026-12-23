#!/usr/bin/env bash
# Installe Earshot (github.com/Leonxlnx/earshot, licence MIT) : un son décrit en mots, fabriqué sur l'ordinateur,
# sans clé ni modèle IA à télécharger. Environ 410 Mo, moins d'une minute. Sans risque à relancer.
#   bash outils/sons/installer.sh
# UI SFX est déjà dans le kit et Openverse est un service en ligne : rien à installer pour eux.
# Attention : « pip install earshot » installe un AUTRE projet du même nom. Passe toujours par ce script.
set -euo pipefail
COMMIT="${EARSHOT_COMMIT:-613c86743cc912c1dbbbf7a8c54ac472184b5b05}"   # v1.0.0, 19/12/2026
DOSSIER="${STUDIO_SONS:-$HOME/.local/share/studio-sons}/earshot"
if [ -x "$DOSSIER/bin/earshot" ] && [ "$(cat "$DOSSIER/.commit" 2>/dev/null)" = "$COMMIT" ]; then
  echo "▸ Earshot est déjà installé."
else
  echo "▸ Installation d'Earshot (environ 410 Mo)…"
  mkdir -p "$(dirname "$DOSSIER")"
  python3 -m venv "$DOSSIER"
  "$DOSSIER/bin/pip" install -q --disable-pip-version-check --no-cache-dir "earshot @ git+https://github.com/Leonxlnx/earshot@$COMMIT"
  echo "$COMMIT" > "$DOSSIER/.commit"
fi
mkdir -p "$HOME/.local/bin"
[ -e "$HOME/.local/bin/earshot" ] && [ ! -L "$HOME/.local/bin/earshot" ] || ln -sfn "$DOSSIER/bin/earshot" "$HOME/.local/bin/earshot"
"$DOSSIER/bin/earshot" --version
echo "✓ Prêt : python3 scripts/sons.py creer \"a cash register\" --out caisse.wav"
