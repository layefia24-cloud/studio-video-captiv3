# Repère les écrans à lire (téléphone / conversation avec Claude, tableaux clairs) et calcule un zoom sur leur contenu.
import json, subprocess, sys, numpy as np
from scipy import ndimage as ndi
SW, SH, FPS = 480, 270, 2          # analyse en basse définition, 2 images / s
W, H = 1920, 1080; ZMAX = 2.3


def frames(path):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-vf', f'fps={FPS},scale={SW}:{SH}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, SH, SW, 3)


def analyse(fr):
    g = fr.astype(np.float32) @ np.array([0.299, 0.587, 0.114])
    lab, n = ndi.label(g > 200)
    if n == 0: return None
    areas = ndi.sum(np.ones_like(g), lab, range(1, n + 1)); k = int(np.argmax(areas)) + 1
    if areas[k - 1] < 0.035 * SW * SH: return None
    sl = ndi.find_objects(lab)[k - 1]; y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    bw, bh = x1 - x0, y1 - y0
    if areas[k - 1] / (bw * bh) < 0.55: return None          # pas un panneau plein
    phone = bw / bh < 0.75 and bh > 0.5 * SH
    if bw > 0.92 * SW and bh > 0.85 * SH: return None        # plein écran clair : déjà lisible
    iy0 = y0 + int(bh * (0.1 if phone else 0.03)); iy1 = y1 - int(bh * (0.09 if phone else 0.03))
    ix0 = x0 + int(bw * 0.04); ix1 = x1 - int(bw * 0.04)
    sub = fr[iy0:iy1, ix0:ix1].astype(np.int16); gs = g[iy0:iy1, ix0:ix1]
    sat = sub.max(2) - sub.min(2)
    ink = (gs < 185) | (sat > 70)
    ink = ndi.binary_dilation(ink, iterations=2)
    lab2, n2 = ndi.label(ink)
    if n2 == 0: return dict(panel=(x0, y0, x1, y1), ink=None, phone=phone)
    a2 = ndi.sum(np.ones_like(gs), lab2, range(1, n2 + 1)); keep = np.isin(lab2, np.nonzero(a2 >= 12)[0] + 1)
    ys, xs = np.nonzero(keep)
    if len(ys) == 0: return dict(panel=(x0, y0, x1, y1), ink=None, phone=phone)
    return dict(panel=(x0, y0, x1, y1), ink=(ix0 + xs.min(), iy0 + ys.min(), ix0 + xs.max() + 1, iy0 + ys.max() + 1), phone=phone)


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - ix * iy
    return ix * iy / max(u, 1)


def detect(path, cuts):
    F = frames(path); res = [analyse(f) for f in F]
    groups = []; cur = None
    for i, r in enumerate(res):
        t = i / FPS
        cut = any(abs(t - c) < 0.5 / FPS for c in cuts)
        if r and cur and iou(r['panel'], cur['panel']) > 0.85 and not cut:
            cur['b'] = t + 1 / FPS; cur['inks'].append(r['ink'])
        else:
            if cur: groups.append(cur)
            cur = dict(a=t, b=t + 1 / FPS, panel=r['panel'], phone=r['phone'], inks=[r['ink']]) if r else None
    if cur: groups.append(cur)
    out = []
    sx = W / SW
    def box(inks, t0, t1, phone):
        bx = [min(k[0] for k in inks), min(k[1] for k in inks), max(k[2] for k in inks), max(k[3] for k in inks)]
        bx = [v * sx for v in bx]; m = 34
        bx = [bx[0] - m, bx[1] - m, bx[2] + m, bx[3] + m]
        bw, bh = bx[2] - bx[0], bx[3] - bx[1]
        if bw / bh < 16 / 9: bw = bh * 16 / 9
        else: bh = bw * 9 / 16
        Z = min(ZMAX, W / bw)
        if Z < 1.3: return None
        cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        hw, hh = W / Z / 2, H / Z / 2
        if bx[3] - bx[1] > 2 * hh: cy = bx[3] - hh      # conversation trop haute : on garde les derniers messages
        cx = min(max(cx, hw), W - hw); cy = min(max(cy, hh), H - hh)
        return dict(a=round(t0, 2), b=round(t1, 2), Z=round(float(Z), 3), cx=round(float(cx), 1), cy=round(float(cy), 1), phone=phone)
    for gr in groups:
        if gr['b'] - gr['a'] < 3.0: continue
        P = gr['panel']; ph = P[3] - P[1]
        smp = [(gr['a'] + i / FPS, k) for i, k in enumerate(gr['inks'])]
        if not gr['phone']:
            inks = [k for _, k in smp if k]
            if inks:
                r = box(inks, gr['a'], gr['b'], False)
                if r: out.append(r)
            continue
        # téléphone : un zoom de lecture à chaque nouveau message (le contenu grandit), puis retour à la vue d'ensemble
        ev, prev = [], None
        for t, k in smp:
            if not k or (k[3] - k[1]) < 0.12 * ph: continue
            if prev is None or abs(k[1] - prev[1]) > 0.03 * ph or abs(k[3] - prev[3]) > 0.03 * ph: ev.append(t)
            prev = k
        wins = []
        for t in ev:
            if wins and t < wins[-1][1] and t - wins[-1][0] < 9: wins[-1][1] = min(t + 6.0, wins[-1][0] + 10.0)
            elif not wins or t >= wins[-1][1] + 1.0: wins.append([t, t + 6.0])
        for w0, w1 in wins:
            w1 = min(w1, gr['b']); a0 = max(gr['a'], w0 - 0.4)
            if w1 - a0 < 3.0: continue
            inks = [k for t, k in smp if k and t <= w1 + 0.01 and (k[3] - k[1]) >= 0.12 * ph]
            if not inks: continue
            last = inks[-1]; r = box([last], a0, w1, True)
            if r: out.append(r)
    return out
