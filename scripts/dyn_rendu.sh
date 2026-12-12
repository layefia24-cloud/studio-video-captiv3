# Rendu d'une vidéo « dynamique » (moteur dyn.html).
#   bash dyn_rendu.sh <dossier> <nom>
# <dossier>/<nom>/ contient voix_finale.wav, work/words.json (mots minutés) et build.py, qui écrit <nom>.json et
# <nom>_sfx.json dans <dossier>/proj/ ; <dossier>/proj/ contient les images citées par le config (mascotte/, photos…).
# Modèle de build.py : references/exemple-dynamique.py ; méthode : references/dynamique.md.
# Sortie : proj/<nom>.mp4, contrôle qa.py, images de revue proj/rv_<nom>/ et planches proj/planche_<nom>_N.jpg.
set -e
K=$(cd "$(dirname "$0")" && pwd); d=$(cd "$1" && pwd); n=$2
cd "$d/$n" && python3 build.py
cd "$d/proj"
python3 "$K/audio.py" "$d/$n/voix_finale.wav" --out voix_$n.wav > /dev/null 2>&1
D=$(python3 -c "import json;print(json.load(open('$n.json'))['duration'])")
# la voix est allongée jusqu'à la fin de la vidéo, sinon les bruitages de la fin (notifications) sont coupés
ffmpeg -loglevel error -y -i voix_$n.wav -af "apad=whole_dur=$D" voix_${n}_p.wav
python3 "$K/sfx.py" voix_${n}_p.wav ${n}_sfx.json --out son_$n.wav > /dev/null 2>&1
node "$K/render.mjs" --engine dyn.html --config $n.json --out $n.mp4 --audio son_$n.wav > log_$n.txt 2>&1
python3 "$K/qa.py" $n.mp4 --format 9:16 --rythme dynamique 2>&1 | grep -E "✗|/12" || true
rm -rf rv_$n; mkdir -p rv_$n
ffmpeg -loglevel error -i $n.mp4 -vf "fps=4,scale=180:320" rv_$n/%04d.jpg
python3 - $n <<'EOF'
import sys, glob
from PIL import Image
n = sys.argv[1]; fs = sorted(glob.glob(f'rv_{n}/*.jpg'))
for p in range(0, len(fs), 24):
    im = Image.new('RGB', (180 * 8, 320 * 3), 'white')
    for i, f in enumerate(fs[p:p + 24]): im.paste(Image.open(f), ((i % 8) * 180, (i // 8) * 320))
    im.save(f'planche_{n}_{p // 24}.jpg', quality=85)
print(len(fs), 'images de revue (4 par seconde) dans', f'planche_{n}_*.jpg')
EOF
# texte sous l'interface des applications ? (repère ; regarder planche zones_<nom>_planche.jpg)
python3 "$K/zones_sures.py" $n.mp4 --out zones_$n | grep -E "✗|Planche" || true
