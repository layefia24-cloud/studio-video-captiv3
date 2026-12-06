#!/usr/bin/env python3
"""Cale les ajouts pédagogiques d'un module sur la voix : chaque élément est ancré sur une phrase dite.

Les « ancres » sont quelques mots consécutifs tels qu'ils sont DITS (et transcrits) dans l'enregistrement,
sans ponctuation ni majuscule : « dans ce module six choses ». Une ancre introuvable = erreur à corriger
(regarde la transcription .txt : Whisper écrit parfois « 6 » au lieu de « six », ou déforme un nom).

Usage (vérification seule) : python3 plan_module.py module.json
  → liste des cartes, messages et parties avec leur minutage, et les ancres introuvables.
"""
import json, os, sys


def norm(s):
    s = s.lower().replace('’', "'")
    s = ''.join(c if c.isalnum() else ' ' for c in s)
    return s.split()


class Finder:
    def __init__(self, tr, sp):
        self.tok = []
        for s in tr:
            for a, e, t in s['w']:
                for x in norm(t): self.tok.append((x, a / sp))
        self.words = [x for x, _ in self.tok]

    def find(self, phrase, after=0.0):
        p = norm(phrase); n = len(p)
        for i in range(len(self.words) - n + 1):
            if self.tok[i][1] >= after - 0.01 and self.words[i:i + n] == p: return self.tok[i][1]
        return None


def plan(S, tr, sp):
    """S = le module.json ; renvoie cartes, messages et parties en temps de SORTIE (voix accélérée)."""
    F = Finder(tr, sp); errs = []

    def f(ph, after=0.0):
        t = F.find(ph, after)
        if t is None: errs.append((ph, round(after, 1)))
        return t
    cards, prompts, chaps = [], [], []

    def card(kind, title, at, items, end, extra=None, after=0.0):
        t0 = f(at, after)
        if t0 is None: return
        its = []; c = t0
        for lab, ph in items:
            t = f(ph, c)
            if t is None: continue
            its.append((lab, t)); c = t
        t1 = f(end, c) if end else None
        if t1 is None: t1 = (its[-1][1] if its else t0) + 4.0
        cards.append(dict(kind=kind, title=title, a=t0 - 0.25, b=t1 - 0.15, items=its, extra=extra))

    if S.get('programme'):
        p = S['programme']; card('prog', 'AU PROGRAMME', p['ancre'], p['items'], p.get('fin'))
    for L in S.get('listes', []): card('list', L['titre'], L['ancre'], L['items'], L.get('fin'))
    mi = S.get('mission')
    if S.get('a_retenir'):
        r = S['a_retenir']; card('recap', 'À RETENIR', r['ancre'], r['items'], r.get('fin') or (mi or {}).get('ancre'))
    if mi:
        r0 = cards[-1]['items'][0][1] if cards and cards[-1]['kind'] == 'recap' and cards[-1]['items'] else 0.0
        card('mission', 'TA MISSION', mi['ancre'], mi['items'], mi.get('fin'), extra=mi.get('duree', '15 min'), after=r0)
    c = 0.0
    for title, ph in S.get('parties', []):
        t = f(ph, c)
        if t is None: continue
        chaps.append((title, t)); c = t
    for m in S.get('messages', []):
        t = f(m['ancre'])
        if t is not None: prompts.append(dict(text=m['texte'], a=t, d=m.get('duree', 8), label=m.get('label') or 'MESSAGE À COPIER'))
    return dict(cards=cards, prompts=prompts, chaps=chaps, errs=errs)


if __name__ == '__main__':
    for chemin in sys.argv[1:]:
        S = json.load(open(chemin)); base = os.path.dirname(os.path.abspath(chemin))
        sp = S.get('vitesse', 1.1)
        tr = json.load(open(os.path.join(base, S['transcription'])))
        P = plan(S, tr, sp)
        ins = [(ts / sp, ts / sp + d) for ts, _, d, *_ in S.get('inserts', [])]
        print(f"== module {S['numero']}  durée finale ≈ {tr[-1]['e'] / sp:.0f} s")
        for c in P['cards']:
            ov = [f'{a:.0f}' for a, b in ins if a < c['b'] and b > c['a']]
            print(f"  {c['kind']:7s} {c['a']:6.1f}-{c['b']:6.1f} ({c['b'] - c['a']:.1f} s) {len(c['items'])} éléments {'⚠ chevauche un insert ' + str(ov) if ov else ''}")
        for p in P['prompts']: print(f"  message {p['a']:6.1f} {p['text'][:50]!r}")
        print('  parties :', [(t, round(a)) for t, a in P['chaps']])
        print('  ✗ ancres introuvables :' if P['errs'] else '  ✓ toutes les ancres trouvées', P['errs'] or '')
