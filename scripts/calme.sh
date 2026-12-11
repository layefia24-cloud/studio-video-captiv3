# Calme les zones « criées » d'une voix IA : bash calme.sh voix_finale.wav
# Baisse un peu la hauteur (×0,9, timbre gardé) des fenêtres signalées par voix_cri.py, jusqu'à ce qu'il n'y en ait plus (6 passes max).
K=$(cd "$(dirname "$0")" && pwd)
for p in 1 2 3 4 5 6; do
  Z=$(python3 "$K/voix_cri.py" "$1" | grep -oE '^ +[0-9.]+ s' | awk '{printf "%.2f-%.2f ", ($1>0.1?$1-0.1:0), $1+1.1}')
  [ -z "$Z" ] && { echo "✓ passe $p"; exit 0; }
  python3 "$K/voix_hauteur.py" "$1" "$1" 0.9 $Z
done; python3 "$K/voix_cri.py" "$1" | tail -3
