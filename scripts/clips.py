#!/usr/bin/env python3
"""Extraits vidéo pour le moteur : coupe un passage, l'accélère et l'écrit en images (30 i/s).

  python3 clips.py demo.mp4 --de 3 --a 9 --vitesse 1.6 --out clips/ecom
  python3 clips.py liste.json                (plusieurs extraits d'un coup)

liste.json : [{"src": "demo.mp4", "de": 3, "a": 9, "vitesse": 1.6, "out": "clips/ecom", "l": 540}, …]
Résultat : clips/ecom/0001.jpg … + clips/ecom/clip.json {"n", "w", "h", "fps"}.
Dans le config, carte "clip" de la scène ombres : {"kind":"clip","src":"clips/ecom","n":123}
(n est lu tout seul dans clip.json par render.mjs s'il manque ; voir references/ombres.md).
--l : largeur des images (540 par défaut : assez net dans un téléphone ; 1080 pour un plein écran).
--recadre 9:16 : recadre au centre (utile pour une démo horizontale montrée en plein écran vertical).
"""
import argparse, json, os, subprocess, glob, shutil, sys

def ff():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return 'ffmpeg'

def extrait(src, out, de=0.0, a=None, vitesse=1.0, l=540, recadre=None, fps=30):
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, '*.jpg')): os.remove(f)
    vf = []
    if recadre:
        rw, rh = [float(v) for v in recadre.split(':')]
        vf.append(f"crop='min(iw,ih*{rw}/{rh})':'min(ih,iw*{rh}/{rw})'")
    vf += [f'setpts=PTS/{vitesse}', f'fps={fps}', f'scale={l}:-2']
    cmd = [ff(), '-v', 'error', '-y', '-ss', str(de)]
    if a is not None: cmd += ['-t', str(max(0.1, a - de))]
    cmd += ['-i', src, '-vf', ','.join(vf), '-q:v', '3', os.path.join(out, '%04d.jpg')]
    subprocess.run(cmd, check=True)
    ims = sorted(glob.glob(os.path.join(out, '*.jpg')))
    if not ims: sys.exit(f'aucune image pour {src}')
    w, h = map(int, subprocess.run([ff().replace('ffmpeg', 'ffprobe') if shutil.which('ffprobe') else 'ffprobe', '-v', 'error',
        '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', ims[0]],
        capture_output=True, text=True).stdout.strip().split(',')[:2])
    meta = {'n': len(ims), 'w': w, 'h': h, 'fps': fps, 'src': os.path.basename(src), 'de': de, 'a': a, 'vitesse': vitesse}
    json.dump(meta, open(os.path.join(out, 'clip.json'), 'w'))
    print(f'{out} : {len(ims)} images ({len(ims) / fps:.1f} s), {w}x{h}')
    return meta

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('--de', type=float, default=0); ap.add_argument('--a', type=float)
ap.add_argument('--vitesse', type=float, default=1.0); ap.add_argument('--l', type=int, default=540)
ap.add_argument('--recadre'); ap.add_argument('--out')
a = ap.parse_args()
if a.src.endswith('.json'):
    for c in json.load(open(a.src, encoding='utf-8')):
        extrait(c['src'], c['out'], c.get('de', 0), c.get('a'), c.get('vitesse', 1), c.get('l', 540), c.get('recadre'))
else:
    if not a.out: ap.error('--out manquant')
    extrait(a.src, a.out, a.de, a.a, a.vitesse, a.l, a.recadre)
