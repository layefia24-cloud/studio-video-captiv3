#!/usr/bin/env python3
"""Bruitages et mixage. Tous les sons sont fabriqués ici (aucun fichier à télécharger, aucun droit à payer).
  python3 sons.py sons.json --duree 24 --out piste.wav [--voix voix.wav] [--musique nappe|aucune|fichier.mp3]
  python3 sons.py --exporter dossier      (un .wav par son, pour écouter)
Principes mesurés : voix au centre (mono), bruitages et nappe LARGES (stéréo), souffles au centre de gravité
~3 kHz avec +18 à +24 dB au pic et ~150 ms utiles, final à -14 LUFS."""
import argparse, json, os, re, subprocess, sys
import numpy as np
SR = 48000; rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
def bande(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 6) / np.sqrt(1 + (f / hi) ** 6), len(x))
def norme(x): return x / (np.abs(x).max() + 1e-9)
def large(g, d): return np.stack([g, d], 1)
def souffle(d, pic, lo, hi, monte=.055, tombe=.075):
    t = T(d); e = np.where(t < pic, np.exp(-((t - pic) / monte) ** 2 / 1.4), np.exp(-(t - pic) / tombe)); e *= np.minimum(1, t / .01) * np.minimum(1, (d - t) / .03)
    L, R = (bande(rng.standard_normal(len(t)), lo, hi) for _ in '12'); p = np.clip((t - pic) / .12, -1, 1) * .35; s = large(L * e * (1 - p), R * e * (1 + p)); return s / np.abs(s).max(), pic
def ton(d, f, dec, att=.002): t = T(d); f = f(t) if callable(f) else np.full(len(t), f); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec) * np.minimum(1, t / att)
def grain(d, lo, hi, dec): t = T(d); return norme(bande(rng.standard_normal(len(t)), lo, hi)) * np.exp(-t / dec) * np.minimum(1, t / .0008)
def st(x, dec=11):  # élargit un son mono (retard de quelques échantillons)
    x = norme(x); y = np.roll(x, dec); y[:dec] = 0; return large(x, .82 * y)
def pluie(d, n, lo, hi, dec):
    s = np.zeros((int(d * SR), 2))
    for _ in range(n):
        i = int(rng.beta(1, 3) * (d - .08) * SR); f = rng.uniform(lo, hi); g = ton(.07, f, dec) * rng.uniform(.3, 1); p = rng.uniform(.15, .85); s[i:i + len(g), 0] += g * (1 - p); s[i:i + len(g), 1] += g * p
    return s / np.abs(s).max()
# nom : (fabrique -> (son stéréo, instant du pic), niveau en dB)
def fab(n):
    if n == 'souffle': return souffle(.42, .15, 700, 5200), -17
    if n == 'souffle_haut': return souffle(.38, .14, 900, 8000, .04, .06), -14
    if n == 'souffle_long': return souffle(.8, .4, 350, 3800, .15, .15), -17
    if n == 'bascule': return souffle(.3, .1, 400, 3000, .035, .05), -18
    if n == 'pop': return (st(ton(.13, lambda t: 260 + 620 * np.exp(-t * 34), .03)), 0), -19
    if n == 'pose': return (st(ton(.2, lambda t: 95 + 120 * np.exp(-t * 40), .05) + .35 * grain(.2, 700, 4500, .012)), 0), -16
    if n == 'impact': return (st(ton(.6, lambda t: 42 + 130 * np.exp(-t * 22), .16) + .5 * grain(.6, 300, 6000, .03), 23), 0), -11
    if n == 'clic': return (st(np.concatenate([grain(.045, 1800, 9000, .004), .55 * grain(.04, 2500, 11000, .003)]), 5), 0), -17
    if n == 'touche': return (st(grain(.05, 1400, 7000, .007) + .3 * ton(.05, rng.uniform(170, 230), .01), 5), 0), -24
    if n == 'tic': return (st(ton(.03, 2300, .005), 5), 0), -23
    if n == 'trait': return (st(grain(.12, 1200, 7500, .03)), 0), -17
    if n == 'ding': return (st(ton(.9, 1318.5, .22) + .45 * ton(.9, 1975.5, .16) + .2 * ton(.9, 2637, .1), 17), 0), -20
    if n == 'onde': return souffle(.45, .05, 200, 1600, .02, .12), -21
    if n == 'eclat': return (large(*(norme(bande(rng.standard_normal(int(.45 * SR)), 4500, 14000) * np.sin(np.pi * T(.45) / .45) ** 2) for _ in '12')), .2), -24
    if n == 'explosion': a, _ = fab('impact')[0]; b = pluie(.9, 60, 900, 4200, .02); b[:len(a)] = .55 * b[:len(a)] + a * .9; return (b, 0), -12
    if n == 'etincelle': return (pluie(.5, 40, 3000, 9000, .008), 0), -21
    if n == 'verre': b = pluie(.9, 80, 2200, 9500, .03); g = st(grain(.3, 2500, 13000, .03)); b[:len(g)] += g; return (b / np.abs(b).max(), 0), -14
    if n == 'fracas': b = pluie(.8, 70, 120, 900, .03); g = st(grain(.5, 90, 2600, .09)); b[:len(g)] += g; return (b / np.abs(b).max(), 0), -12
    if n == 'poussiere': return (pluie(1, 90, 1800, 5200, .006), 0), -26
    if n == 'courant': t = T(.6); x = np.sign(np.sin(2 * np.pi * 110 * t)) * (.5 + .5 * rng.random(len(t))) * np.sin(np.pi * t / .6) ** 2; return (st(bande(x, 500, 5000), 31), .15), -25
    # --- look « neon »
    if n == 'grave': return (st(ton(.8, lambda t: 38 + 74 * np.exp(-t * 14), .24) + .12 * grain(.8, 150, 2500, .05), 23), 0), -10
    if n == 'montee': t = T(.5); x = bande(rng.standard_normal(len(t)), 600, 9000) * (t / .5) ** 2.4 * np.minimum(1, (.5 - t) / .012); return (st(norme(x) + .25 * ton(.5, lambda u: 220 + 900 * (u / .5) ** 2, 9) * (t / .5) ** 2, 29), .48), -17
    if n == 'coche': return (st(ton(.22, 1568, .035) + np.pad(ton(.17, 2093, .05), (int(.05 * SR), 0))[:int(.22 * SR)], 11), 0), -21
    if n == 'lame': return (st(ton(.35, lambda t: 1700 * np.exp(-t * 9) + 160, .07) * .5 + grain(.35, 2200, 12000, .05), 17), 0), -14
    if n == 'fil': return (st(ton(.35, lambda t: 500 + 1500 * t / .35, .16, .03) * .6 + .4 * grain(.35, 3000, 9000, .1), 13), .05), -24
    if n == 'scan': t = T(.9); x = np.sin(2 * np.pi * np.cumsum(520 + 260 * t / .9) / SR) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 26 * t))) * np.sin(np.pi * t / .9) ** 1.5; return (st(x, 31), .45), -27
    if n == 'imprime': t = T(.9); x = bande(rng.standard_normal(len(t)), 900, 6500) * (np.sin(2 * np.pi * 19 * t) > .1) * np.minimum(1, t / .02) * np.minimum(1, (.9 - t) / .02); return (st(x, 19), .4), -23
    if n == 'pluie_pop': return (pluie(.7, 34, 420, 1500, .018), .1), -19
    if n == 'notif': return (st(ton(.5, 987.8, .1) + np.pad(ton(.38, 1318.5, .15), (int(.12 * SR), 0))[:int(.5 * SR)], 17), 0), -18
    if n == 'declic': return (st(grain(.09, 700, 5000, .012) + .8 * ton(.09, 120, .03), 9), 0), -13
    sys.exit(f'son inconnu : {n}')
NOMS = 'souffle souffle_haut souffle_long bascule pop pose impact clic touche tic trait ding onde eclat explosion etincelle verre fracas poussiere courant grave montee coche lame fil scan imprime pluie_pop notif declic'.split()
def nappe(d):  # accords graves très bas + pulsation douce, presque tout sous 3 kHz comme sur les références
    s = np.zeros((int(d * SR), 2)); t = T(d)
    for k, acc in enumerate([(110, 164.8, 261.6), (87.3, 174.6, 220), (130.8, 196, 246.9), (98, 146.8, 246.9)] * (int(d / 16) + 1)):
        a = k * 4; e = np.clip((t - a) / .7, 0, 1) * np.clip((a + 4.5 - t) / .9, 0, 1)
        if a > d: break
        for f in acc:
            for h, g in ((1, 1), (2, .28), (3, .1)): s[:, 0] += g * e * np.sin(2 * np.pi * f * h * .9985 * t); s[:, 1] += g * e * np.sin(2 * np.pi * f * h * 1.0015 * t + 1)
    for b in np.arange(0, d - .3, 60 / 92): i = int(b * SR); g = ton(.22, lambda u: 48 + 60 * np.exp(-u * 30), .07); s[i:i + len(g)] += 1.7 * g[:, None]
    s *= np.minimum(1, (d - t) / .5)[:, None]; return s / np.abs(s).max()
def lire(f, d): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); n = int(d * SR); y = np.zeros((n, 2)); y[:min(n, len(x))] = x[:n]; return y
def ecrire(x, f, af=None): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *(['-af', af] if af else []), '-ar', str(SR), f], input=x.astype(np.float32).tobytes(), check=True)
def mesure(f): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]; return float(re.search(r'I:\s+(-?[\d.]+)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1])
def main():
    a = argparse.ArgumentParser(); a.add_argument('liste', nargs='?'); a.add_argument('--duree', type=float); a.add_argument('--out', default='piste.wav'); a.add_argument('--voix'); a.add_argument('--musique', default='nappe'); a.add_argument('--exporter'); a = a.parse_args()
    if a.exporter:
        os.makedirs(a.exporter, exist_ok=True)
        for n in NOMS: (x, _), g = fab(n); ecrire(x * 10 ** ((g + 8) / 20), f'{a.exporter}/{n}.wav')
        return print(len(NOMS), 'sons écrits')
    n = int(a.duree * SR); fx = np.zeros((n, 2))
    for t, nom, db in json.load(open(a.liste)):
        (x, pic), g = fab(nom); i = int((t - pic) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, n - i)]; fx[i:i + len(x)] += x * 10 ** ((g + db) / 20)
    m = np.zeros((n, 2)) if a.musique == 'aucune' else (nappe(a.duree)[:n] if a.musique == 'nappe' else norme(lire(a.musique, a.duree)))
    mix = fx + m[:n] * 10 ** (-27 / 20) if a.voix else fx + m[:n] * 10 ** (-20 / 20)
    if a.voix:
        v = lire(a.voix, a.duree).mean(1); act = np.abs(v) > .02; v *= 10 ** (-18 / 20) / (np.sqrt((v[act] ** 2).mean()) if act.any() else 1); mix += v[:, None]
    gain = 0
    for _ in range(4):  # on règle le gain AVANT le limiteur jusqu'à tomber à -14 LUFS
        ecrire(mix * 10 ** (gain / 20), a.out, 'aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=false,aresample=48000'); I, P = mesure(a.out)
        if abs(I + 14) < .3: break
        gain += -14 - I
    print(f'{a.out} : {I:.1f} LUFS, crête {P:.1f} dBTP, {len(json.load(open(a.liste)))} bruitages')
main()
