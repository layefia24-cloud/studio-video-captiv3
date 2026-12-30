#!/usr/bin/env python3
"""Bruitages discrets (vrais enregistrements adoucis, dans sons_doux/), posés sur la voix.

  python3 sfx.py voix.wav bruitages.json --out voix_sfx.wav

bruitages.json : [[1.20, "pop"], [3.40, "whoosh"], [5.00, "clic", -4]]   (temps en s, son, réglage en dB facultatif)
Sons : clic (un doigt touche), pop (une carte arrive), whoosh (un passage), ding (le prix, une réussite),
       choc (un grand mot tombe). « tic » est accepté mais ne joue plus : répété, il fait un cliquetis pénible.
Le tri garde un seul son à la fois, le plus important, avec 0,7 s d'écart au moins (--ecart).
Vrais sons : à la place du nom, un fichier ("caisse.wav", cherché à côté du .json) ou un son UI SFX du kit
("ui:minimal/success"). On les trouve ou on les fabrique avec sons.py. --pack minimal remplace d'un coup clic, pop,
whoosh, ding et tic par ceux d'un pack UI SFX (minimal, soft, mechanical, organic, studio, zen…).
Place-les d'après les graphismes tels qu'ils sont posés : le son de l'objet sur un événement visible,
rien pour le visage ni pour chaque mot des sous-titres. Le résultat ne dépasse jamais -1 dBTP.
"""
import argparse, functools, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import FF, mesure
SR = 48000
DOUX = {'clic': ['clic'], 'pop': ['pose1', 'pose2'], 'whoosh': ['passage1', 'passage2', 'passage3'], 'ding': ['prix'], 'choc': ['choc']}
GAIN = {'whoosh': -5, 'ding': -3, 'clic': -2}; tour = {}
POIDS = {'ding': 30, 'choc': 24, 'clic': 18, 'whoosh': 12, 'pop': 6}
def trier(L, ecart):
    """peu de sons, un seul à la fois : pas de « tic » (en série, ils font un cliquetis), pas de petit souffle secondaire,
    et le plus important gagne quand deux sons tombent à moins de <ecart> s"""
    L = [[float(x[0]), 'choc' if x[1] == 'ui:mechanical/press' else x[1], float(x[2]) if len(x) > 2 else 0] for x in L]
    L = [x for x in L if x[1] != 'tic' and not (x[1] in ('whoosh', 'pop') and x[2] <= -7)]; G = []
    for x in sorted(L, key=lambda x: -(POIDS.get(x[1], 40) + x[2])):
        if all(abs(x[0] - y[0]) >= ecart for y in G): G.append(x)
    return sorted(G)
REMPLACE = {'clic': 'press', 'pop': 'open', 'whoosh': 'swipe', 'ding': 'success', 'tic': 'typing'}  # noms UI SFX
@functools.lru_cache(maxsize=None)
def fichier(chemin):
    """un son enregistré, ramené à la même force que les sons du kit (crête 0,4), sans silence au début"""
    if not os.path.exists(chemin): raise SystemExit(f"son introuvable : {chemin}")
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', chemin, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True, check=True).stdout, np.float32).copy()
    c = float(np.abs(x).max()) if len(x) else 0
    if c < 1e-4: raise SystemExit(f"son vide : {chemin}")
    return x[max(0, int(np.argmax(np.abs(x) > c * .02)) - int(.002 * SR)):] * (.4 / c)
def son(nom):
    if a.pack and nom in REMPLACE: nom = f'ui:{a.pack}/{REMPLACE[nom]}'
    if nom.startswith('ui:'):
        from sons import chemin_ui
        pack, _, n = nom[3:].partition('/'); return fichier(chemin_ui(pack, n))
    if nom.lower().endswith(('.wav', '.mp3', '.ogg', '.flac', '.m4a')):
        return fichier(os.path.join(os.path.dirname(os.path.abspath(a.liste)), nom))
    if nom in DOUX:                              # vrais enregistrements adoucis ; plusieurs prises, pour ne pas répéter le même son
        L = DOUX[nom]; tour[nom] = tour.get(nom, -1) + 1
        return fichier(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sons_doux', L[tour[nom] % len(L)] + '.ogg')) * 10 ** (GAIN.get(nom, 0) / 20)
    raise SystemExit(f"son inconnu : {nom} (clic, pop, whoosh, ding, choc, un fichier, ou ui:pack/nom)")

ap = argparse.ArgumentParser(); ap.add_argument('voix'); ap.add_argument('liste'); ap.add_argument('--out', default='voix_sfx.wav')
ap.add_argument('--niveau', type=float, default=-20, help='niveau des bruitages en dB (défaut -20)')
ap.add_argument('--pack', help='sons UI SFX à la place des sons simples (minimal, soft, mechanical…)')
ap.add_argument('--ecart', type=float, default=.7, help='secondes au moins entre deux bruitages (défaut 0,7)')
a = ap.parse_args()
v = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', a.voix, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
fx = np.zeros_like(v)
for t, nom, db in trier(json.load(open(a.liste)), a.ecart):
    s = son(nom) * 10 ** ((a.niveau + 14 + db) / 20); i = int(t * SR)
    if i >= len(fx): continue
    s = s[:len(fx) - i]; fx[i:i + len(s)] += s
out = v + fx
tmp = a.out + '.tmp.f32'; out.astype(np.float32).tofile(tmp)
subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af',
                'aresample=192000,alimiter=limit=0.84:attack=3:release=50:level=false,aresample=48000', a.out], check=True)
os.remove(tmp)
m = mesure(a.out)
print(f"{'✓' if m['input_tp'] <= -0.7 else '✗'} {a.out} : {m['input_i']:.1f} LUFS, crête {m['input_tp']:.1f} dBTP")
