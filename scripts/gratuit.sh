#!/usr/bin/env bash
# Installe le studio dans un compte Claude GRATUIT (claude.ai, exécution de code activée). À lancer une fois par conversation :
#   bash <studio>/scripts/gratuit.sh
# Ne passe que par npm, pip et apt, autorisés dans claude.ai. Rien depuis huggingface.co : pas de Whisper,
# mots_estimes.py cale les mots. Voix IA et clonage : voix_libre.py, installé seulement si la personne en veut. Environ 1 min.
cd "$(dirname "$0")" || exit 1
ok(){ echo "✓ $1"; }; ko(){ echo "✗ $1"; }
B=/usr/local/bin; [ -w "$B" ] || { B="$HOME/.local/bin"; mkdir -p "$B"; }
pipi(){ pip install -q "$@" --break-system-packages >/dev/null 2>&1 || pip install -q "$@" >/dev/null 2>&1; }

pipi numpy pillow soundfile imageio-ffmpeg espeakng-loader & P1=$!
( [ -d node_modules/puppeteer-core ] || npm i --silent --no-audit --no-fund >/dev/null 2>&1 ) ; [ -d node_modules/puppeteer-core ] && ok "moteur" || ko "moteur : npm bloqué"

nav(){ for p in "$CHROME_PATH" /usr/bin/google-chrome /usr/bin/chromium /usr/bin/chromium-browser; do [ -n "$p" ] && [ -x "$p" ] && return 0; done
  for d in /opt/pw-browsers "$HOME/.cache/ms-playwright" "$HOME/.cache/puppeteer"; do [ -d "$d" ] && find "$d" -type f \( -name chrome -o -name chrome-headless-shell -o -name headless_shell \) 2>/dev/null | grep -q . && return 0; done; return 1; }
if nav; then ok "navigateur déjà présent"
else npm i --silent --no-audit --no-fund --no-save @sparticuz/chromium >/dev/null 2>&1; [ -d node_modules/@sparticuz/chromium ] && ok "navigateur (livré par npm)" || ko "navigateur : npm bloqué"; fi

wait $P1; python3 -c "import numpy, PIL, soundfile" 2>/dev/null && ok "outils Python" || ko "outils Python : pip bloqué"
python3 -c "import espeakng_loader" 2>/dev/null && ok "sous-titres calés sur la voix (sans Whisper)" || ko "sous-titres : espeakng-loader non installé, les temps seront seulement estimés"
if ! ffmpeg -version >/dev/null 2>&1; then f=$(python3 -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null); [ -n "$f" ] && ln -sf "$f" "$B/ffmpeg"; hash -r; fi
"$B/ffmpeg" -version >/dev/null 2>&1 || ffmpeg -version >/dev/null 2>&1 && ok "ffmpeg" || ko "ffmpeg introuvable"
if ! ffprobe -version >/dev/null 2>&1; then npm i --silent --no-audit --no-fund --no-save @sparticuz/chromium @ffprobe-installer/ffprobe >/dev/null 2>&1
  f=$(ls "$PWD"/node_modules/@ffprobe-installer/linux-*/ffprobe 2>/dev/null | head -1); [ -n "$f" ] && chmod +x "$f" && ln -sf "$f" "$B/ffprobe"; hash -r; fi
"$B/ffprobe" -version >/dev/null 2>&1 || ffprobe -version >/dev/null 2>&1 && ok "ffprobe" || ko "ffprobe introuvable (contrôles de format limités)"

# emojis en couleur (icônes des vidéos)
if ! fc-list 2>/dev/null | grep -qi emoji; then
  (timeout 60 apt-get install -y -qq fonts-noto-color-emoji || { timeout 60 apt-get update -qq; timeout 60 apt-get install -y -qq fonts-noto-color-emoji; }) >/dev/null 2>&1
fi
if ! fc-list 2>/dev/null | grep -qi emoji; then   # sans droits apt : police livrée par npm
  T=$(mktemp -d); (cd "$T" && npm pack --silent @expo-google-fonts/noto-color-emoji >/dev/null 2>&1 && mkdir -p "$HOME/.fonts" \
    && tar xzf ./*.tgz && find . -name '*.ttf' | head -1 | xargs -I{} cp {} "$HOME/.fonts/NotoColorEmoji.ttf"); rm -rf "$T"; fc-cache -f >/dev/null 2>&1
fi
fc-list 2>/dev/null | grep -qi emoji && ok "emojis" || ko "emojis en couleur absents : utilise des images, des logos ou du texte à la place des emojis"
case ":$PATH:" in *":$B:"*) ;; *) echo "→ au début de chaque commande : export PATH=\"$B:\$PATH\"";; esac
echo "Studio prêt (compte gratuit)."
