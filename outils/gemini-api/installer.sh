#!/usr/bin/env bash
# Installe gemini-api (github.com/google-gemini/gemini-api-cli, licence Apache-2.0),
# l'outil en ligne de commande de l'API Gemini de Google, et son skill pour Claude Code.
#   bash outils/gemini-api/installer.sh              (version fixée ci-dessous)
#   GEMINI_VERSION=latest bash outils/gemini-api/installer.sh
# Sans risque à relancer. Il faut ensuite une clé API créée par toi dans Google AI Studio
# (aistudio.google.com) : export GEMINI_API_KEY=... ou « gemini-api configure ».
set -euo pipefail
VERSION="${GEMINI_VERSION:-v0.6.0}"
RACINE="$(cd "$(dirname "$0")/../.." && pwd)"

if command -v gemini-api >/dev/null && [ "$VERSION" != latest ] && gemini-api --version 2>/dev/null | grep -q "${VERSION#v}"; then
  echo "▸ gemini-api ${VERSION} déjà installé."
elif command -v go >/dev/null; then
  echo "▸ Compilation de gemini-api ${VERSION} avec Go…"
  [ "$VERSION" = latest ] && V=latest || V="$VERSION"
  GOBIN="${GOBIN:-$HOME/.local/bin}" go install "github.com/google-gemini/gemini-api-cli/cmd/gemini-api@${V}"
  export PATH="${GOBIN:-$HOME/.local/bin}:$PATH"
else
  echo "▸ Téléchargement du binaire officiel gemini-api ${VERSION}…"
  curl -fsSL https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.sh | GEMINI_VERSION="$VERSION" bash
fi

command -v gemini-api >/dev/null || { echo "gemini-api n'est pas dans le PATH (ajoute ~/.local/bin ou /usr/local/bin)."; exit 1; }
echo "▸ Skill gemini-api-cli pour Claude Code dans $RACINE/.claude/skills/"
(cd "$RACINE" && gemini-api install-skill --agent claude-code >/dev/null)
gemini-api --version || true
if [ -z "${GEMINI_API_KEY:-}" ]; then
  echo "⚠ Pas encore de clé : crée-la toi-même sur aistudio.google.com (API key), puis export GEMINI_API_KEY=… ou gemini-api configure."
fi
echo "✓ Prêt. Mode d'emploi : references/gemini-api.md"
