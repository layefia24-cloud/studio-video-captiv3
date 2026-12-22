#!/usr/bin/env python3
"""Script texte -> sous-titres mot à mot du moteur ("phrases").
  python3 caler.py script.txt --voix voix.wav --out phrases.json
  python3 caler.py script.txt --out phrases.json                     (sans voix : cadence mesurée, 3,4 mots/s)
script.txt : une phrase courte par ligne ; *mot* = mot clé encadré ; ligne vide = petite pause.
Avec une voix : faster-whisper si son modèle est disponible, sinon calage sur les silences (à relire à l'oreille)."""
import argparse, difflib, json, os, re, subprocess, unicodedata
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')  # téléchargement classique du modèle : passe mieux les réseaux filtrés
import numpy as np
import shutil
try: FF = shutil.which('ffmpeg') or __import__('imageio_ffmpeg').get_ffmpeg_exe()  # ffmpeg du système, sinon celui de pip
except ImportError: FF = 'ffmpeg'
p = argparse.ArgumentParser(); p.add_argument('script'); p.add_argument('--voix'); p.add_argument('--out', default='phrases.json'); p.add_argument('--debut', type=float, default=.03); p.add_argument('--modele', default='small'); a = p.parse_args()
groupes = []; pause = False
for l in open(a.script, encoding='utf8').read().split('\n'):
    if not l.strip(): pause = True; continue
    l = re.sub(r'\s+([?!:;»])', '\u00a0\\1', l.strip()); m = l.split(' ')
    k = -(-len(m) // 5)  # 5 mots au plus à l'écran, groupes de taille égale (jamais un mot tout seul)
    for i in range(k): groupes.append((m[i * len(m) // k:(i + 1) * len(m) // k], pause and i == 0))
    pause = False
mots = [(k, re.sub(r'\*', '', w), '*' in w, pz and i == 0) for k, (g, pz) in enumerate(groupes) for i, w in enumerate(g)]
syl = lambda w: max(1, len(re.findall(r'[aeiouyàâéèêëîïôùûœ]+', w.lower()))) + (.8 if re.search(r'[.,?!:]$', w) else 0)
net = lambda w: re.sub(r'\W', '', unicodedata.normalize('NFKD', w.lower()).encode('ascii', 'ignore').decode())
T = None; mode = 'cadence moyenne'
if a.voix:
    try:
        from faster_whisper import WhisperModel
        W = [w for s in WhisperModel(a.modele, compute_type='int8').transcribe(a.voix, word_timestamps=True)[0] for w in s.words]
        T = [None] * len(mots); H = [net(w.word) for w in W]
        for i, j, n in difflib.SequenceMatcher(None, [net(m[1]) for m in mots], H, autojunk=False).get_matching_blocks():
            for k in range(n): T[i + k] = W[j + k].start
        ok = [i for i, t in enumerate(T) if t is not None]
        if len(ok) < .6 * len(mots): raise RuntimeError('la voix ne dit pas le script')
        T = list(np.interp(range(len(mots)), ok, [T[i] for i in ok])); mode = f'transcription, {len(ok)}/{len(mots)} mots reconnus'
    except Exception as e:
        T = None; print('Transcription indisponible :', str(e).split('\n')[0][:120])
        x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', a.voix, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1)); act = np.convolve(e > max(.006, .08 * np.percentile(e, 95)), np.ones(9), 'same') > 0  # 10 ms
        c = np.cumsum(act) / act.sum(); s = np.cumsum([0] + [syl(m[1]) for m in mots]); T = [float(np.searchsorted(c, q, side='right')) / 100 for q in s[:-1] / s[-1]]; mode = 'silences de la voix (APPROXIMATIF)'
if T is None:
    T = []; t = a.debut; d = np.array([syl(m[1]) for m in mots]); d = d / d.mean() / 3.4
    for m, q in zip(mots, d): t += .35 if m[3] and T else 0; T.append(t); t += float(np.clip(q, .13, .6))
    fin = t
else: fin = T[-1] + .6
T = [round(round(t * 30) / 30, 3) for t in T]
for i in range(1, len(T)): T[i] = max(T[i], round(T[i - 1] + .1, 3))
P = []
for (k, w, c, _), t in zip(mots, T):
    if not P or P[-1]['k'] != k: P.append({'k': k, 'mots': []})
    P[-1]['mots'].append([w, t, 1] if c else [w, t])
for i, q in enumerate(P):
    q.pop('k'); s = P[i + 1]['mots'][0][1] if i + 1 < len(P) else fin + .6; q['fin'] = round(min(s - 1 / 30, q['mots'][-1][1] + 1.4), 3)
json.dump(P, open(a.out, 'w'), ensure_ascii=False); print(f'{a.out} : {len(mots)} mots, {len(P)} groupes, fin de parole {fin:.2f} s, calage : {mode}')
for q in P: print(f"  {q['mots'][0][1]:6.2f}", ' '.join(('*%s*' % m[0]) if len(m) > 2 else m[0] for m in q['mots']))
