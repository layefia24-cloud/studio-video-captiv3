#!/usr/bin/env python3
"""Découpe les illustrations choisies par le curateur, prêtes pour le montage.

  python3 extrait.py illus/selection.json --format 9:16 --out illus/plans

selection.json (écrit par l'agent curateur, voir agents/curateur.md) :
  [{"plan": "s03", "fichier": "illus/s03/abc.mp4", "de": 4.5, "a": 7.0,
    "focus": [0.5, 0.4], "vitesse": 1.0, "zoom": 1.06}, …]
  - de / a      : le meilleur passage, en secondes (vidéo) ; pour une image, "duree" (s) à la place
  - focus       : point à garder au centre quand on recadre (x, y de 0 à 1 ; défaut : centre)
  - vitesse     : 0.8 = un peu ralenti (plus cinématique), 1.25 = plus nerveux (défaut 1)
  - inverse     : true = passage lu à l'envers (une flamme qui s'allume devient une flamme qui s'éteint)
  - zoom        : zoom lent de 1.0 à cette valeur pendant le plan (défaut 1.04 pour une image, 1.0 pour une vidéo)

Sortie : <out>/<plan>.mp4 au format demandé (1080x1920, 1920x1080 ou 1080x1350), 30 i/s, sans son,
bt709, recadré en plein cadre autour du focus, et <out>/planche.jpg pour la vérification par l'agent critique.
"""
import argparse, json, subprocess, sys
from pathlib import Path
FMT = {'9:16': (1080, 1920), '16:9': (1920, 1080), '4:5': (1080, 1350), '1:1': (1080, 1080)}
IMG = {'.jpg', '.jpeg', '.png', '.webp'}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-800:], file=sys.stderr)
    return r.returncode == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('selection'); ap.add_argument('--format', default='9:16', choices=FMT)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    sel = json.loads(Path(a.selection).read_text())
    out = Path(a.out) if a.out else Path(a.selection).parent / 'plans'; out.mkdir(parents=True, exist_ok=True)
    W, H = FMT[a.format]; ok = 0
    for s in sel:
        src = Path(s['fichier']); fx, fy = (s.get('focus') or [0.5, 0.5])
        is_img = src.suffix.lower() in IMG
        d = float(s.get('duree') or 0) if is_img else (float(s['a']) - float(s['de'])) / float(s.get('vitesse', 1) or 1)
        z = float(s.get('zoom', 1.04 if is_img else 1.0)); n = max(1, round(d * 30))
        # recadrage plein cadre autour du focus, sur une image 2x plus grande pour un zoom lent propre
        cover = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase:flags=lanczos,"
                 f"crop={W*2}:{H*2}:'min(max(iw*{fx}-{W},0),iw-{W*2})':'min(max(ih*{fy}-{H},0),ih-{H*2})'")
        zoom = (f",zoompan=z='1+({z}-1)*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={1 if not is_img else n}:s={W}x{H}:fps=30"
                if z != 1.0 else f",scale={W}:{H}:flags=lanczos")
        vf = cover + zoom + ",setsar=1,format=yuv420p"
        o = out / f"{s['plan']}.mp4"
        if is_img:
            cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-loop', '1', '-i', str(src), '-t', f'{d:.3f}', '-vf', vf]
        else:
            sp = float(s.get('vitesse', 1) or 1)
            cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(s['de']), '-to', str(s['a']), '-i', str(src),
                   '-vf', ('reverse,' if s.get('inverse') else '') + f'setpts=PTS/{sp},fps=30,' + vf, '-t', f'{d:.3f}']
        cmd += ['-an', '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', str(o)]
        if run(cmd): ok += 1; print(f'✓ {o.name}  {d:.2f} s  ← {src.name}' + ('' if is_img else f" [{s['de']}–{s['a']} s]"))
        else: print(f'✗ {s["plan"]} : échec')
    subprocess.run([sys.executable, str(Path(__file__).parent / 'planche.py'), str(out), '--out', str(out / 'verif'), '--pas', '0.5'])
    print(f'{ok}/{len(sel)} plans dans {out}/ · planches de vérification dans {out}/verif/')


if __name__ == '__main__':
    main()
