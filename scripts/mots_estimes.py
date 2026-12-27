#!/usr/bin/env python3
"""Mots minutés SANS Whisper (compte Claude gratuit : huggingface.co est bloqué, le modèle ne se télécharge pas).
Une petite voix de synthèse (espeak-ng, `pip install espeakng-loader`, jamais entendue dans la vidéo) lit voix.txt ; on
compare son son à la vraie voix (alignement DTW) pour savoir quand chaque mot est dit. Sans espeak-ng, les mots sont
répartis selon leurs syllabes et les pauses, ce qui est bien moins précis.

  python3 mots_estimes.py voix.wav voix.txt [--out work/words.json]
  python3 mots_estimes.py --sans-voix voix.txt     (pas de voix : temps de lecture)
La voix doit dire exactement le texte (pas de phrase répétée ni sautée)."""
import argparse, json, os, re, shutil, subprocess
import numpy as np

def ff():
    if os.environ.get('FFMPEG_PATH'): return os.environ['FFMPEG_PATH']
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

def poids(m):
    s = re.sub(r"[^a-zàâäçéèêëîïôöùûüœæ0-9']", '', m.lower())
    if s.isdigit(): return 1.0 + 1.3 * len(s)
    v = len(re.findall(r'[aeiouyàâäéèêëîïôöùûüœæ]+', re.sub(r'(?<=[a-zé]{2})e(s|nt)?$', '', s)))
    return max(v, 1) + .06 * len(s) + .25

def pauses(x, sr=16000, pas=160):
    n = len(x) // pas; e = 20 * np.log10(np.sqrt((x[:n * pas].reshape(n, pas) ** 2).mean(1)) + 1e-6)
    e = np.convolve(e, np.ones(3) / 3, 'same'); fond, haut = np.percentile(e, 5), np.percentile(e, 90)
    parle = e > max(fond + .25 * (haut - fond), haut - 32); idx = np.where(parle)[0]
    if not len(idx): raise SystemExit('✗ aucune voix trouvée dans ce fichier')
    P, d = [], None
    for i in range(idx[0], idx[-1] + 1):
        if not parle[i] and d is None: d = i
        if parle[i] and d is not None:
            if i - d >= 11: P.append((d / 100, i / 100))
            d = None
    return idx[0] / 100, (idx[-1] + 1) / 100, P

def minuter(mots, a, b, P):
    w = np.array([poids(m) for m in mots]); cum = np.concatenate([[0], np.cumsum(w)])
    def parole(t0, t1): return (t1 - t0) - sum(min(t1, q) - max(t0, p) for p, q in P if p < t1 and q > t0)
    def temps(t0, d):          # instant où d secondes de parole se sont écoulées depuis t0
        t = t0
        for p, q in P:
            if q <= t: continue
            if d <= p - t + 1e-6: return t + d
            d -= max(p - t, 0); t = q
        return t + d
    fins = [i + 1 for i, m in enumerate(mots[:-1]) if re.search(r'[.,;:!?…]["»)]*$', m)]
    v = parole(a, b) / cum[-1]
    prevu = [temps(a, cum[i] * v) for i in fins]
    fort = [bool(re.search(r'[.!?…]["»)]*$', mots[i - 1])) for i in fins]
    # chaque fin de phrase est associée à une pause (dans l'ordre), ou à aucune
    n, m = len(fins), len(P); C = np.zeros((n + 1, m + 1)); K = np.zeros((n + 1, m + 1), int)
    for i in range(n - 1, -1, -1):
        for j in range(m, -1, -1):
            best, k = C[i + 1][j] + (1.0 if fort[i] else .35), 0
            if j < m:
                if C[i][j + 1] + min(2.5 * (P[j][1] - P[j][0]), 1.0) < best: best, k = C[i][j + 1] + min(2.5 * (P[j][1] - P[j][0]), 1.0), 1
                c = C[i + 1][j + 1] + (abs(prevu[i] - sum(P[j]) / 2) / .9) ** 2
                if c < best: best, k = c, 2
            C[i][j], K[i][j] = best, k
    rep = [(0, a, a)]; i = j = 0
    while i < n:
        k = K[i][j]
        if k == 2: rep.append((fins[i], P[j][0], P[j][1])); i += 1; j += 1
        elif k == 1: j += 1
        else: i += 1
    rep.append((len(mots), b, b)); out = []
    for (i0, _, t0), (i1, t1, _) in zip(rep, rep[1:]):
        r = parole(t0, t1) / (cum[i1] - cum[i0])
        for q in range(i0, i1): out.append([mots[q], round(temps(t0, (cum[q] - cum[i0]) * r + 1e-4), 2), round(min(temps(t0, (cum[q + 1] - cum[i0]) * r), t1), 2)])
    return out, len(rep) - 2, n

def dire(mots, langue):
    """Fait lire les mots par espeak-ng ; renvoie (son 16 kHz, début de chaque mot en secondes)."""
    import ctypes as C, espeakng_loader
    lib = C.CDLL(espeakng_loader.get_library_path())
    class Ev(C.Structure): _fields_ = [('type', C.c_int), ('uid', C.c_uint), ('pos', C.c_int), ('len', C.c_int), ('ms', C.c_int),
                                       ('sample', C.c_int), ('user', C.c_void_p), ('id', C.c_int64)]
    data = str(espeakng_loader.get_data_path())
    if len(data) > 120:        # espeak-ng coupe les chemins trop longs : on passe par un lien court
        import tempfile; c = os.path.join(tempfile.mkdtemp(prefix='es', dir='/tmp'), 'espeak-ng-data'); os.symlink(data, c); data = c
    sr = lib.espeak_Initialize(2, 0, data.encode(), 0x8000)   # 0x8000 : renvoie une erreur au lieu de quitter
    if sr <= 0 or lib.espeak_SetVoiceByName(langue.encode()): raise RuntimeError('voix espeak-ng indisponible')
    son, ev = [], []
    @C.CFUNCTYPE(C.c_int, C.POINTER(C.c_short), C.c_int, C.POINTER(Ev))
    def recu(w, n, e):
        if w and n > 0: son.append(np.ctypeslib.as_array(w, (n,)).copy())
        i = 0
        while e[i].type:
            if e[i].type == 1: ev.append((e[i].pos - 1, e[i].ms / 1000))
            i += 1
        return 0
    lib.espeak_SetSynthCallback(recu); lib.espeak_SetParameter(1, 190, 0)
    txt = ' '.join(mots); b = txt.encode()
    lib.espeak_Synth(b, C.c_size_t(len(b) + 1), 0, 1, 0, 1, None, None); lib.espeak_Synchronize()
    x = np.concatenate(son).astype(np.float32) / 32768
    x = np.interp(np.arange(0, len(x) / sr, 1 / 16000), np.arange(len(x)) / sr, x).astype(np.float32)
    deb, c = [], 0
    for m in mots:
        t = [q for p, q in ev if c <= p < c + len(m)]; deb.append(min(t) if t else None); c += len(m) + 1
    return x, deb

def traits(x, sr=16000, pas=320, L=640):
    """Empreinte du son toutes les 20 ms (cepstre sur bandes mel, sans le niveau ni le timbre moyen)."""
    n = max((len(x) - L) // pas, 1); i = np.arange(L)[None] + pas * np.arange(n)[:, None]
    P = np.abs(np.fft.rfft(np.pad(x, (0, L))[i] * np.hanning(L), 1024)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700); f = mel(np.linspace(0, sr / 2, 513)); c = np.linspace(mel(100), mel(7000), 28)
    B = np.maximum(0, np.minimum((f[None] - c[:-2, None]) / (c[1] - c[0]), (c[2:, None] - f[None]) / (c[1] - c[0])))
    E = np.log(P @ B.T + 1e-7); k = np.arange(26)
    M = E @ np.cos(np.pi / 26 * (k[:, None] + .5) * np.arange(1, 14)[None])
    M = (M - M.mean(0)) / (M.std(0) + 1e-6)
    D = np.gradient(M, axis=0) if len(M) > 1 else M * 0
    return np.hstack([M, 1.5 * D])

def aligner(A, B):
    """DTW : pour chaque trame de A (synthèse), la trame de B (vraie voix) qui lui correspond."""
    n, m = len(A), len(B); C = np.sqrt(np.maximum((A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T, 0))
    r = max(150, int(.18 * m)); D = np.full((n + 1, m + 1), np.inf); D[0, 0] = 0; T = np.zeros((n + 1, m + 1), np.int8)
    for s in range(2, n + m + 1):
        i = np.arange(max(1, s - m), min(n, s - 1) + 1); j = s - i; g = np.abs(j - i * m / n) <= r; i, j = i[g], j[g]
        if not len(i): continue
        c = C[i - 1, j - 1]; o = np.stack([D[i - 1, j - 1] + 1.6 * c, D[i - 1, j] + c + .8, D[i, j - 1] + c + .8]); k = o.argmin(0)
        D[i, j] = o[k, np.arange(len(i))]; T[i, j] = k
    i, j = n, m; R = np.zeros(n, int)
    while i > 0 and j > 0:
        R[i - 1] = j - 1; k = T[i, j]; i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    return R

def par_synthese(x, mots, langue, sr=16000):
    y, deb = dire(mots, langue)
    def serrer(z):             # enlève les pauses ; renvoie le son serré et la carte temps serré -> temps réel
        a, b, P = pauses(z); m = np.zeros(len(z), bool); m[int(a * sr):int(b * sr)] = True
        for p, q in P: m[int(p * sr):int(q * sr)] = False
        return z[m], np.where(m)[0] / sr
    ys, cy = serrer(y); xs, cx = serrer(x); R = aligner(traits(ys), traits(xs))
    W = []
    for t in deb:
        if t is None: W.append(None); continue
        i = min(np.searchsorted(cy, t) // 320, len(R) - 1); W.append(float(cx[min(R[i] * 320, len(cx) - 1)]))
    k = [i for i, t in enumerate(W) if t is not None]
    if len(k) < .8 * len(mots): raise RuntimeError('trop de mots non repérés')
    T = np.maximum.accumulate(np.interp(np.arange(len(mots)), k, [W[i] for i in k])); fin = float(cx[-1]); out = []
    _, _, P = pauses(x)
    for i, m in enumerate(mots):
        s = float(T[i]); e = float(T[i + 1]) if i + 1 < len(mots) else fin
        for p, q in P:         # un mot s'arrête au début de la pause qui le suit
            if s + .08 < p < e: e = p; break
        out.append([m, round(s, 2), round(max(e, s + .06), 2)])
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('voix', nargs='?'); ap.add_argument('texte'); ap.add_argument('--sans-voix', action='store_true', help='temps de lecture inventés : 2,6 mots/s'); ap.add_argument('--out', default='work/words.json')
    ap.add_argument('--langue', default='fr'); o = ap.parse_args()
    if o.sans_voix:
        W, t = [], .2
        for l in open(o.texte, encoding='utf-8').read().split('\n'):
            for m in l.split():
                if W and re.fullmatch(r'[?:!;»…–—-]+', m): W[-1][0] += ' ' + m; continue
                e = t + .13 * poids(m) + .06; W.append([m, round(t, 2), round(e, 2)]); t = e
            t += .35 if l.strip() else 0
        os.makedirs(os.path.dirname(o.out) or '.', exist_ok=True); json.dump(W, open(o.out, 'w', encoding='utf-8'), ensure_ascii=False)
        print(f'mots : {len(W)} -> {o.out} (sans voix, {t:.1f} s)'); return
    raw = subprocess.run([ff(), '-v', 'error', '-i', o.voix, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); a, b, P = pauses(x); mots = []
    for m in open(o.texte, encoding='utf-8').read().split():
        if mots and re.fullmatch(r'[?:!;»…–—-]+', m): mots[-1] += ' ' + m
        else: mots.append(m)
    if not mots: raise SystemExit('✗ le texte est vide')
    try: W, note = par_synthese(x, mots, o.langue), 'calés sur la voix'
    except Exception as e:
        W, r, n = minuter(mots, a, b, P); note = f'⚠ simple estimation ({e}) ; {r} pauses pour {n} fins de phrase'
    os.makedirs(os.path.dirname(o.out) or '.', exist_ok=True)
    json.dump(W, open(o.out, 'w', encoding='utf-8'), ensure_ascii=False)
    v = sum(map(poids, mots)) / (b - a)
    print(f'mots : {len(W)} -> {o.out} ({note}, de {a:.1f} à {b:.1f} s)')
    if not 2.5 < v < 13: print('⚠ la durée ne correspond pas au texte : vérifie que la voix dit bien exactement voix.txt')
if __name__ == '__main__': main()
