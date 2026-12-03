#!/usr/bin/env python3
"""Personnage détouré pour le moteur : coupe des passages d'une vidéo, retire le fond image par
image et écrit des images transparentes (WebP) que le calque "perso" de motion.js fait bouger.

  python3 perso.py video.mp4 --poses poses.json --out perso
  poses.json : [{"nom": "montre", "de": 21.3, "a": 24.2}, {"nom": "assise", "de": 8.8, "a": 10.5}, …]
  (option par pose : "zone": [x0, y0, x1, y1] en fractions pour ignorer un texte collé au personnage,
   "vitesse": 1.0, "boucle": true)

Résultat : perso/montre/0001.webp … + perso/montre/clip.json {"n","w","h","fps","pieds"}.
Chaque pose est recadrée sur le personnage (même cadre pour toutes ses images, donc pas de saut).
"pieds" vaut true si le personnage est entier (on voit ses pieds) : le calque pose alors une ombre au sol.
Modèle : u2net_human_seg de rembg (pip install rembg ; ~170 Mo téléchargés la première fois).
Marche aussi pour un personnage 3D, une mascotte humaine ou une vraie personne sur fond uni.
"""
import argparse, json, os, subprocess, glob, shutil, sys, tempfile
import numpy as np
from PIL import Image


def ff():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()


def plus_grande_tache(a):
    """garde la plus grande zone opaque (retire les bouts de texte ou d'icône collés par le détourage)"""
    from scipy import ndimage
    m = a > 40
    lab, n = ndimage.label(m)
    if n <= 1: return a
    tailles = ndimage.sum(m, lab, range(1, n + 1))
    garde = np.isin(lab, [i + 1 for i, t in enumerate(tailles) if t >= tailles.max() * .08])
    garde = ndimage.binary_dilation(garde, iterations=3)
    return (a * garde).astype(np.uint8)


def pose(src, p, out, session, l=None):
    from rembg import remove
    nom = p['nom']; d = os.path.join(out, nom); os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(d, '*.webp')): os.remove(f)
    tmp = tempfile.mkdtemp()
    vf = f"setpts=PTS/{p.get('vitesse', 1)},fps=30" + (f',scale={l}:-2' if l else '')
    subprocess.run([ff(), '-nostdin', '-v', 'error', '-y', '-ss', str(p['de']), '-t', str(p['a'] - p['de']), '-i', src,
                    '-vf', vf, '-q:v', '2', os.path.join(tmp, '%04d.jpg')], check=True)
    ims = sorted(glob.glob(os.path.join(tmp, '*.jpg')))
    if not ims: sys.exit(f'aucune image pour {nom}')
    cut = []
    for f in ims:
        im = Image.open(f).convert('RGB'); W, H = im.size
        o = np.array(remove(im, session=session, post_process_mask=True))
        a = o[..., 3]
        if p.get('zone'):
            x0, y0, x1, y1 = p['zone']; z = np.zeros_like(a); z[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1; a = a * z
        o[..., 3] = plus_grande_tache(a); cut.append(o)
    al = np.max([c[..., 3] for c in cut], axis=0) > 40
    ys, xs = np.where(al); H, W = al.shape; mg = 6
    x0, x1, y0, y1 = max(0, xs.min() - mg), min(W, xs.max() + mg), max(0, ys.min() - mg), min(H, ys.max() + mg)
    for i, c in enumerate(cut):
        Image.fromarray(c[y0:y1, x0:x1]).save(os.path.join(d, f'{i + 1:04d}.webp'), quality=92, method=4)
    shutil.rmtree(tmp)
    pieds = y1 < H - 4    # le bas du personnage n'est pas coupé par le cadre de la vidéo
    meta = {'n': len(cut), 'w': int(x1 - x0), 'h': int(y1 - y0), 'fps': 30, 'pieds': bool(pieds),
            'src': os.path.basename(src), 'de': p['de'], 'a': p['a'], 'cadre': [int(x0), int(y0), int(x1), int(y1), W, H]}
    json.dump(meta, open(os.path.join(d, 'clip.json'), 'w'))
    print(f"{d} : {len(cut)} images, {meta['w']}x{meta['h']}{' (entier)' if pieds else ' (coupé en bas)'}")


ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('--poses', required=True); ap.add_argument('--out', default='perso')
ap.add_argument('--l', type=int, help='largeur de travail (par défaut : celle de la vidéo)')
ap.add_argument('--seulement', help='noms de poses à refaire, séparés par des virgules')
a = ap.parse_args()
from rembg import new_session
ses = new_session('u2net_human_seg')
only = set(a.seulement.split(',')) if a.seulement else None
for p in json.load(open(a.poses, encoding='utf-8')):
    if only and p['nom'] not in only: continue
    pose(a.src, p, a.out, ses, a.l)
