"""Aide au montage « affiche vivante » (famille D du look book, moteur affiche.html). Une phrase = une scène, les temps viennent de la voix.

  from affiche_lib import *
  F = Affiche('work/words.json')                        # ou Affiche() sans voix : on donne t= à chaque scène
  F.scene('Une marque / a besoin / *d’histoire* / +pas de bruit+', 'affiche', objets=[O('fusee', y=.66, couleur=1)])
  F.ecrire('../proj/affiche.json')                      # écrit aussi ../proj/affiche_sfx.json (bruitages)

Dans une phrase :  / = à la ligne.  texte simple = petit ;  *géant* ;  +gros et noir+ ;  #couleur de la marque# ;  [encadré, avec le curseur] ;
=surligné= ;  {étiquette noire} ;  &écriture à la main& ;  ~barré~ ;  ^en contour^ ;  _italique_.   '@mot' dans un réglage = le moment où ce mot est dit (comme cine_lib).
Toutes les scènes, les objets et les passages : references/affiche.md
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cine_lib import Film, MOTS, _n, mots
GESTES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'objets', 'gestes', 'gestes.json')))
OBJETS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'objets', 'tailles.json')))
SIGNES = {'*': 'g', '+': 'n', '#': 'a', '=': 's', '~': 'b', '^': 'o', '_': 'i', '&': 'v'}
TOURS = ('montre', 'trophee', 'colis', 'telephone')
CHOSES = 'affiche teles faisceau marches autour loupe accolade voyage bandes bascule ruban pastille verre manege classeur cercles ciseaux podium deplie zero lot tampon fleche sol bouton contact ailes foule calendrier ardoise echo photo bandeaux voile viseur mots croquis bonhomme relie boucle chaine cases volet releve recherche tableau chiffre valide profil'.split()
PASSAGES = 'coupe fouet flou zoom pousse monte vrille chevron blocs anneaux bande iris pellicule eclair recul diagonale'.split()

AVANCE = dict(coupe=0, eclair=0, recul=0, diagonale=.3, pousse=.3, monte=.3, iris=.3, anneaux=.3, bande=.3, vrille=.25, flou=.25, chevron=.3, blocs=.25, pellicule=.3)   # les objets partent un peu avant le passage : jamais d'image vide

GARDE = set('valide coche croix refuse attention interdit stop question exclamation fleche-haut fleche-bas fleche-droite eclair flamme etincelles courbe-hausse courbe-baisse barres medaille-or medaille-argent medaille-bronze couronne fcfa pourcent recyclage goutte'.split())

def O(n, x=None, y=None, s=None, **k):
    """un objet : O('fusee', x, y (centre, de 0 à 1), s (taille en pixels), r=angle, de='gauche|droite|haut|bas|coin', zoom=1, tour=1, t='@mot', couleur=1 ou 'marque', dessous=1)"""
    if not re.search(r'[./]', n) and n not in OBJETS: sys.exit(f'✗ objet inconnu : {n} (cherche avec : python3 scripts/objets.py {n})')
    if k.get('tour') and n not in TOURS: sys.exit(f'✗ tour=1 marche seulement avec : {", ".join(TOURS)}')
    if n in GARDE: k.setdefault('couleur', 1)   # un signe garde ses couleurs
    return dict(n=n, **{a: b for a, b in dict(x=x, y=y, s=s).items() if b is not None}, **k)

class Affiche(Film):
    def __init__(self, words=None, acc='#f0642b', acc2='#0d4aa6', fond='papier', police=None, marque=None, coin=None, entree=None, couleurs=False, ombre=None, sortie=None, estime=None, **k):
        super().__init__(words, acc, estime, **k); self.fond = fond
        self.opt = {a: b for a, b in dict(acc2=acc2, police=police, marque=marque, coin=coin, entree=entree, couleurs=couleurs, ombre=ombre, sortie=sortie or ('efface' if police == 'magazine' else None)).items() if b}
    def lignes(self, phrase, k, r):
        """découpe la phrase en lignes et en morceaux stylés, et prend leurs temps dans la voix"""
        nu = re.sub(r'[*+#=~^_&{}\[\]|]', ' ', phrase).replace(' / ', ' ').replace('/', ' ')
        if self.libre and MOTS(nu):
            if 't' not in r: sys.exit(f'✗ scène « {k} » sans voix : donne son début avec t=')
            z = r['t'] + r.pop('attend', .05)
            for w in MOTS(nu):
                d = .1 + .03 * len(w); self.W.append([w, round(z, 2), round(z + d, 2)]); z += d + (.2 if w[-1] in '.?!,:' else .02)
        L, i0 = [], self.i
        for lg in re.split(r'\s*/\s*', phrase):
            out = []; st = 'p'
            for part in re.split(r'([*+#=~^_&{}\[\]])', lg):
                if part in SIGNES: st = 'p' if st == SIGNES[part] else SIGNES[part]; continue
                if part in ('[', ']', '{', '}'): st = {'[': 'c', '{': 'e'}.get(part, 'p'); continue
                m = []
                for w in part.split():
                    if not re.search(r'[^\W_]', w):
                        if m: m[-1][0] += '\u00a0' + w
                        elif out: out[-1]['m'][-1][0] += '\u00a0' + w
                        continue
                    if self.i >= len(self.W): sys.exit(f'✗ plus de mots dans la voix à « {w} » ({k})')
                    v = self.W[self.i]
                    if _n(v[0]) != _n(w): sys.exit(f'✗ scène « {k} » : la phrase dit « {w} », la voix dit « {v[0]} » ({v[1]} s). Lance aligne.py ou corrige la phrase.')
                    m.append([w, v[1], v[2]]); self.i += 1
                if m: out.append(dict(k=st, m=m))
            if out: L.append(out)
        return L, self.W[i0:self.i]
    def scene(self, phrase, k='affiche', th=None, tr=None, legende=True, **r):
        """legende=False : la voix dit la phrase mais elle ne s'écrit pas"""
        if k not in CHOSES: sys.exit(f'✗ scène inconnue : {k} ({", ".join(CHOSES)})')
        if tr and tr not in PASSAGES: sys.exit(f'✗ passage inconnu : {tr} ({", ".join(PASSAGES)})')
        i0 = self.i; L, ws = self.lignes(phrase, k, r) if phrase else ([], [])
        if k == 'voyage':
            E = []
            for q, e in enumerate(r['etapes']):
                e = dict(e); ph = e.pop('phrase', '')
                if self.libre and 't' not in e and q: sys.exit('✗ voyage sans voix : donne t= à chaque étape')
                if self.libre and not q: e.setdefault('t', r['t'])
                le, we = self.lignes(ph, k, e) if ph else ([], [])
                e['lignes'] = le; e.setdefault('t', we[0][1] - .14 if we else None); e.setdefault('xy', [[0, 0], [1.1, 0], [1.1, 1.1], [2.2, 1.1], [2.2, 0], [3.3, 0], [3.3, 1.1]][q % 7])
                if e['t'] is None: sys.exit('✗ voyage : une étape sans phrase a besoin de t=')
                e['_w'] = we; E.append(e)
            r['etapes'] = E; ws = self.W[i0:self.i]
        t = r.pop('t', None)
        if t is None:
            if not ws: sys.exit(f'✗ scène « {k} » sans phrase : donne son début avec t=')
            t = ws[0][1] - .14
        s = dict(t=round(max(0, t), 2) if self.S else 0, k=k, th=th or ('blanc' if k == 'contact' else self.fond), tr=tr or 'fouet', lignes=L if legende else [], _w=ws, **r)
        if k == 'voyage': s['etapes'][0]['t'] = s['t']
        self.S.append(s); return s
    def _res(self, o, s):
        if isinstance(o, dict) and '_w' in o and o is not s: o = dict(o); s = dict(k=s['k'], _w=o.pop('_w') or s['_w'])
        if isinstance(o, dict): return {k: (v if k in ('lignes', '_w') else self._res(v, s)) for k, v in o.items()}
        return super()._res(o, s)
    def ecrire(self, path, fin=1.6, bruits=True, **k):
        if self.i < len(self.W): print(f'⚠ {len(self.W) - self.i} mots de la voix sans scène, à partir de « {self.W[self.i][0]} »')
        D = round(max(self.W[-1][2] if self.W else 0, self.S[-1]['t']) + fin + .049, 1); out = []
        for i, s in enumerate(self.S):
            w = s['_w']; s = {a: (self._res(b, dict(k=s['k'], _w=w)) if a not in ('lignes', '_w') else b) for a, b in s.items()}
            s['e'] = self.S[i + 1]['t'] if i + 1 < len(self.S) else D + .1
            if s['e'] - s['t'] < .5: sys.exit(f"✗ scène « {s['k']} » à {s['t']} s : trop courte ({s['e'] - s['t']:.2f} s)")
            s.pop('_w'); s['d'] = AVANCE.get(s['tr'], .15) if i else 0; out.append(s)
        base = os.path.dirname(os.path.abspath(path)); manque = set()
        def voir(o, c=''):
            if isinstance(o, str):
                if re.search(r'\.(png|jpe?g|webp|svg)$', o, re.I):
                    if not o.startswith('/') and not os.path.exists(os.path.join(base, o)): manque.add(o)
                elif c in ('n', 'objet') and o not in OBJETS: sys.exit(f'✗ objet inconnu : {o} ({", ".join(OBJETS)})')
            elif isinstance(o, dict): [voir(x, y) for y, x in o.items()]
            elif isinstance(o, list): [voir(x, c) for x in o]
        for s in out:
            if s['k'] == 'bonhomme' and s.get('pose') != 'serre':
                for b in (s.get('qui') or [s]):
                    q = b.get('pose', 'repos'); q = q if re.match('(homme|femme)-', q) else ('femme-' if b.get('femme') else 'homme-') + q
                    if q not in GESTES: sys.exit(f"✗ pose inconnue : {q} ({', '.join(x for x in GESTES if x[:5] == q[:5])})")
        voir(out); voir(self.opt.get('marque') or {}, '')
        if manque: sys.exit('✗ images introuvables dans proj/ : ' + ', '.join(sorted(manque)))
        cfg = dict(engine='affiche.html', width=1080, height=k.pop('height', 1920), fps=30, duration=D, acc=self.acc, **self.opt, scenes=out, **k)
        json.dump(cfg, open(path, 'w'), ensure_ascii=False); json.dump(sons(out) if bruits else [], open(re.sub(r'\.json$', '_sfx.json', path), 'w'))
        lent = [f"{s['k']} à {s['t']:.1f} s ({s['e'] - s['t']:.1f} s)" for s in out[:-1] if s['e'] - s['t'] > 5 and s['k'] != 'voyage']
        if lent: print('⚠ scènes longues (plus de 5 s), à couper en deux : ' + ', '.join(lent))
        print(f'{len(out)} scènes, {D} s'); return cfg

def sons(S):
    """bruitages posés d'après ce qui bouge à l'image"""
    ev = []; a = lambda t, n, d=-6: ev.append([round(max(0, t), 2), n, d])
    def titre(L):
        for lg in L:
            for g in lg:
                t0 = g['m'][0][1] - .1
                if g['k'] in 'pi': [a(w[1] - .06, 'tic', -5) for w in g['m']]
                elif g['k'] in 'gnas': a(t0 + .04, 'pop', -10)
                elif g['k'] == 'c': [a(t0 - .2 + q * .09, 'tic', -9) for q in range(6)]; a(g['m'][-1][2], 'clic', -4)
                elif g['k'] == 'b': a(g['m'][-1][2] + .15, 'whoosh', -6)
    def objs(l, t0, pas=.22):
        for i, o in enumerate(l or []):
            if isinstance(o, dict): t = o.get('t', t0 + i * pas); a(t + .05, 'pop' if o.get('zoom') or o.get('tour') else 'whoosh', -5 if o.get('zoom') else -7); o.get('tour') and [a(t + .15 + q * .16, 'tic', -4 - q) for q in range(7)]
    it = lambda s, d, p, n='pop', v=-3: [a(x.get('t', s['t'] + d + q * p) if isinstance(x, dict) else s['t'] + d + q * p, n, v) for q, x in enumerate(s['items'])]
    for i, s in enumerate(S):
        t, k, e = s['t'], s['k'], s['e']
        if i and s['tr'] != 'coupe':
            a(t - .15, 'whoosh', -3)
            if s['tr'] in ('blocs', 'chevron'): a(t + .1, 'whoosh', -7)
            if s['tr'] == 'eclair': a(t, 'ui:mechanical/press', 2)
        t -= s['d']; titre(s['lignes']); objs(s.get('objets'), t + .05)
        if isinstance(s.get('objet'), (dict, str)) and k not in ('lot', 'podium', 'ardoise'): a(t + .1, 'pop', -5)
        if k == 'teles':
            for q, x in enumerate(s['items']): z = x.get('t', t + .6 + q * .7); a(t + .1 + q * .13, 'clic', -9); a(z, 'ui:mechanical/press', 3); a(z + .14, 'tic', -4)
        elif k == 'faisceau': a(t + .4, 'whoosh', -5)
        elif k == 'marches': it(s, .3, .6, 'whoosh', -8); it(s, .62, .6)
        elif k == 'autour': it(s, .6, .55); s.get('cercle') and a(t + .3, 'whoosh', -9)
        elif k == 'loupe': a(t + .35, 'whoosh', -6); a(t + 1.1, 'whoosh', -8)
        elif k == 'accolade': it(s, .15, .4); b = s['bout'].get('t', e - 1.6); a(b - .5, 'whoosh', -7); a(b, 'ding', -3)
        elif k == 'voyage':
            for q, x in enumerate(s['etapes']): q and a(x['t'] - .35, 'whoosh', -3); titre(x['lignes']); objs(x.get('objets'), x['t'] + .1, .2)
        elif k == 'bandes': it(s, .5, .6, 'clic', -3)
        elif k == 'bascule': z = s.get('penche', t + 1.2); a(z + .1, 'whoosh', -3); a(z + .5, 'ui:mechanical/press', 4)
        elif k == 'ruban': a(t + .45, 'whoosh', -3)
        elif k == 'pastille': a(t + .05, 'pop', -4); [a(t + .6 + q * .45, 'tic', -5) for q in range(int((e - t - .7) / .45))]
        elif k == 'verre': a(t + .1, 'whoosh', -5); it(s, .7, .5, 'clic', -1)
        elif k == 'manege': a(t + .35, 'whoosh', -4); [a(t + .5 + q * .3, 'tic', -9) for q in range(int((e - t - .6) / .3))]
        elif k == 'classeur': n = max(8, len(s['images'])); z = s.get('fin', e - .7); [a(t + .35 + (z - t - .35) * (q + .5) / (n - 1), 'tic', -2) for q in range(n - 1)]
        elif k == 'cercles': it(s, .2, .4, 'whoosh', -8); a(s.get('uni', t + .2 + .4 * (len(s['items']) - 1) + .7), 'ding', 0)
        elif k == 'ciseaux': z = s.get('coupe', t + 1.1); a(t + .1, 'whoosh', -6); a(z - .05, 'ui:mechanical/press', 5); a(z + .1, 'whoosh', -5)
        elif k == 'podium':
            n = len(s['items']); T = [x.get('t', t + .2 + (n - 1 - q) * .4) for q, x in enumerate(s['items'])]
            for z in T: a(z + .15, 'pop', -2)
            a(T[0] + .9, 'ding', 1)
        elif k == 'deplie': z = s.get('ouvre', t + .5); a(t + .1, 'whoosh', -6); a(z + .1, 'whoosh', -5); a(z + .4, 'whoosh', -6); a(z + .8, 'clic', -4)
        elif k == 'zero': a(t + .08, 'pop', -1); a(s.get('plonge', e - .55) + .2, 'whoosh', 0)
        elif k == 'lot': [a(t + .05 + q * .03, 'tic', -9) for q in range(0, 15, 2)]; z = s.get('saute', t + 1.3); a(z, 'whoosh', -5); a(z + .4, 'ding', -2)
        elif k == 'tampon': a(t + .1, 'whoosh', -6); z = s.get('tampon', t + 1); a(z - .02, 'ui:mechanical/press', 6); a(z + .05, 'clic', 0)
        elif k == 'fleche': z = s.get('trace', t + .7); a(z + .1, 'whoosh', -6); a(z + .65, 'pop', -1)
        elif k == 'sol': a(t + .1, 'whoosh', -5); a(t + .75, 'ui:mechanical/press', 2)
        elif k == 'bouton': a(t + .15, 'pop', -3); a(s.get('clic', e - 1.2), 'ui:mechanical/press', 5); a(s.get('clic', e - 1.2) + .15, 'ding', -2)
        elif k == 'contact': a(t + .1, 'whoosh', -7); a(t + .4, 'whoosh', -5); s.get('bouton') and a(t + .85, 'pop', -2); a(t + 1.1, 'whoosh', -7); [a(t + 1.3 + q * .18, 'tic', -3) for q in range(len(s.get('items', [])))]
        elif k == 'ailes': [a(t + .3 + q * .285, 'whoosh', -12) for q in range(int((e - t - .3) / .285))]; s.get('part') and a(s['part'] + .1, 'whoosh', -1)
        elif k == 'foule': a(t + .15, 'whoosh', -7); [a(t + .4 + q * .13, 'pop', -12) for q in range(6)]
        elif k == 'calendrier': z = s.get('fin', e - .8); n = min(9, abs(s.get('a', 30) - s.get('de', 1)) + 1); [a(t + .55 + (z - t - .55) * (q + .5) / max(1, n - 1), 'tic', -1) for q in range(n - 1)]; a(z, 'ding', -1)
        elif k == 'ardoise': it(s, 1.05, .55, 'clic', -2); [a(x.get('t', t + .7 + q * .55) + z * .1 if isinstance(x, dict) else t + .7 + q * .55 + z * .1, 'tic', -8) for q, x in enumerate(s['items']) for z in range(4)]
        elif k == 'echo': [a(s.get('moment', t + .15) + q * .11, 'pop', -4 - q * 3) for q in range(s.get('fois', 4))]
        elif k == 'photo': a(t + .1, 'whoosh', -4); s.get('soleil', 1) and not s.get('plein') and a(t + .4, 'pop', -5)
        elif k == 'bandeaux': it(dict(s, items=s['images']), .25, .42, 'whoosh', -5)
        elif k == 'viseur': d = (e - s['t'] - .4) / len(s['items']); it(s, .1, d, 'ui:mechanical/press', 1)
        elif k == 'mots': d = (e - s['t'] - .7) / len(s['items']); it(s, .1, d, 'clic', -3)
        elif k == 'croquis':
            for q, x in enumerate(s['dessin'] if isinstance(s['dessin'], list) else [s['dessin']]): z = x.get('t', t + .15 + q * .5) if isinstance(x, dict) else t + .15 + q * .5; [a(z + w * .12, 'tic', -5 - w % 3) for w in range(10)]
        elif k == 'bonhomme': a(t + .1, 'whoosh', -4); a(t + .5, 'pop', -4); s.get('panneau') and a(s['panneau'].get('t', t + .5) + .1, 'ding', -3)
        elif k == 'relie': [a(t + .4 + q * .07, 'tic', -6) for q in range(8)]; it(s, .75, .28)
        elif k == 'boucle': it(s, .3, .45)
        elif k == 'chaine': it(s, .2, .55, 'clic', -1)
        elif k == 'cases': a(t + .1, 'whoosh', -6); it(s, .45, .5, 'clic', -1)
        elif k == 'volet': z = s.get('bouge', t + .6); a(z - .2, 'whoosh', -2); a(z + .3, 'clic', -2); s.get('fin') and a(s['fin'], 'whoosh', -2)
        elif k == 'releve': a(t + .5, 'whoosh', -7); it(s, .85, .5, 'ding', -5)
        elif k == 'recherche': z = s.get('tape', t + .5); n = len(s['mot']); d = min(2, .075 * n + .35); a(t + .1, 'whoosh', -5); [a(z + d * q / n, 'tic', -2) for q in range(n)]; a(z + d, 'pop', -4); s.get('choix') is not None and a(z + d + 1.35, 'clic', 0)
        elif k == 'tableau': a(t + .1, 'whoosh', -4); [a(t + .5 + q * .09, 'tic', -4) for q in range(len(s.get('barres', [0] * 6)))]; a(t + 1.5, 'ding', -4)
        elif k == 'chiffre': z = s.get('moment', t + .1); a(z + .08, 'ui:mechanical/press', 5); [a(z + .45 + q * .28, 'pop', -4) for q in range(len(s.get('mots', [])))]
        elif k == 'valide': z = s.get('coche', t + .6); a(t + .1, 'pop', -4); a(z, 'whoosh', -5); a(z + .2, 'ding', 1)
        elif k == 'profil': a(t + .1, 'pop', -4); [a(t + .5 + q * .16, 'clic', -4) for q in range(len(s['images']))]; [a(t + .5 + q * .12, 'tic', -7) for q in range(int((e - t - 1) / .12))]
    T = sorted(x[0] for x in ev) + [S[-1]['e']]      # l'image bouge encore mais plus rien ne sonne : un petit tic discret
    for x, y in zip([0] + T, T):
        if y - x > 1.15: n = int((y - x) / .75); [a(x + (y - x) * (q + 1) / (n + 1), 'tic', -3) for q in range(n)]
    ev.sort(key=lambda e: e[0]); out = []
    for e in ev:
        if not out or e[0] - out[-1][0] > .05: out.append(e)
        elif e[2] > out[-1][2] and e[1] != 'tic': out[-1] = e
    return out
