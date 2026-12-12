#!/usr/bin/env python3
"""Fichier de sous-titres (.srt et .vtt) à partir des mots minutés, pour YouTube, LinkedIn, Facebook ou un client.

  python3 srt.py work/words.json --out video            → video.srt + video.vtt
  python3 srt.py work/words.json --out video --script voix.txt   (orthographe du script, recalée sur les temps)
  options : --car 42 (caractères par ligne), --lignes 2, --decalage 0.0 (secondes)

Le texte affiché est celui du script quand on le donne (aligne.py le fait déjà dans words.json) :
la transcription écorche les noms de marque. Un sous-titre s'arrête à la fin d'une phrase,
après une pause de plus de 0,6 s, ou au-delà de 6 s.
"""
import argparse, json, os, re, sys


def tc(s, sep=','):
    s = max(0, s)
    h, m = int(s // 3600), int(s % 3600 // 60)
    return f'{h:02d}:{m:02d}:{s % 60:06.3f}'.replace('.', sep)


def lignes(mots, car, n):
    """coupe en n lignes au plus, la plus équilibrée possible"""
    txt = ' '.join(mots)
    if len(txt) <= car or n == 1:
        return [txt]
    best = None
    for i in range(1, len(mots)):
        a, b = ' '.join(mots[:i]), ' '.join(mots[i:])
        k = (max(len(a), len(b)) > car, abs(len(a) - len(b)) - (8 if re.search(r'[,;:]$', mots[i - 1]) else 0))
        if best is None or k < best[0]:
            best = (k, [a, b])
    return best[1]


def blocs(W, car=42, n=2, pause=.6, maxd=6.0):
    out, cur = [], []
    for i, (w, s, e) in enumerate(W):
        if cur:
            gap = s - cur[-1][2]
            trop = len(' '.join(x[0] for x in cur + [[w]])) > car * n
            if gap > pause or trop or e - cur[0][1] > maxd:
                out.append(cur); cur = []
        cur.append([w, s, e])
        if re.search(r'[.!?…]["»)]?$', w):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def ecrire(W, base, car=42, n=2, dec=0.0):
    B = blocs(W, car, n)
    srt, vtt = [], ['WEBVTT', '']
    for i, b in enumerate(B):
        s = b[0][1] + dec
        e = max(b[-1][2] + dec, s + .8)
        if i + 1 < len(B):
            e = min(e + .25, B[i + 1][0][1] + dec - .02)
        t = '\n'.join(lignes([x[0] for x in b], car, n))
        srt += [str(i + 1), f'{tc(s)} --> {tc(e)}', t, '']
        vtt += [f'{tc(s, ".")} --> {tc(e, ".")}', t, '']
    open(base + '.srt', 'w').write('\n'.join(srt))
    open(base + '.vtt', 'w').write('\n'.join(vtt))
    return len(B)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('words'); ap.add_argument('--out', required=True); ap.add_argument('--script')
    ap.add_argument('--car', type=int, default=42); ap.add_argument('--lignes', type=int, default=2)
    ap.add_argument('--decalage', type=float, default=0.0)
    a = ap.parse_args()
    W = json.load(open(a.words))
    if a.script:
        # même nombre de mots : on garde l'orthographe du script ; sinon on prévient (lancer aligne.py)
        S = open(a.script).read().split()
        if len(S) == len(W):
            W = [[s, w[1], w[2]] for s, w in zip(S, W)]
        else:
            print(f'⚠ {len(S)} mots dans le script, {len(W)} minutés : lance d\'abord aligne.py, je garde words.json.')
    base = re.sub(r'\.(srt|vtt|mp4)$', '', a.out)
    n = ecrire(W, base, a.car, a.lignes, a.decalage)
    print(f'{n} sous-titres → {base}.srt et {base}.vtt')
