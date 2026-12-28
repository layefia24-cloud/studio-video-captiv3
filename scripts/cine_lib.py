"""Aide au montage « cinéma » (famille C du look book, moteur cine.html). On écrit la vidéo comme une liste de phrases :
chaque phrase est une scène, et les temps viennent tout seuls de la voix.

  from cine_lib import *
  F = Film('work/words.json')                          # ou Film(estime='texte complet') sans voix
  F.scene('Ton client fait défiler *vidéo après vidéo*', 'espace', mots=['Vidéo 1', 'Vidéo 2'])
  F.scene('Aujourd’hui, tu écris *une phrase*| et Claude *la monte*', 'demande', clic='@phrase', …)
  F.ecrire('../proj/film.json')                        # écrit aussi ../proj/film_sfx.json (bruitages)

Dans une phrase : *mot-clé* = en très grand ; | = la légende repart à zéro.
Dans un réglage : '@mot' = le moment où ce mot est dit ('@mot~2' = 2e fois dans la scène, '@mot+0.3' = 0,3 s après,
'@mot>' = quand il finit de le dire). Toutes les scènes et leurs réglages : references/cinema.md
"""
import json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dyn_lib import mots, _n

CLAIRS = {'espace': 'creme', 'mosaique': 'blanc', 'demande': 'degrade', 'armee': 'nuit', 'viseur': 'photo', 'photo': 'photo', 'lampe': 'photo',
          'cadre': 'photo', 'ligne': 'blanc', 'egal': 'creme', 'ordi': 'nuit', 'chute': 'noir', 'retourne': 'creme', 'plan': 'points', 'appli': 'creme',
          'badge': 'creme', 'epingle': 'creme', 'seul': 'photo', 'fiche': 'blanc', 'code': 'code', 'vide': 'blanc',
          'sort': 'pop', 'pop': 'pop', 'pastilles': 'pop', 'logo': 'pop', 'pile': 'pop', 'demoapp': 'ciel', 'duo': 'ciel',
          'mot': 'noir', 'annees': 'creme', 'passe': 'pop', 'rentre': 'pop', 'discute': 'creme', 'page': 'photo', 'signe': 'degrade'}
TR = {'code': 'zoom', 'lampe': 'coupe', 'cadre': 'coupe', 'chute': 'coupe', 'ligne': 'flou', 'ordi': 'cote', 'photo': 'fouet', 'badge': 'coupe', 'fiche': 'flash', 'pop': 'coupe', 'logo': 'coupe', 'demoapp': 'flou', 'duo': 'flou', 'mot': 'coupe', 'rentre': 'coupe', 'page': 'zoom'}
NU = lambda s: re.sub(r'[bovrgcx]\[((?:[^\]]|\](?=\]))*)\]', r'\1', s)
MOTS = lambda s: [w for w in s.split() if re.search(r'[^\W_]', w)]

class Film:
    def __init__(self, words=None, acc='#f5911e', estime=None, corr=None, fusions=()):
        self.acc, self.S, self.i, self.libre = acc, [], 0, not (words or estime)
        if estime:                       # sans voix : temps de lecture estimés
            t = .3; self.W = []
            for w in MOTS(estime):
                d = .16 + .055 * len(w); self.W.append([w, round(t, 2), round(t + d, 2)]); t += d + (.35 if w[-1] in '.?!' else .15 if w[-1] in ',:;' else .03)
        elif not words: self.W = []      # sans voix : on donne t= à chaque scène, et sa phrase (s'il y en a une) s'écrit au rythme de la lecture
        else: self.W = mots(words, fusions, corr)
    def scene(self, phrase, k, th=None, tr=None, legende=True, **r):
        """phrase : les mots dits pendant la scène, dans l'ordre de la voix ; legende=False : ils ne s'affichent pas en haut"""
        caps, i0 = [], self.i
        if self.libre and MOTS(phrase):
            if 't' not in r: sys.exit(f'✗ scène « {k} » sans voix : donne son début avec t=')
            z = r['t'] + r.pop('attend', .15)
            for w in MOTS(re.sub(r'[*|]', ' ', phrase)):
                d = .14 + .045 * len(w); self.W.append([w, round(z, 2), round(z + d, 2)]); z += d + (.25 if w[-1] in '.?!,:' else .02)
        for bloc in phrase.split('|'):
            g = dict(p=[], g=[]); gros = False
            for part in re.split(r'(\*)', bloc):
                if part == '*': gros = not gros; continue
                buf = ''
                for w in part.split():
                    if not re.search(r'[^\W_]', w):         # ponctuation seule : collée au mot d'avant
                        z = g['g'] if g['g'] else g['p']
                        if z: z[-1][0] += '\u00a0' + w
                        continue
                    if self.i >= len(self.W): sys.exit(f'✗ plus de mots dans la voix à « {w} » ({k})')
                    v = self.W[self.i]
                    if _n(v[0]) != _n(w): sys.exit(f'✗ scène « {k} » : la phrase dit « {w} », la voix dit « {v[0]} » ({v[1]} s). Lance aligne.py ou corrige la phrase.')
                    if not gros and g['g']: caps.append(g); g = dict(p=[], g=[])   # du petit texte après un mot-clé : nouvelle légende
                    g['g' if gros else 'p'].append([w, v[1], v[2]]); self.i += 1
            if g['p'] or g['g']: caps.append(g)
        for g in caps:
            m = (g['g'] or g['p'])[-1]; m[0] = re.sub(r'[.,;]+$', '', m[0])
            for c in ('col', 'serif', 'taille', 'entree'):
                if g['g'] and c in r: g[c] = r[c]
        ws = self.W[i0:self.i]
        t = r.pop('t', None)
        if t is None:
            if not ws: sys.exit(f'✗ scène « {k} » sans phrase : donne son début avec t=')
            t = ws[0][1] - .14
        for c in ('col', 'serif', 'taille'):
            if caps and any(g['g'] for g in caps) and k not in ('appli', 'badge', 'egal', 'mot', 'annees', 'page', 'logo'): r.pop(c, None)
        s = dict(t=round(max(0, t), 2) if self.S else 0, k=k, th=th or CLAIRS[k], tr=tr or TR.get(k, 'fouet'), caps=caps if legende else [], _w=ws, **r)
        self.S.append(s); return s
    def _t(self, v, s):
        m = re.fullmatch(r'@(.+?)(~\d+)?(>)?([+-][\d.]+)?', v)
        if not m: return v
        n = int((m[2] or '~1')[1:]); hits = [w for w in s['_w'] if _n(w[0]) == _n(m[1]) or (_n(w[0]).startswith(_n(m[1])) and len(_n(m[1])) > 3)]
        if len(hits) < n: sys.exit(f"✗ « {v} » : mot absent de la scène « {s['k']} »")
        return round(hits[n - 1][2 if m[3] else 1] + float(m[4] or 0), 2)
    def _res(self, o, s):
        if isinstance(o, str): return self._t(o, s) if o.startswith('@') and len(o) > 1 and s.get('_w') else o
        if isinstance(o, list): return [self._res(x, s) for x in o]
        if isinstance(o, dict): return {k: (v if k in ('caps', '_w', 'texte_brut') else self._res(v, s)) for k, v in o.items()}
        return o
    def ecrire(self, path, fin=1.6, bruits=True, **k):
        if self.i < len(self.W): print(f'⚠ {len(self.W) - self.i} mots de la voix sans scène, à partir de « {self.W[self.i][0]} »')
        D = round(max(self.W[-1][2] if self.W else 0, self.S[-1]['t']) + fin, 2); out = []
        for i, s in enumerate(self.S):
            s = self._res(s, s); s['e'] = self.S[i + 1]['t'] if i + 1 < len(self.S) else D + .1
            if s['k'] == 'code': self._code(s)
            out.append(s)
        ev = sons(out) if bruits else []
        for s in out: s.pop('_w')
        H = k.pop('height', 1920)
        cfg = dict(engine='cine.html', width=1080, height=H, fps=30, duration=D, acc=self.acc, scenes=out, **k)
        json.dump(cfg, open(path, 'w'), ensure_ascii=False); json.dump(ev, open(re.sub(r'\.json$', '_sfx.json', path), 'w'))
        base = os.path.dirname(os.path.abspath(path)); manque = set()
        def voir(o):
            if isinstance(o, str):
                if re.search(r'\.(png|jpe?g|webp|svg)$', o, re.I) and not o.startswith('/') and not os.path.exists(os.path.join(base, o)): manque.add(o)
            elif isinstance(o, (list, dict)): [voir(x) for x in (o.values() if isinstance(o, dict) else o)]
        voir(out)
        if manque: sys.exit('✗ images introuvables dans proj/ : ' + ', '.join(sorted(manque)))
        lent = [f"{s['k']} à {s['t']:.1f} s ({s['e'] - s['t']:.1f} s)" for s in out[:-1] if s['e'] - s['t'] > (10 if s['k'] == 'demoapp' else 5)]
        if lent: print('⚠ scènes longues (plus de 5 s), à couper en deux : ' + ', '.join(lent))
        print(f'{len(out)} scènes, {D} s'); return cfg
    def _code(self, s):
        """lignes dites par la voix (dit=True, ou toute ligne sans < et sans fixe) : tapées au rythme des mots ; les autres : vite, juste avant"""
        L = [dict(s=l) if isinstance(l, str) else dict(l) for l in s['lignes']]; j = 0; w = s['_w']
        for l in L:
            nu = NU(l['s'])
            if l.get('fixe') or s.get('fixe'): continue
            if not w: l.pop('dit', 0); continue          # sans voix : tout se tape à la suite
            if l.pop('dit', not re.match(r'\s*[<)\](}]', nu) and bool(nu.strip())) and 't0' not in l:
                n = 0; dits = [_n(x) for x in MOTS(nu)]
                j += next((q for q in range(5) if dits and j + q < len(w) and _n(w[j + q][0]) == dits[0]), 0)   # mots dits mais pas écrits
                while n < len(dits) and j + n < len(w) and _n(w[j + n][0]) == dits[n]: n += 1
                if n: l['t0'], l['t1'] = round(w[j][1] - .1, 2), round(w[j + n - 1][2] - .05, 2); j += n
                elif nu.strip(): print(f'⚠ code : « {nu} » n’est pas dit par la voix à cet endroit')
        p = s['t'] + .02
        for i, l in enumerate(L):
            if 't0' in l: p = l['t1']; continue
            if l.get('fixe') or s.get('fixe'): continue
            nx = next((x['t0'] for x in L[i + 1:] if 't0' in x), p + .6); d = min(.22, max(.04, (nx - p) * .5)) if w else .05 + .03 * len(NU(l['s'])); l['t0'], l['t1'] = round(p, 2), round(p + d, 2); p += d
        s['lignes'] = L

def _champs(a, ecrans):
    for e in ecrans:
        for b in e.get('blocs', []):
            if not isinstance(b, dict): continue
            if b.get('t0') is not None:
                z = b.get('t1') or b['t0'] + (.9 if b.get('compte') is not None else len(str(b['v'])) * .09)
                [a(b['t0'] + q * .09, 'tic', -8) for q in range(max(1, int((z - b['t0']) / .09)))]
            if isinstance(b.get('on'), (int, float)) and b['on'] is not True: a(b['on'], 'pop', -5)
            if b.get('charge'): a(b.get('fini') or b['charge'] + 1.2, 'ding', 0)

def sons(S):
    """bruitages posés d'après les scènes"""
    ev = []; a = lambda t, n, d=-6: ev.append([round(max(0, t), 2), n, d])
    for i, s in enumerate(S):
        t, k = s['t'], s['k']
        if i and s['tr'] != 'coupe': a(t - .12, 'whoosh', -5)
        for g in s['caps']:
            if g['g']: a(g['g'][0][1] - .03, 'pop', -11)
        if k == 'code':
            for l in s['lignes']:
                if l.get('t0') is None: continue
                n = max(1, min(len(NU(l['s'])), int((l['t1'] - l['t0']) / .085)))
                for q in range(n): a(l['t0'] + (l['t1'] - l['t0']) * q / n, 'tic', -11)
                if l.get('faute'): a(l['faute']['t'], 'clic', -2); a(l['faute']['t'] + .1, 'ding', -7)
            if s.get('recul'): a(s['recul'], 'whoosh', -3); [a(s['recul'] + q * .07, 'tic', -9) for q in range(10)]
            if s.get('terminal'): a(s['terminal']['t'], 'ding', -6)
            if s.get('cases'):
                c = s['cases']; [a(c['t0'] + (c['t1'] - c['t0']) * q / c['n'], 'pop', -6) for q in range(c['n'])]
        elif k == 'demande':
            n = max(1, int((s['clic'] - .4 - s['t']) / .09)); [a(s['t'] + .15 + q * .09, 'tic', -12) for q in range(n)]
            a(s['clic'], 'clic', 0); a(s['clic'] + .15, 'whoosh', -6)
            if s.get('presse'): a(s['presse'], 'clic', 0); a(s['presse'] + .1, 'ding', -5)
        elif k == 'armee':
            s.get('flip') and [a(s['flip'] + q * .11, 'whoosh', -7 - q) for q in range(3)]
            s.get('eteint') and [a(s['eteint'] + q, 'clic', -2) for q in (0, .09, .18)]
        elif k == 'viseur': a(s.get('clic', t + 1), 'ui:mechanical/press', 3); s.get('recul') and a(s['recul'] + .1, 'whoosh', -4)
        elif k == 'photo' and s.get('flash'): [a(x, 'ui:mechanical/press', 3) for x in (s['flash'] if isinstance(s['flash'], list) else [s['flash']])]
        elif k == 'lampe': a(s['allume'], 'ui:mechanical/press', 4); a(s['allume'] + .13, 'clic', -4)
        elif k == 'cadre': a(s.get('serre', t + .35), 'whoosh', -8); a(s.get('serre', t + .35) + .5, 'clic', -4)
        elif k == 'ligne':
            for m in s.get('mots', []): a(m['t'] - .1, 'whoosh', -9)
            if s.get('ouvre'): a(s['ouvre']['t'], 'whoosh', -2)
        elif k == 'egal': [a(m.get('t', t + .15 + q * .16) + .08, 'pop', -4) for q, m in enumerate(s['items']) if isinstance(m, dict)]
        elif k == 'ordi':
            for r in s['ecrans'][1:]: r.get('t') and a(r['t'], 'whoosh', -5)
            s.get('recul') and a(s['recul'] + .1, 'whoosh', -3)
        elif k == 'chute': [a(s['tombe'] + q * .07, 'tic', -4) for q in range(8)]; a(s['tombe'], 'whoosh', -6)
        elif k == 'retourne': a(s['flip'] + .1, 'whoosh', -4); s.get('plonge') and a(s['plonge'] + .1, 'whoosh', -4)
        elif k == 'plan': [a(t + .15 + q * .22, 'tic', -8) for q in range(7)]; [a(s['remplit'] + q * .22 + .25, 'pop', -3) for q in range(3)]
        elif k == 'mosaique': a(t + .3, 'whoosh', -4); a(s.get('arrive', t + .95), 'clic', -6); s.get('retour') and a(s['retour'] + .1, 'whoosh', -4); s.get('plonge') and a(s['plonge'] + .2, 'whoosh', -1)
        elif k == 'appli': [a(t + .35 + q * .12, 'tic', -8) for q in range(7)]; a(s.get('plein', t + 1.5), 'ding', -5)
        elif k == 'badge': a(t + .1, 'whoosh', -4); a(t + .42, 'pop', -4)
        elif k == 'epingle': a(t + .05, 'pop', -4); a(s['clic'], 'clic', 1)
        elif k == 'sort': a(t + .1, 'whoosh', -5); a(s['sort'] + .05, 'pop', 0); s.get('range') and a(s['range'] + .4, 'clic', -3); _champs(a, [s['ecran']])
        elif k == 'pop': [a(e.get('t', t + q * .75), 'pop' if q else 'whoosh', 0 if q else -4) for q, e in enumerate(s['ecrans'])]
        elif k == 'pastilles': a(t + .1, 'whoosh', -5); [a(s.get('tombe', t + .3) + q * .1 + .45, 'pop', -4) for q in range(len(s['items']))]
        elif k == 'logo': [a(t + .1 + q * .05, 'tic', -5) for q in range(len(s['nom']))]; a(t + .62, 'pop', 1); a(t + .9, 'ding', -5)
        elif k == 'pile':
            [a(o.get('at', t + .1 + q * .22) + .16, 'pop', -2) for q, o in enumerate(s['items'])]
            if s.get('choisi'): a(s['choisi']['t'], 'clic', 0); a(s['choisi']['t'] + .1, 'ding', -5)
        elif k == 'demoapp':
            a(t + .1, 'whoosh', -5); _champs(a, s['ecrans'])
            for g in s.get('gestes', []):
                if g.get('effet') == 'plein': a(g['t'] + .3, 'ding', 1)
                if g.get('sur') is not None: a(g['t'], 'clic', 0)
                if g.get('vers') is not None: a(g['t'] + .16, 'whoosh', -11)
            [a(z['t'] + .1, 'whoosh', -12) for z in s.get('zooms', [])]
        elif k == 'duo': a(t + .12, 'whoosh', -3); s.get('part') and a(s['part'] + .1, 'whoosh', -4)
        elif k == 'seul': a(s['isole'], 'whoosh', -7)
        elif k == 'mot': a(t + .15, 'whoosh', -8); s.get('plonge') and a(s['plonge'] + .25, 'whoosh', 0)
        elif k == 'annees': [a(t + .1 + q * (s['arrive'] - t) / len(s['mots']), 'tic', -3) for q in range(len(s['mots']))]; a(s['arrive'], 'pop', 2)
        elif k == 'passe': a(s['sort'] + .05, 'pop', 0); a(s['passe'] + .05, 'whoosh', -3); a((s.get('pose') or s['passe'] + 1) + .35, 'clic', -2); _champs(a, s['ecrans'])
        elif k == 'rentre': a(t + .1, 'pop', 0); a(s['rentre'] + .1, 'whoosh', -3); [a(x['t'], 'clic', -3) for x in s.get('suite', [])]; _champs(a, [s['ecran']])
        elif k == 'discute':
            for m in s['messages']: a(m['t'], 'pop' if m.get('moi') else 'ding', -3)
        elif k == 'page': [a(t + .3 + q * .15, 'tic', -7) for q in range(4)]; s.get('defile') and [a(s['defile'] + .15, 'whoosh', -4)] + [a(s['defile'] + .8 + q * .3, 'pop', -9) for q in range(min(4, len(s.get('bas', {}).get('cartes', []))))]
        elif k == 'signe': b = s.get('fini') or s['signe'] + 1.1; [a(s['signe'] + q * .08, 'tic', -12) for q in range(int((b - s['signe']) / .08))]; a(b + .15, 'ding', 1)
    ev.sort(key=lambda e: e[0]); out = []
    for e in ev:
        if not out or e[0] - out[-1][0] > .05: out.append(e)
        elif e[2] > out[-1][2] and e[1] != 'tic': out[-1] = e
    return out
