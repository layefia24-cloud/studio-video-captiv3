#!/usr/bin/env python3
"""Étudie une vidéo du même style, ou contrôle un rendu contre les références (5 vidéos « captiv », 12 vidéos « neon »).
  python3 etudier.py video.mp4 --out dossier           planche 2 i/s, mesures.json, sons.json, résumé
  python3 etudier.py video.mp4 --bande 5.4,8.9 --out d 12 images consécutives autour de chaque instant (voir une transition)
  python3 etudier.py rendu.mp4 --controle              verdict contre references/valeurs.json (ajouter --look neon pour le second style)
1 image = 1/30 s = 33,3 ms : c'est la finesse maximale de l'image ; le son est mesuré à la milliseconde."""
import argparse, json, os, re, subprocess, sys
import cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', *a], capture_output=True)
def troncon(a):
    f, i0, i1 = a; c = cv2.VideoCapture(f); c.set(cv2.CAP_PROP_POS_FRAMES, max(0, i0 - 1)); prev = None; R = []
    for i in range(max(0, i0 - 1), i1):
        ok, im = c.read()
        if not ok: break
        im = cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA)
        if prev is not None and i >= i0: d = cv2.absdiff(im, prev).max(2); R.append((i, float(d[170:480].mean()), float(d[480:].mean()), float(im.mean())))
        prev = im
    return R
def image(f):
    c = cv2.VideoCapture(f); n = int(c.get(7)); fps = c.get(5); k = min(4, os.cpu_count() or 1); b = np.linspace(1, n, k + 1).astype(int)
    with ProcessPoolExecutor(k) as ex: R = [r for l in ex.map(troncon, [(f, b[i], b[i + 1]) for i in range(k)]) for r in l]
    s = np.array([r[1] for r in R]); av = np.array([r[2] for r in R]); lum = np.array([r[3] for r in R]); run = mx = 0
    for v in s > 1: run = 0 if v else run + 1; mx = max(mx, run)
    g = [R[i][0] / fps for i in range(1, len(s)) if s[i] > 5 and s[max(0, i - 6):i].max() <= 5]
    return dict(duree=round(n / fps, 2), images=n, ips=round(fps, 2), figees_pct=round(100 * float((s < .02).mean()), 1), calme_max_s=round(mx / fps, 2), grands_mouvements_par_s=round(len(g) / (n / fps), 2), luminosite=round(float(np.median(lum)), 1)), dict(scene=s.round(2).tolist(), avatar=av.round(2).tolist(), grands_mouvements=[round(x, 2) for x in g])
def son(f):
    p = ff('-v', 'error', '-i', f, '-vn', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-').stdout; x = np.frombuffer(p, np.float32)
    if len(x) < 4800: return None, []
    x = x.reshape(-1, 2); e = ff('-i', f, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode().split('Summary')[-1]; g = lambda k: float(re.search(k + r':\s+(-?[\d.]+)', e)[1])
    S = (x[:, 0] - x[:, 1]) / 2; db = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9); n = len(S) // 48; env = 20 * np.log10(np.convolve(np.sqrt((S[:n * 48].reshape(n, 48) ** 2).mean(1)), np.ones(30) / 30, 'same') + 1e-7)
    from scipy.signal import find_peaks
    pk, _ = find_peaks(env, prominence=9, distance=150); return dict(lufs=g('I'), crete_dbtp=g('Peak'), lra=g('LRA'), cote_db=round(float(db(S)), 1), bruits_larges_par_s=round(len(pk) / (n / 1000), 2)), [[round(int(i) / 1000, 3), round(float(env[i]), 1)] for i in pk]
def main():
    a = argparse.ArgumentParser(); a.add_argument('video'); a.add_argument('--out', default='etude'); a.add_argument('--bande'); a.add_argument('--controle', action='store_true'); a.add_argument('--look', default='captiv', choices=['captiv', 'neon']); a = a.parse_args(); f = a.video
    if a.bande:
        os.makedirs(a.out, exist_ok=True)
        for t in a.bande.split(','): ff('-v', 'error', '-y', '-ss', str(max(0, float(t) - .2)), '-i', f, '-vf', 'scale=240:-1,tile=6x2', '-frames:v', '1', f'{a.out}/bande_{t}.png'); print(f'{a.out}/bande_{t}.png')
        return
    I, det = image(f); A, sons = son(f)
    if not a.controle:
        os.makedirs(a.out, exist_ok=True); ff('-v', 'error', '-y', '-i', f, '-vf', 'fps=2,scale=240:-1,tile=8x5', f'{a.out}/planche_%02d.png'); json.dump({'image': I, 'son': A, **det}, open(f'{a.out}/mesures.json', 'w')); json.dump(sons, open(f'{a.out}/sons.json', 'w')); print(json.dumps({'image': I, 'son': A}, ensure_ascii=False)); return
    V = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../references/valeurs.json')))['controle_neon' if a.look == 'neon' else 'controle']; bad = 0; M = {**I, **(A or {})}
    for k, (lo, hi, quoi) in V.items():
        if k not in M: print(f'–  {quoi} : pas de son dans la vidéo'); continue
        ok = lo <= M[k] <= hi; bad += not ok; print(f"{'✓' if ok else '✗'}  {quoi} : {M[k]}  (attendu {lo} à {hi})")
    sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
