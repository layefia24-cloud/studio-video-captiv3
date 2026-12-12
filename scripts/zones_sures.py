#!/usr/bin/env python3
"""Zones sûres : vérifie qu'aucun texte important ne passe sous l'interface de Reels, TikTok ou Shorts
(nom du compte et légende en bas, boutons j'aime / commenter / partager à droite, titre en haut).

  python3 zones_sures.py video.mp4 [--plateformes reels,tiktok,shorts] [--fps 2] [--out zones]
  → zones_planche.jpg (images de la vidéo avec les zones en rouge, à regarder) et la liste des passages
    où du texte probable touche une zone (✗ si un texte reste plus de 0,5 s sous une zone).

Les zones sont des repères prudents mesurés sur les applications en 2026 ; elles changent avec les mises à jour :
en cas de doute, regarde la planche. La détection de texte est un repère (traits fins alignés), pas une
lecture : la mascotte ou une photo peuvent la déclencher. Seuls les formats verticaux (9:16) sont concernés ;
un 4:5 dans le fil n'a presque pas d'interface par-dessus.
"""
import argparse, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import FF

# (x0, y0, x1, y1) en fractions de l'image 9:16
ZONES = {
    'reels': {'haut': (0, 0, 1, .11), 'bas': (0, .79, 1, 1), 'boutons': (.87, .45, 1, .79)},
    'tiktok': {'haut': (0, 0, 1, .08), 'bas': (0, .78, 1, 1), 'boutons': (.86, .38, 1, .78)},
    'shorts': {'haut': (0, 0, 1, .07), 'bas': (0, .80, 1, 1), 'boutons': (.86, .45, 1, .80)},
}
COUL = {'reels': (255, 40, 80), 'tiktok': (40, 220, 255), 'shorts': (255, 200, 0)}


def images(video, fps, w=540):
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                         '-of', 'json', video], capture_output=True, text=True)
    s = json.loads(pr.stdout)['streams'][0]
    h = round(w * s['height'] / s['width'] / 2) * 2
    raw = subprocess.run([FF, '-v', 'error', '-i', video, '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3), (s['width'], s['height'])


def textes(img):
    """boîtes de lignes de texte probables (gradient morphologique + fermeture horizontale)"""
    import cv2
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    grad = cv2.morphologyEx(g, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    _, bw = cv2.threshold(grad, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 1)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw)
    H, W = g.shape
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        # au-dessous de 11 px (sur 540 de large), ce sont des motifs (henné, tissu, écriture minuscule), pas un texte à lire
        if 11 <= h <= H * .06 and w >= max(30, 2.2 * h) and w <= W * .95 and .25 < a / (w * h) < .95:
            out.append((x, y, x + w, y + h))
    return out


def dans(b, z, W, H):
    x0, y0, x1, y1 = z[0] * W, z[1] * H, z[2] * W, z[3] * H
    ix = max(0, min(b[2], x1) - max(b[0], x0)); iy = max(0, min(b[3], y1) - max(b[1], y0))
    return ix * iy / ((b[2] - b[0]) * (b[3] - b[1])) > .5


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--plateformes', default='reels,tiktok,shorts')
    ap.add_argument('--fps', type=float, default=2); ap.add_argument('--out', default=None)
    a = ap.parse_args()
    out = a.out or os.path.splitext(a.video)[0] + '_zones'
    pl = [p.strip() for p in a.plateformes.split(',') if p.strip() in ZONES]
    ims, (VW, VH) = images(a.video, a.fps)
    if abs(VW / VH - 9 / 16) > .02:
        print(f'Format {VW}×{VH} : pas vertical 9:16, aucune interface à éviter (rien à vérifier).')
        return 0
    H, W = ims.shape[1:3]
    from PIL import Image, ImageDraw
    alertes = {}
    for i, im in enumerate(ims):
        bs = textes(im)
        for p in pl:
            for nz, z in ZONES[p].items():
                if any(dans(b, z, W, H) for b in bs):
                    alertes.setdefault((p, nz), []).append(i / a.fps)
    # planche : 12 images réparties, zones dessinées
    idx = np.linspace(0, len(ims) - 1, min(12, len(ims))).astype(int)
    tw, th = 180, 320
    pla = Image.new('RGB', (tw * 6, th * ((len(idx) + 5) // 6)), 'white')
    for k, i in enumerate(idx):
        fr = Image.fromarray(ims[i]).convert('RGBA')
        ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for p in pl:
            for z in ZONES[p].values():
                d.rectangle([z[0] * W, z[1] * H, z[2] * W - 1, z[3] * H - 1], fill=COUL[p] + (40,), outline=COUL[p] + (200,), width=2)
        for b in textes(ims[i]):
            d.rectangle(b, outline=(255, 255, 255, 230), width=1)
        fr = Image.alpha_composite(fr, ov).convert('RGB').resize((tw, th))
        ImageDraw.Draw(fr).text((4, 4), f'{i / a.fps:.1f}s', fill='white')
        pla.paste(fr, ((k % 6) * tw, (k // 6) * th))
    pla.save(out + '_planche.jpg', quality=85)
    bad = 0
    for p in pl:
        for nz in ZONES[p]:
            ts = alertes.get((p, nz), [])
            # passages continus
            runs, cur = [], []
            for t in ts:
                if cur and t - cur[-1] > 1.01 / a.fps:
                    runs.append(cur); cur = []
                cur.append(t)
            if cur:
                runs.append(cur)
            runs = [r for r in runs if r[-1] - r[0] + 1 / a.fps > .5]
            if runs:
                bad += 1
                print(f'✗ {p} · {nz} : texte probable ' + ', '.join(f'{r[0]:.1f}–{r[-1] + 1 / a.fps:.1f} s' for r in runs[:6]))
            else:
                print(f'✓ {p} · {nz}')
    print(f'Planche à regarder : {out}_planche.jpg (rouge Reels, bleu TikTok, jaune Shorts ; cadres blancs = texte détecté)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
