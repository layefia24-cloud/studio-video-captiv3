#!/usr/bin/env python3
"""Nappe musicale douce générée (aucun droit à payer) : Dm9 - Bbmaj7 - Fmaj7 - C6, chaleureuse et discrète.
Usage : python3 musique.py <durée en s> [sortie.wav]"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt


def generer(D, out='musique.wav', sr=48000):
    n = int(sr * D); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    CH = [[50, 57, 60, 64, 69], [46, 53, 57, 62, 65], [41, 53, 57, 60, 64], [48, 55, 60, 64, 69]]
    bar = 8.0; L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(3)
    for k in range(int(D / bar) + 2):
        c = CH[k % 4]; s = int(k * bar * sr); e = min(n, int((k * bar + bar + 3) * sr))
        if s >= n: break
        tt = np.arange(e - s) / sr
        env = np.minimum(1, tt / 2.5) * np.exp(-np.maximum(0, tt - bar) / 1.2)
        for j, m in enumerate(c):
            f = hz(m); det = 1 + rng.uniform(-.002, .002)
            v = (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * 2 * f * det * tt + 1) + .12 * np.sin(2 * np.pi * 3 * f * tt)) * env * (0.9 if j else 1.2)
            trem = 1 + .08 * np.sin(2 * np.pi * (.15 + .05 * j) * tt + j); pan = .3 + .4 * (j / len(c))
            L[s:e] += v * trem * (1 - pan); R[s:e] += v * trem * pan
    for k in range(0, int(D / bar), 2):   # petite cloche douce toutes les 2 mesures
        s = int((k * bar + 4) * sr); e = min(n, s + int(3 * sr))
        if s >= n: break
        tt = np.arange(e - s) / sr; b = np.sin(2 * np.pi * hz(CH[k % 4][-1] + 12) * tt) * np.exp(-tt * 1.6) * .25
        L[s:e] += b * .6; R[s:e] += b * .4
    x = sosfilt(butter(4, 2200, fs=sr, output='sos'), np.stack([L, R], 1), axis=0); y = x.copy()
    for d, g in [(0.031, .35), (0.047, .3), (0.071, .25), (0.113, .2), (0.173, .15), (0.257, .1)]:
        k = int(d * sr); y[k:, 0] += g * x[:-k, 1]; y[k:, 1] += g * x[:-k, 0]
    y /= np.abs(y).max() * 1.25; f = int(3 * sr); y[:f] *= np.linspace(0, 1, f)[:, None]
    sf.write(out, y.astype(np.float32), sr); return out


if __name__ == '__main__':
    print(generer(float(sys.argv[1]) if len(sys.argv) > 1 else 600, sys.argv[2] if len(sys.argv) > 2 else 'musique.wav'))
