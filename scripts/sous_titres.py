#!/usr/bin/env python3
"""Sous-titres « surligne » sur une vidéo déjà montée : serif gras blanc (Merriweather 900), contour sombre,
le mot dit dans une boîte arrondie orange. Peut effacer d'abord les anciens sous-titres blancs incrustés.

  python3 sous_titres.py video.mp4 --out video_st.mp4
  python3 sous_titres.py video.mp4 --mots work/words.json --efface --out video_st.mp4
  python3 sous_titres.py video.mp4 --voix voix.wav --corrige corrections.json --out video_st.mp4

--mots      mots minutés [[mot, début, fin], ...] (format de prepare.py / tts.py) ; sinon transcription
            faster-whisper (modèle medium) de la piste son de la vidéo, ou de --voix si donné
--corrige   {"mot entendu": "mot affiché"} pour les noms de marque, les chiffres (« 5000 » → « 5 000 »)
--efface    efface les lettres des anciens sous-titres (blancs, ou grand mot orange) dans la bande --bande
            (y début, y fin ; 1225 1575 par défaut) sans flouter le reste, puis assombrit doucement la bande
--y         hauteur du centre des sous-titres (1400 par défaut sur 1920) ; --taille 64 ; --couleur F0A13D
Lignes : coupées aux points et virgules, puis en morceaux équilibrés de 4 mots au plus (880 px au plus).
Le son de la vidéo est gardé tel quel.
"""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
POLICE = os.path.join(ICI, 'fonts', 'Merriweather-900.ttf')
DK, WH = (18, 16, 15), (255, 255, 255)


def sonde(v):
    o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                                   '-show_entries', 'format=duration', '-of', 'json', v], capture_output=True, text=True, check=True).stdout)
    s = o['streams'][0]; a, b = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(a) / float(b), float(o['format']['duration'])


def transcrire(src):
    from faster_whisper import WhisperModel
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    m = WhisperModel('medium', device='cpu', compute_type='int8')
    seg, _ = m.transcribe(a, language='fr', word_timestamps=True)
    return [[w.word.strip(), w.start, w.end] for s in seg for w in s.words]


def nettoie(raw, corr):
    M = []
    for w, s, e in raw:
        w = w.strip()
        if not w: continue
        if M and (w.startswith("'") or w in ('?', '!', ':', ';')):  # « s 'est », « secret ? »
            M[-1]['w'] += ("" if w.startswith("'") else ' ') + w; M[-1]['e'] = e; continue
        if M and re.fullmatch(r'0{3}[.,]?', w) and re.fullmatch(r'\d{1,3}', M[-1]['w']):  # « 100 000 »
            M[-1]['w'] += ' ' + w; M[-1]['e'] = e; continue
        M.append(dict(w=w, s=float(s), e=float(e)))
    for x in M:
        x['w'] = corr.get(x['w'], x['w'])
        x['w'] = re.sub(r'^(\d{1,3})(\d{3})([.,]?)$', r'\1 \2\3', x['w'])  # 5000 → 5 000
        x['w'] = re.sub(r'(\w)([?!:;])$', '\\1 \\2', x['w'])  # espace avant ? ! : ;
    return M


def lignes(M, police, larg_max):
    out, grp = [], []
    def flush(g):
        if not g: return
        n = math.ceil(len(g) / 4)
        while True:
            q, r = divmod(len(g), n); parts, i0 = [], 0
            for j in range(n):
                k = q + (1 if j < r else 0); parts.append(g[i0:i0 + k]); i0 += k
            parts = [p for p in parts if p]
            if all(police.getlength(' '.join(x['w'] for x in p)) <= larg_max for p in parts) or n > 8: break
            n += 1
        out.extend(parts)
    for w in M:
        if grp and w['s'] - grp[-1]['e'] > 0.8: flush(grp); grp = []
        grp.append(w)
        if re.search(r'[.,?!:;…]$', w['w']): flush(grp); grp = []
    flush(grp)
    L = []
    for k, g in enumerate(out):
        nxt = out[k + 1][0]['s'] - 0.06 if k + 1 < len(out) else 1e9
        L.append(dict(m=g, a=g[0]['s'] - 0.06, b=min(nxt, g[-1]['e'] + 0.5)))
    return L


def dessine(img, mots, actif, cx, cy, f, couleur):
    size = f.size; sp = f.getlength(' '); ws = [f.getlength(m) for m in mots]; tot = sum(ws) + sp * (len(mots) - 1)
    x = cx - tot / 2; asc, desc = f.getmetrics(); top = cy - (asc + desc) / 2; trait = max(3, size // 13)
    d = ImageDraw.Draw(img)
    if actif is not None:
        xa = x + sum(ws[:actif]) + sp * actif; b = f.getbbox(mots[actif])
        d.rounded_rectangle((xa - 10, top + b[1] - 9, xa + ws[actif] + 10, top + b[3] + 11), max(8, size // 6), fill=couleur)
    om = Image.new('L', img.size, 0); do = ImageDraw.Draw(om); xx = x
    for m, w in zip(mots, ws): do.text((xx, top + 4), m, font=f, fill=190, stroke_width=trait, stroke_fill=190); xx += w + sp
    img.paste((0, 0, 0), mask=om.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(img); xx = x
    for m, w in zip(mots, ws): d.text((xx, top), m, font=f, fill=WH, stroke_width=trait, stroke_fill=DK); xx += w + sp


def _lettres(m, hmin, hmax, amin):
    """Composantes qui ressemblent à des lettres alignées sur une même ligne (pas les reflets du décor)."""
    import cv2
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    c = [i for i in range(1, n) if hmin <= st[i, 3] <= hmax and st[i, 4] >= amin and st[i, 2] <= hmax * 1.6]
    if len(c) < 2: return np.zeros(m.shape, np.uint8)
    yc = np.array([st[i, 1] + st[i, 3] / 2 for i in c]); ref = np.median(yc); hs = np.median([st[i, 3] for i in c])
    keep = [i for i, y in zip(c, yc) if abs(y - ref) < 0.6 * hs + 8]
    if len(keep) < 2: return np.zeros(m.shape, np.uint8)
    x0 = min(st[i, 0] for i in keep); x1 = max(st[i, 0] + st[i, 2] for i in keep)
    y0 = min(st[i, 1] for i in keep); y1 = max(st[i, 1] + st[i, 3] for i in keep)
    out = np.isin(lab, keep).astype(np.uint8)
    yy0, yy1, xx0, xx1 = max(0, int(y0 - 4)), int(y1 + 4), max(0, int(x0 - 12)), int(x1 + 12)
    out[yy0:yy1, xx0:xx1] |= m[yy0:yy1, xx0:xx1].astype(np.uint8)  # lettres collées à un fond clair, accents, points
    return out


def efface(a, y0, y1):
    """Efface seulement les lettres de l'ancien sous-titre (ligne blanche, grand mot orange) : l'image autour reste nette."""
    import cv2
    sub = a[y0:y1].astype(np.int16); mx, mn = sub.max(2), sub.min(2); r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    k = a.shape[1] / 1080
    mw = _lettres((mn > 190) & (mx - mn < 50), 18 * k, 95 * k, 40 * k * k)
    mo = _lettres((r > 195) & (g > 115) & (g < 190) & (b < 125) & (r - b > 95), 45 * k, 150 * k, 300 * k * k)
    if mw.sum() + mo.sum() == 0: return a
    el = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(d * k) | 1, int(d * k) | 1))
    mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1] = cv2.dilate(mw * 255, el(11)) | cv2.dilate(mo * 255, el(23))
    out = cv2.inpaint(a, mk, 5, cv2.INPAINT_TELEA)
    w = cv2.GaussianBlur((mk > 0).astype(np.float32), (0, 0), 2)[..., None]; sm = cv2.GaussianBlur(out, (0, 0), 2)
    return (out * (1 - w * 0.6) + sm * (w * 0.6)).astype(np.uint8)


def assombrit(a, yc, h=260, force=0.45):
    y = np.arange(a.shape[0]); w = force * np.exp(-((y - yc) / (h / 2)) ** 2)
    return (a.astype(np.float32) * (1 - w[:, None, None])).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--out', required=True)
    ap.add_argument('--mots'); ap.add_argument('--voix'); ap.add_argument('--corrige')
    ap.add_argument('--efface', action='store_true'); ap.add_argument('--bande', type=int, nargs=2, default=[1225, 1575])
    ap.add_argument('--y', type=int); ap.add_argument('--taille', type=int, default=64)
    ap.add_argument('--couleur', default='F0A13D'); ap.add_argument('--sans-ombre-bande', action='store_true')
    A = ap.parse_args()
    W, H, fps, dur = sonde(A.video)
    k = W / 1080; y = A.y if A.y else int(1400 * H / 1920)
    raw = json.load(open(A.mots, encoding='utf-8')) if A.mots else transcrire(A.voix or A.video)
    if raw and isinstance(raw[0], dict): raw = [[w.get('w') or w.get('word'), w['s'] if 's' in w else w['start'], w['e'] if 'e' in w else w['end']] for w in raw]
    corr = json.load(open(A.corrige, encoding='utf-8')) if A.corrige else {}
    f = ImageFont.truetype(POLICE, int(A.taille * k)); L = lignes(nettoie(raw, corr), f, 880 * k)
    coul = tuple(int(A.couleur.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    for l in L: print(f"{l['a']:6.2f}  " + ' '.join(x['w'] for x in l['m']))
    lit = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', A.video, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    ecr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                            '-i', A.video, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-shortest', A.out], stdin=subprocess.PIPE)
    n, taille = 0, W * H * 3; b0, b1 = [int(v * H / 1920) for v in A.bande]
    while True:
        buf = lit.stdout.read(taille)
        if len(buf) < taille: break
        t = n / fps; a = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        if A.efface: a = efface(a, b0, b1)
        if not A.sans_ombre_bande: a = assombrit(a, y)
        im = Image.fromarray(a)
        for l in L:
            if l['a'] <= t < l['b']:
                act = None
                for j, x in enumerate(l['m']):
                    if t >= x['s'] - 0.04: act = j
                dessine(im, [x['w'] for x in l['m']], act, W / 2, y, f, coul); break
        ecr.stdin.write(im.tobytes()); n += 1
        if n % 300 == 0: print(f'{n} images', flush=True)
    ecr.stdin.close(); ecr.wait(); lit.wait()
    print(f'Sous-titres posés : {A.out} ({n} images). Regarde-la image par image avant de l\'envoyer.')


if __name__ == '__main__':
    main()
