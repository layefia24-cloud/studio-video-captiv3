#!/usr/bin/env python3
"""Repère les passages où une voix off (surtout IA) crie ou s'emballe : la voix monte bien plus haut
que d'habitude et pousse le volume. À lancer sur chaque voix IA AVANT le montage.

  python3 voix_cri.py voix.wav [--words words.json] [--seuil 1.3]

Méthode : hauteur (f0) mesurée toutes les 20 ms ; la référence est la hauteur médiane de toute la voix.
Une zone est « criée » si plus d'un tiers de ses images dépassent référence × seuil (1,3 par défaut).
Avec --words, le rapport donne les mots concernés ; sans, il donne des fenêtres de 1 s.
Si des zones sont criées : changer de voix (ton « décontracté » plutôt que « pub »), retirer les « ! » et
les guillemets du texte, puis régénérer. Un simple réglage de volume ne corrige pas une intonation criée.
Code de sortie 1 si au moins une zone criée.
"""
import argparse, json, sys
import numpy as np
import soundfile as sf


def f0_track(a, sr, hop=.02, win=.04):
    n, h = int(win * sr), int(hop * sr); lo, hi = int(sr / 450), int(sr / 70); out = []
    for j in range(0, len(a) - n, h):
        x = a[j:j + n] - a[j:j + n].mean()
        if np.sqrt(np.mean(x ** 2)) < .02: out.append(0); continue
        c = np.correlate(x, x, 'full')[n - 1:]; i = lo + np.argmax(c[lo:hi])
        out.append(sr / i if c[i] > .3 * c[0] else 0)
    return np.array(out), hop


ap = argparse.ArgumentParser()
ap.add_argument('wav'); ap.add_argument('--words'); ap.add_argument('--seuil', type=float, default=1.3)
A = ap.parse_args()
a, sr = sf.read(A.wav); a = a.mean(1) if a.ndim > 1 else a
f0, hop = f0_track(a, sr); v = f0[f0 > 0]
ref = float(np.median(v)); lim = ref * A.seuil
print(f'hauteur de référence {ref:.0f} Hz, alerte au-dessus de {lim:.0f} Hz')
if A.words:
    zones = [(w[0], w[1], w[2]) for w in json.load(open(A.words, encoding='utf-8'))]
else:
    zones = [(f'{t:.0f}-{t + 1:.0f} s', t, t + 1) for t in np.arange(0, len(a) / sr, 1.0)]
bad = []
for lab, s, e in zones:
    seg = f0[int(s / hop):max(int(s / hop) + 1, int(e / hop))]; seg = seg[seg > 0]
    if len(seg) >= 3 and np.mean(seg > lim) > 1 / 3: bad.append((lab, s, float(np.median(seg))))
if not bad:
    print('✓ aucune zone criée'); sys.exit(0)
print(f'✗ {len(bad)} zone(s) criée(s) :')
for lab, s, m in bad: print(f'   {s:6.2f} s  {lab:20s} {m:.0f} Hz')
print('   -> voix plus posée (ton décontracté), texte sans « ! » ni guillemets, puis régénérer')
sys.exit(1)
