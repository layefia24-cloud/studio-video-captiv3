# Remplace seulement la fin (le CTA) d'une voix off déjà validée, sans régénérer toute la voix.
#   bash fin_voix.sh <dossier> <nouvelle_fin.wav> [coupe_en_s]
# <dossier> contient voix_finale.wav, voix.txt et work/words.json (mots minutés de cette voix).
# <nouvelle_fin.wav> : la nouvelle phrase seule (voix_studio.py), et son texte à côté dans <nouvelle_fin>.txt.
# Sans coupe donnée : juste avant le dernier « Et … » qui mène à « abonné » ou « commente ».
# L'ancienne voix est gardée dans voix_avant_fin.wav ; la nouvelle fin est collée 0,25 s après la coupe.
# Ensuite : voix_cri.py, prepare.py --words, aligne.py, recale_fin.py, puis vérifie la prononciation du mot.
set -eo pipefail
d=$1; c=$2
[ -f "$d/voix_avant_fin.wav" ] || cp "$d/voix_finale.wav" "$d/voix_avant_fin.wav"
cut=${3:-$(python3 - "$d" <<'P'
import json, sys
W = json.load(open(sys.argv[1] + '/work/words.json'))
n = lambda w: w.lower().strip(".,!?:;«» ")
for i in range(len(W) - 1, -1, -1):
    if n(W[i][0]) == 'et' and any(k in ' '.join(n(w[0]) for w in W[i:i + 8]) for k in ('abonn', 'comment')):
        print(round(W[i][1] - .02, 3)); break
P
)}
[ -n "$cut" ] || { echo "début du CTA introuvable : donne la coupe en secondes"; exit 1; }
echo "coupe à $cut s"
sr=$(ffprobe -v error -show_entries stream=sample_rate -of csv=p=0 "$d/voix_avant_fin.wav")
ffmpeg -y -v error -i "$d/voix_avant_fin.wav" -i "$c" -filter_complex "[0]atrim=0:$cut,asetpts=N/SR/TB,aformat=sample_rates=$sr:channel_layouts=mono[a];[1]aformat=sample_rates=$sr:channel_layouts=mono,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,adelay=250[b];[a][b]concat=n=2:v=0:a=1,apad=pad_dur=0.3" "$d/voix_finale.wav"
python3 - "$d" "${c%.wav}.txt" <<'P'
import sys, re
d, ct = sys.argv[1:]; s = open(d + '/voix.txt').read().rstrip(); new = open(ct).read().strip()
i = max(s.rfind('Et si t'), s.rfind('Et commente'))
if i < 0: sys.exit('voix.txt : début du CTA introuvable, corrige le texte à la main')
open(d + '/voix.txt', 'w').write(s[:i] + new + '\n'); print('voix.txt :', (s[:i] + new)[-200:])
P
