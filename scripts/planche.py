#!/usr/bin/env python3
"""Planches de visionnage : permet à l'agent curateur de VOIR les vidéos et les images candidates.

  python3 planche.py illus/m03 --out illus/m03/planches            # tout un dossier (vidéos + images)
  python3 planche.py illus/m03/abc.mp4 --pas 0.5                   # une vidéo, une image toutes les 0,5 s
  python3 planche.py final.mp4 --pas 1 --out revue                 # revoir une vidéo finale

Produit, dans --out :
  index.jpg            une case par candidat (n° + nom + durée), pour le premier tri
  v_<nom>.jpg          pour chaque vidéo : une image toutes les --pas secondes, minutage écrit en gros
                       (+ « COUPE » et un trait rouge quand un changement de plan arrive) : de quoi choisir le meilleur passage
  images_<k>.jpg       les images, 12 par planche, numérotées
  candidats.json       mesures techniques par candidat : taille, durée, netteté, mouvement,
                       changements de plan et passages exploitables (≥ 1,5 s, nets, sans coupe)
Lis les planches avec l'outil de lecture d'image : c'est ainsi que l'agent regarde le contenu.
"""
import argparse, json, math, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

VID = {'.mp4', '.mov', '.webm', '.m4v', '.mkv'}
IMG = {'.jpg', '.jpeg', '.png', '.webp'}
FD = Path(__file__).parent / 'fonts'


def font(sz):
    for n in ('Poppins-Bold.ttf', 'Poppins-SemiBold.ttf'):
        p = FD / n
        if p.exists(): return ImageFont.truetype(str(p), sz)
    return ImageFont.load_default()


def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                        '-show_entries', 'format=duration', '-of', 'json', str(p)], capture_output=True, text=True)
    j = json.loads(r.stdout or '{}'); s = (j.get('streams') or [{}])[0]
    num, den = (s.get('r_frame_rate') or '30/1').split('/')
    return dict(w=s.get('width', 0), h=s.get('height', 0), duree=float(j.get('format', {}).get('duration', 0) or 0),
                fps=round(float(num) / max(float(den), 1), 2))


def frames(p, fps, w=320):
    """Images régulières (fps donné), petite taille, en mémoire."""
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(p), '-vf', f'fps={fps},scale={w}:-2',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    info = probe(p); h = round(info['h'] * w / max(info['w'], 1) / 2) * 2 if info['w'] else w
    a = np.frombuffer(r.stdout, np.uint8)
    n = a.size // (w * h * 3)
    return a[:n * w * h * 3].reshape(n, h, w, 3) if n else np.zeros((0, h, w, 3), np.uint8)


def nettete(g):
    """Variance du laplacien : plus c'est haut, plus c'est net."""
    g = g.astype(np.float32)
    lap = -4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return float(lap.var())


def analyse_video(p, pas):
    info = probe(p)
    f4 = frames(p, 4, 160)                       # analyse à 4 i/s
    g = f4.astype(np.float32).mean(3) if len(f4) else np.zeros((0, 1, 1))
    sharp = [nettete(x) for x in g]
    diff = [0.0] + [float(np.abs(g[i] - g[i - 1]).mean()) for i in range(1, len(g))]
    hist = [np.histogram(x, 32, (0, 255))[0] / x.size for x in g]
    cuts = [round(i / 4, 2) for i in range(1, len(g)) if 0.5 * np.abs(hist[i] - hist[i - 1]).sum() > 0.35]
    # passages exploitables : entre deux coupes, ≥ 1,5 s, netteté correcte
    bornes = [0.0] + cuts + [info['duree']]; seg = []
    med = float(np.median(sharp)) if sharp else 0
    for a, b in zip(bornes, bornes[1:]):
        if b - a < 1.5: continue
        idx = [i for i in range(len(g)) if a <= i / 4 < b]
        s = float(np.mean([sharp[i] for i in idx])) if idx else 0
        m = float(np.mean([diff[i] for i in idx])) if idx else 0
        seg.append(dict(de=round(a, 2), a=round(b, 2), duree=round(b - a, 2), nettete=round(s, 1), mouvement=round(m, 2),
                        net=s >= 0.6 * med))
    return dict(type='vidéo', **info, nettete=round(med, 1), coupes=cuts, passages=seg)


def planche_video(p, pas, out, num):
    info = probe(p); d = max(info['duree'], 0.1)
    pas = max(pas, d / 48)                       # 48 cases au plus par planche
    fr = frames(p, 1 / pas, 240)
    if not len(fr): return None
    h, w = fr.shape[1:3]; cols = 8 if w < h else 6
    tw = 240; th = round(h * tw / w); rows = math.ceil(len(fr) / cols)
    top = 70; sheet = Image.new('RGB', (cols * tw + (cols + 1) * 6, top + rows * (th + 6) + 6), (18, 18, 20))
    dr = ImageDraw.Draw(sheet); F = font(34); f2 = font(24)
    dr.text((10, 14), f'#{num}  {p.name}  ·  {info["w"]}x{info["h"]}  ·  {d:.1f} s', font=f2, fill=(255, 255, 255))
    an = analyse_video(p, pas); cuts = an['coupes']
    for i, x in enumerate(fr):
        t = i * pas; c, r = i % cols, i // cols
        X, Y = 6 + c * (tw + 6), top + r * (th + 6)
        sheet.paste(Image.fromarray(x).resize((tw, th)), (X, Y))
        coupe = any(t - pas < k <= t for k in cuts)
        lab = f'{t:.1f}s' + (' COUPE' if coupe else '')
        if coupe: dr.rectangle([X - 5, Y, X - 1, Y + th], fill=(232, 40, 40))
        dr.rectangle([X, Y, X + 12 + dr.textlength(lab, font=F), Y + 44], fill=(150, 20, 20) if coupe else (0, 0, 0))
        dr.text((X + 6, Y + 2), lab, font=F, fill=(255, 214, 90))
    o = out / f'v_{p.stem}.jpg'; sheet.save(o, quality=82); return o, an


def vignette(p, tw=300):
    if p.suffix.lower() in VID:
        info = probe(p)
        r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(info['duree'] * 0.3), '-i', str(p), '-frames:v', '1',
                            '-vf', f'scale={tw}:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        from io import BytesIO
        try: return Image.open(BytesIO(r.stdout)).convert('RGB')
        except Exception: return Image.new('RGB', (tw, tw), (40, 40, 40))
    im = ImageOps.exif_transpose(Image.open(p)).convert('RGB'); im.thumbnail((tw, tw * 2)); return im


def grille(items, out_path, titre, tw=300):
    """items = [(numéro, nom, sous-titre, image)] : une planche en grille, numéros en gros."""
    cols = 4; th = round(tw * 16 / 9 * 0.62); rows = math.ceil(len(items) / cols)
    top = 60; sheet = Image.new('RGB', (cols * (tw + 8) + 8, top + rows * (th + 52) + 8), (18, 18, 20))
    dr = ImageDraw.Draw(sheet); F = font(36); f2 = font(20)
    dr.text((10, 14), titre, font=font(26), fill=(255, 255, 255))
    for k, (n, nom, sous, im) in enumerate(items):
        c, r = k % cols, k // cols; X, Y = 8 + c * (tw + 8), top + r * (th + 52)
        im = ImageOps.contain(im, (tw, th)); sheet.paste(im, (X + (tw - im.width) // 2, Y + (th - im.height) // 2))
        dr.rectangle([X, Y, X + 20 + dr.textlength(f'#{n}', font=F), Y + 48], fill=(232, 72, 15))
        dr.text((X + 10, Y + 2), f'#{n}', font=F, fill=(255, 255, 255))
        dr.text((X + 2, Y + th + 4), (nom[:22] + '…') if len(nom) > 23 else nom, font=f2, fill=(220, 220, 220))
        dr.text((X + 2, Y + th + 26), sous, font=f2, fill=(255, 214, 90))
    sheet.save(out_path, quality=82); return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', nargs='+', help='dossier(s) ou fichier(s)')
    ap.add_argument('--out', help='dossier des planches (défaut : <dossier>/planches)')
    ap.add_argument('--pas', type=float, default=1.0, help='une image toutes les N secondes sur les planches vidéo')
    a = ap.parse_args()
    files = []
    for s in a.src:
        s = Path(s)
        files += sorted(x for x in s.iterdir() if x.suffix.lower() in VID | IMG) if s.is_dir() else [s]
    if not files: sys.exit('✗ aucun fichier vidéo ou image')
    base = Path(a.src[0]) if Path(a.src[0]).is_dir() else Path(a.src[0]).parent
    out = Path(a.out) if a.out else base / 'planches'; out.mkdir(parents=True, exist_ok=True)
    res, idx = {}, []
    for n, p in enumerate(files, 1):
        if p.suffix.lower() in VID:
            r = planche_video(p, a.pas, out, n)
            if not r: continue
            o, an = r; res[p.name] = dict(n=n, planche=str(o), **an)
            idx.append((n, p.name, f'vidéo {an["duree"]:.0f} s · {an["w"]}x{an["h"]}', vignette(p)))
        else:
            im = Image.open(p); w, h = im.size
            g = np.asarray(ImageOps.exif_transpose(im).convert('L').resize((320, max(1, round(320 * h / w)))), np.float32)
            res[p.name] = dict(n=n, type='image', w=w, h=h, nettete=round(nettete(g), 1))
            idx.append((n, p.name, f'image {w}x{h}', vignette(p)))
    grille(idx, out / 'index.jpg', f'{len(idx)} candidats · {base}')
    imgs = [x for x in idx if x[2].startswith('image')]
    for k in range(0, len(imgs), 12):
        o = grille(imgs[k:k + 12], out / f'images_{k // 12 + 1}.jpg', f'Images {k + 1}–{min(k + 12, len(imgs))}', tw=360)
        for n, nom, *_ in imgs[k:k + 12]: res[nom]['planche'] = str(o)
    (out / 'candidats.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f'✓ {len(res)} candidats · planches dans {out}/ (index.jpg, v_*.jpg, images_*.jpg) · mesures dans {out}/candidats.json')


if __name__ == '__main__':
    main()
