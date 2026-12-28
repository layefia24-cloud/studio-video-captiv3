#!/usr/bin/env python3
"""Ton personnage, à partir d'une ou plusieurs planches de poses faites avec ChatGPT ou Gemini (textes : references/mascotte.md).

  python3 mascotte.py poses planche1.png planche2.png planche3.png --out proj/mascotte
      découpe chaque pose, enlève le fond, met toutes les poses à la même échelle et les nomme dans l'ordre (27 noms ci-dessous).
      --grille 3x3 si le compte n'est pas bon ; --noms a,b,c si les poses ne sont pas dans cet ordre ; --taille 1 garde la taille d'origine de chaque pose.
  python3 mascotte.py bouche planche_bouche.png --pour mains --out proj/mascotte
      3 images de la même pose (bouche fermée, à moitié ouverte, grande ouverte) : le personnage parle en suivant la voix.
Regarde ensuite proj/mascotte/controle.jpg. Aucun modèle à télécharger (numpy, scipy, pillow).
"""
import argparse, glob, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
NOMS = ('bras_croises mains pensive pouce serieuse montre_haut montre_gauche montre_droite salut '
        'surprise joie colere triste rire peur doute stop chut '
        'telephone argent idee coeur bravo applaudit oui non fin').split()

def fond(a):
    """couleur du fond : la plus fréquente sur le bord de l'image"""
    b = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    q = (b // 16).astype(int); k = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]; v = np.bincount(k).argmax()
    return np.median(b[k == v], axis=0)

def detourer(im):
    from scipy import ndimage as nd
    a0 = np.asarray(im.convert('RGBA')).astype(float)
    if (a0[..., 3] < 20).mean() > .15: return a0.astype(np.uint8)            # fond déjà transparent
    a = a0[..., :3]; f = fond(a); d = np.abs(a - f).max(2); vif = f.max() - f.min() > 110    # fond magenta ou vert vif
    lab, n = nd.label(d < (70 if vif else 26)); idx = np.arange(1, n + 1)
    bord = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    if vif and n:                                                              # trous entre un bras et le corps
        t = nd.sum(np.ones_like(d), lab, idx); bord |= {i for i in idx if t[i - 1] > 12}
    dehors = np.isin(lab, list(bord)); p = np.where(dehors, 0., 1.)
    if vif:                                                                    # bord doux, sans reflet de la couleur du fond
        anneau = nd.binary_dilation(dehors, iterations=3) & ~dehors
        p[anneau] = np.clip((d[anneau] - 70) / 90, 0, 1)
        c = f > f.mean(); exces = np.clip(a[..., c].min(2) - a[..., ~c].max(2), 0, None)
        zone = nd.binary_dilation(dehors, iterations=5) & ~dehors
        for i in np.where(c)[0]: a[..., i][zone] -= exces[zone] * .9
    else: p = np.minimum(p, nd.gaussian_filter(nd.binary_erosion(p > .5, iterations=1).astype(float), .8) * 1.15)
    return np.dstack([np.clip(a, 0, 255), np.clip(p, 0, 1) * 255]).astype(np.uint8)

def figures(chemin, grille=None):
    """les personnages de la planche, de gauche à droite puis de haut en bas ; les petits morceaux vont au plus proche"""
    from scipy import ndimage as nd
    o = detourer(Image.open(chemin)); m = nd.binary_opening(o[..., 3] > 90, iterations=1); lab, n = nd.label(m)
    if not n: sys.exit(f'✗ rien trouvé dans {chemin}')
    t = nd.sum(m, lab, range(1, n + 1)); boites = nd.find_objects(lab); gros = [i for i in range(n) if t[i] > t.max() * .3]
    c = lambda i: ((boites[i][0].start + boites[i][0].stop) / 2, (boites[i][1].start + boites[i][1].stop) / 2)
    def ecart(i, j):
        A, B = boites[i], boites[j]
        return np.hypot(*[max(0, B[k].start - A[k].stop, A[k].start - B[k].stop) for k in (0, 1)])
    pere = {i: i for i in gros}                                                # tête et corps à peine séparés : même personnage
    def tete_de(i):
        while pere[i] != i: i = pere[i]
        return i
    if grille:                                                                 # grille imposée : une case = un personnage
        nc, nl = grille; case = {}
        for i in gros: y, x = c(i); case.setdefault((int(y / o.shape[0] * nl), int(x / o.shape[1] * nc)), []).append(i)
        for v in case.values():
            for i in v: pere[i] = v[0]
    else:
        for i in gros:
            for j in gros:
                if i < j and ecart(i, j) < .012 * max(o.shape[:2]): pere[tete_de(j)] = tete_de(i)
    chefs = {}
    for i in gros: chefs.setdefault(tete_de(i), []).append(i)
    for k, v in chefs.items():                                                 # boîte de l'ensemble
        boites[k] = tuple(slice(min(boites[i][q].start for i in v), max(boites[i][q].stop for i in v)) for q in (0, 1))
    groupes = {k: list(v) for k, v in chefs.items()}; dans = set(gros); gros = list(chefs)
    for i in range(n):
        if i in dans or t[i] < t.max() * .0006: continue
        j = min(gros, key=lambda g: ecart(i, g))
        if ecart(i, j) < .12 * o.shape[0]: groupes[j].append(i)
    haut = np.median([boites[i][0].stop - boites[i][0].start for i in gros]); r = []; rang = []
    for i in sorted(gros, key=lambda i: c(i)[0]):                              # lignes : centres proches en hauteur
        if rang and c(i)[0] - np.mean([c(k)[0] for k in rang]) > haut * .5: r.append(rang); rang = []
        rang.append(i)
    r.append(rang); out = []
    for L in r:
        for i in sorted(L, key=lambda i: c(i)[1]):
            g = np.isin(lab, [k + 1 for k in groupes[i]]); B = [boites[k] for k in groupes[i]]
            y0, y1 = max(0, min(b[0].start for b in B) - 4), max(b[0].stop for b in B) + 4; x0, x1 = max(0, min(b[1].start for b in B) - 4), max(b[1].stop for b in B) + 4
            q = o[y0:y1, x0:x1].copy(); q[..., 3] = np.where(nd.binary_dilation(g[y0:y1, x0:x1], iterations=3), q[..., 3], 0); out.append(q)
    return out

def ranger(planches, taille):
    """dans une planche les tailles sont gardées telles quelles ; d'une planche à l'autre on met à la même échelle"""
    med = [float(np.median([f.shape[0] for f in F])) for F in planches]; ref = med[0]; out = []; hs = []
    for F, m in zip(planches, med):
        k = 1 if taille else float(np.clip(ref / m, .4, 2.5))
        for f in F: hs.append(f.shape[0]); im = Image.fromarray(f); out.append(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS))
    H = max(i.height for i in out); g = max(1, 900 / H); r = []
    for im in out:                                                             # même hauteur d'image, bas aligné, buste centré
        al = np.asarray(im)[..., 3] > 90; bas = al[int(im.height * .8):]; cx = np.average(np.arange(im.width), weights=bas.sum(0) + 1e-6)
        L = int(2 * max(cx, im.width - cx)) + 8; t = Image.new('RGBA', (L, H), (0, 0, 0, 0)); t.paste(im, (round(L / 2 - cx), H - im.height))
        r.append(t.resize((round(L * g), round(H * g)), Image.LANCZOS) if g > 1.02 else t)
    return r, min(hs)

def haut(im): ys = np.where((np.asarray(im)[..., 3] > 90).any(1))[0]; return ys[-1] - ys[0] + 1

def taille_ecran(out):
    """les bras levés demandent de la place en haut : on note l'échelle pour que le personnage reste grand à l'écran"""
    r = []
    for f in glob.glob(f'{out}/*.png'):
        al = np.asarray(Image.open(f).convert('RGBA'))[..., 3] > 90; ys = np.where(al.any(1))[0]; r.append((ys[-1] - ys[0]) / al.shape[0])
    json.dump({'scale': round(min(1.22 / float(np.median(r)), 1.9), 3)}, open(f'{out}/mascotte.json', 'w'))

def controle(out):
    taille_ecran(out)
    F = sorted(f for f in glob.glob(f'{out}/*.png')); c = 220; col = 6; o = Image.new('RGB', (col * c, -(-len(F) // col) * (c + 26)), '#2b3350'); d = ImageDraw.Draw(o)
    for i, f in enumerate(F):
        im = Image.open(f).convert('RGBA'); im.thumbnail((c - 10, c - 6)); x, y = i % col * c, i // col * (c + 26)
        o.paste(im, (x + (c - im.width) // 2, y + c - im.height), im); d.text((x + 8, y + c + 6), os.path.basename(f)[:-4], fill='white', font=ImageFont.load_default(15))
    o.save(f'{out}/controle.jpg', quality=88); print(f'Regarde {out}/controle.jpg')

def poses(a):
    F = [figures(p, a.grille and tuple(int(v) for v in a.grille.lower().split('x'))) for p in a.planches]; noms = a.noms.split(',') if a.noms else NOMS + [f'pose_{i}' for i in range(28, 99)]
    R, h = ranger(F, a.taille); os.makedirs(a.out, exist_ok=True)
    for n, im in zip(noms, R): im.save(f'{a.out}/{n.strip()}.png')
    print(f'✓ {len(R)} poses : ' + ', '.join(n.strip() for n in noms[:len(R)]))
    if len(R) % 9: print(f'⚠ {len(R)} poses trouvées : si ce n’est pas le nombre de la planche, relance avec --grille 3x3 (colonnes x lignes)')
    if h < 420: print(f'⚠ poses petites ({h} px de haut) : elles seront un peu floues. Demande 4 poses par planche, ou une image plus grande.')
    controle(a.out)

def bouche(a):
    """on garde le corps de la première image et on ne change que la zone de la bouche : rien ne tremble"""
    from scipy import ndimage as nd
    F = figures(a.planches[0])[:3]
    if len(F) < 3: sys.exit(f'✗ il faut 3 images (bouche fermée, à moitié ouverte, grande ouverte) ; trouvé : {len(F)}')
    R, _ = ranger([F], 1); w = max(i.width for i in R); h = R[0].height; T = []
    for im in R: t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); t.paste(im, ((w - im.width) // 2, 0)); T.append(t)
    gris = lambda im: np.asarray(Image.alpha_composite(Image.new('RGBA', im.size, (128, 128, 128, 255)), im).convert('L')).astype(float)
    G0 = gris(T[0]); A0 = np.asarray(T[0])[..., 3] > 90; ys = np.where(A0.any(1))[0]; y0 = ys[0]; hh = int((ys[-1] - y0) * .55)
    def caler(im):                                                             # petite échelle puis finition : taille et position
        best = (1e18, None)
        for e, S, D in ((6, np.linspace(.94, 1.06, 7), 8), (2, None, 4)):
            if S is None: s0, dx0, dy0 = best[1]; S = [s0 - .01, s0, s0 + .01]; best = (1e18, None)
            else: dx0 = dy0 = 0
            z = lambda q: q[y0:y0 + hh][::e, ::e]; ref = z(G0)
            for s in S:
                p = im.resize((round(w * s), round(h * s)), Image.BICUBIC); t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); t.paste(p, ((w - p.width) // 2, h - p.height)); g = gris(t)
                for dy in range(-D, D + 1):
                    for dx in range(-D, D + 1):
                        X, Y = dx0 + dx * e, dy0 + dy * e; v = np.abs(z(np.roll(g, (Y, X), (0, 1))) - ref); v = np.minimum(v, 60).mean()
                        if v < best[0]: best = (v, (s, X, Y))
        s, X, Y = best[1]; p = im.resize((round(w * s), round(h * s)), Image.LANCZOS); t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); t.paste(p, ((w - p.width) // 2 + X, h - p.height + Y)); return t
    B = [T[0], caler(T[1]), caler(T[2])]; dif = np.abs(gris(B[2]) - G0) * nd.binary_erosion(A0, iterations=max(4, h // 60))
    dif[:y0 + int(hh * .3)] = 0; dif[y0 + hh:] = 0; r = h * .035; f = nd.gaussian_filter(dif, r); cy, cx = np.unravel_index(f.argmax(), f.shape)
    m = f > f.max() * .3; lab, _ = nd.label(m); m = lab == lab[cy, cx]; m = nd.gaussian_filter(nd.binary_dilation(m, iterations=int(r * .5)).astype(float), r * .35)[..., None]
    base = np.asarray(T[0]).astype(float); os.makedirs(a.out, exist_ok=True); pret = []
    for i, im in enumerate(B):
        v = np.asarray(im).astype(float); q = base.copy(); q[..., :3] = base[..., :3] * (1 - m) + v[..., :3] * m
        pret.append(q.clip(0, 255).astype(np.uint8))
    f = f'{a.out}/{a.pour}.png'; autres = [f] if os.path.exists(f) else [x for x in glob.glob(f'{a.out}/*.png') if '__b' not in x]
    k = H = None
    if autres: V = [Image.open(x).convert('RGBA') for x in autres]; k = float(np.median([haut(x) for x in V])) / haut(pret[0]); H = V[0].height   # même taille que les autres poses
    for i, q in enumerate(pret):
        im = Image.fromarray(q)
        if k:
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); t = Image.new('RGBA', (im.width, H), (0, 0, 0, 0)); t.paste(im, (0, H - im.height)); im = t
        im.save(f'{a.out}/{a.pour}' + ('' if i == 0 else f'__b{i}') + '.png')
    print(f'✓ la pose « {a.pour} » parle (3 bouches)'); controle(a.out)

ap = argparse.ArgumentParser(description=__doc__ + '\nNoms : ' + ', '.join(NOMS), formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('action', choices=['poses', 'bouche']); ap.add_argument('planches', nargs='+'); ap.add_argument('--out', default='proj/mascotte')
ap.add_argument('--noms'); ap.add_argument('--grille', help='colonnes x lignes, ex. 3x3'); ap.add_argument('--taille', type=int, default=0); ap.add_argument('--pour', default='mains')
if __name__ == '__main__': a = ap.parse_args(); (poses if a.action == 'poses' else bouche)(a)
