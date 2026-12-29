"""Aide au montage « studio premium » (famille K du look book, moteur studio.html), en vidéo longue 16:9 comme en vidéo courte 9:16.
Une phrase = une scène, les temps viennent de la voix.

  from studio_lib import *
  F = Studio('work/words.json', format='16:9', acc='#c9643b', fond='charbon')     # ou Studio() sans voix : on donne t= à chaque scène
  F.scene('Ton client décide / en *trois secondes*', 'titre')
  F.scene('Première étape : *le regard*', 'chapitre', n=1, tr='lumiere')
  F.ecrire('../proj/film.json')                         # écrit aussi ../proj/film_sfx.json (bruitages)

Dans une phrase :  / = à la ligne.  texte simple = fin ;  *mot fort, en couleur* ;  +gras+ ;  #gras en couleur# ;  =dans un cadre= ;  [dans un cadre vif] ;
{petite étiquette} ;  _italique élégant_ ;  &écriture à la main& ;  ~barré~ ;  ^en contour^.   '@mot' dans un réglage = le moment où ce mot est dit.
Toutes les scènes, les fonds, les passages et les règles de montage : references/studio.md
"""
import colorsys, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from affiche_lib import Affiche, O, OBJETS
CHOSES = 'titre chapitre parcours carrousel schema cles anneau colonnes seuil jetons reseau fenetre recu prix phases courbe parts cible cinema citation visage mur collage eclats compte'.split()
FONDS = 'rideau nuages charbon creme blanc plein'.split()
PASSAGES = 'zoom lumiere glisse plonge coupe'.split()
AVANCE = dict(coupe=0, zoom=.08, lumiere=.05, glisse=.3, plonge=.3)
FORMATS = {'16:9': (1920, 1080), '9:16': (1080, 1920), '4:5': (1080, 1350), '1:1': (1080, 1080)}
BESOIN = dict(parcours='items', carrousel='items', schema='image items', cles='items', anneau='images', colonnes='items', seuil='items', jetons='items', reseau='coeur', fenetre='items', recu='items total', prix='prix',
              phases='items', courbe='points', parts='items', cible='image', cinema='image', citation='qui', mur='images', collage='sujet mot', eclats='items', compte='n')
LIM = dict(parcours=(2, 7), cles=(2, 6), colonnes=(2, 5), seuil=(2, 4), jetons=(2, 4), phases=(2, 4), schema=(1, 4), fenetre=(2, 8), recu=(2, 8), parts=(2, 3), carrousel=(2, 8))
MEDIAS = ('page', 'texte', 'video', 'graphe')

def accent(photo, n=3):
    """les couleurs fortes d'une photo (vêtement, lampe, mur…), de la plus présente à la moins présente : accent('../proj/i/moi.jpg')[0]"""
    from PIL import Image
    im = Image.open(photo).convert('RGB'); im.thumbnail((160, 160)); tas = {}
    for r, g, b in im.getdata():
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s < .35 or v < .25: continue
        if .03 < h < .11 and s < .68: continue          # la peau n'est pas une couleur d'accent
        q = tas.setdefault(int(h * 18), []); q.append((s * v, r, g, b))
    out = []
    for q in sorted(tas.values(), key=lambda q: -sum(x[0] for x in q))[:n]:
        q.sort(reverse=True); q = q[:max(1, len(q) // 3)]; out.append('#%02x%02x%02x' % tuple(sum(x[i] for x in q) // len(q) for i in (1, 2, 3)))
    if not out: sys.exit(f'✗ {photo} : pas de couleur forte, donne acc= toi-même')
    return out

class Studio(Affiche):
    def __init__(self, words=None, format='9:16', acc='#c9643b', fond='charbon', marque=None, entree=None, deco=None, estime=None, **k):
        super().__init__(words, acc, fond=fond, estime=estime, **k)
        if format not in FORMATS: sys.exit(f'✗ format inconnu : {format} ({", ".join(FORMATS)})')
        if not re.fullmatch('#[0-9a-fA-F]{6}', acc): sys.exit(f'✗ acc doit être une couleur comme #c9643b, pas « {acc} »')
        self.w, self.h = FORMATS[format]; self.opt = {a: b for a, b in dict(marque=marque, entree=entree, deco=deco).items() if b is not None}
    def scene(self, phrase, k='titre', th=None, tr=None, legende=True, **r):
        """legende=False : la voix dit la phrase mais elle ne s'écrit pas"""
        if k not in CHOSES: sys.exit(f'✗ scène inconnue : {k} ({", ".join(CHOSES)})')
        if tr and tr not in PASSAGES: sys.exit(f'✗ passage inconnu : {tr} ({", ".join(PASSAGES)})')
        if (th or self.fond) not in FONDS: sys.exit(f'✗ fond inconnu : {th or self.fond} ({", ".join(FONDS)})')
        for c in BESOIN.get(k, '').split():
            if c not in r: sys.exit(f'✗ la scène « {k} » a besoin de {c}=')
        if k in LIM and not LIM[k][0] <= len(r['items']) <= LIM[k][1]: sys.exit(f"✗ la scène « {k} » prend de {LIM[k][0]} à {LIM[k][1]} éléments, pas {len(r['items'])}")
        if k == 'visage' and not (r.get('image') or r.get('video')): sys.exit('✗ la scène « visage » a besoin de image= ou video=')
        if k == 'cible' and not (r.get('boite') or r.get('cibles')): sys.exit('✗ la scène « cible » a besoin de boite=[x, y, largeur, hauteur] (de 0 à 1)')
        i0 = self.i; L, ws = self.lignes(phrase, k, r) if phrase else ([], [])
        t = r.pop('t', None)
        if t is None:
            if not ws: sys.exit(f'✗ scène « {k} » sans phrase : donne son début avec t=')
            t = ws[0][1] - .14
        s = dict(t=round(max(0, t), 2) if self.S else 0, k=k, th=th or self.fond, tr=tr or 'zoom', lignes=L if legende else [], _w=ws, **r)
        self.S.append(s); return s
    def ecrire(self, path, fin=1.6, bruits=True, **k):
        if self.i < len(self.W): print(f'⚠ {len(self.W) - self.i} mots de la voix sans scène, à partir de « {self.W[self.i][0]} »')
        D = round(max(self.W[-1][2] if self.W else 0, self.S[-1]['t']) + fin + .049, 1); out = []; base = os.path.dirname(os.path.abspath(path)); nom = os.path.basename(path)[:-5]
        for i, s in enumerate(self.S):
            w = s['_w']; s = {a: (self._res(b, dict(k=s['k'], _w=w)) if a not in ('lignes', '_w') else b) for a, b in s.items()}
            s['e'] = self.S[i + 1]['t'] if i + 1 < len(self.S) else D + .1
            if s['e'] - s['t'] < .5: sys.exit(f"✗ scène « {s['k']} » à {s['t']} s : trop courte ({s['e'] - s['t']:.2f} s)")
            s.pop('_w'); s['d'] = AVANCE[s['tr']] if i else 0; out.append(s)
        manque = set()
        def voir(o, c=''):
            if isinstance(o, str):
                if re.search(r'\.(png|jpe?g|webp|svg|mp4|mov|webm)$', o, re.I):
                    if not o.startswith('/') and not os.path.exists(os.path.join(base, o)): manque.add(o)
                elif c in ('n', 'objet', 'coeur', 'qui', 'sujet') and o not in OBJETS: sys.exit(f'✗ objet inconnu : {o} (cherche avec : python3 scripts/objets.py {o})')
                elif c in ('image', 'images', 'carte') and o not in OBJETS and o not in MEDIAS: sys.exit(f'✗ image inconnue : {o} (un fichier de proj/, un objet du kit, ou {", ".join(MEDIAS)})')
            elif isinstance(o, dict): [voir(x, y) for y, x in o.items() if y != 'lignes']
            elif isinstance(o, list): [voir(x, c) for x in o]
        voir(out); voir(self.opt.get('marque') or {})
        if manque: sys.exit('✗ images introuvables dans proj/ : ' + ', '.join(sorted(manque)))
        for i, s in enumerate(out):              # la vidéo de la personne : une image par image du film
            if not s.get('video'): continue
            v = s.pop('video'); t0 = max(0, round(s['t'] - .5, 3)); de = max(0, s.pop('debut', s['t']) - (s['t'] - t0)); du = min(s['e'], D) - t0 + .1; dos = f'vis_{nom}_{i}'; f = os.path.join(base, dos)
            cle = f'{v} {os.path.getmtime(os.path.join(base, v))} {de:.3f} {du:.3f} {self.w}'; mk = os.path.join(f, 'ok.txt')
            if not (os.path.exists(mk) and open(mk).read() == cle):
                shutil.rmtree(f, ignore_errors=True); os.makedirs(f)
                q = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{de:.3f}', '-t', f'{du:.3f}', '-i', os.path.join(base, v), '-an', '-vf', f'fps=30,scale={self.w}:{self.h}:force_original_aspect_ratio=increase:flags=lanczos', '-q:v', '3', os.path.join(f, '%05d.jpg')], capture_output=True, text=True)
                if q.returncode: sys.exit(f'✗ {v} : {q.stderr[-300:]}')
                open(mk, 'w').write(cle)
            n = len([x for x in os.listdir(f) if x.endswith('.jpg')])
            if not n: sys.exit(f'✗ {v} est trop courte : rien à montrer à {de:.1f} s')
            s['frames'] = dict(dossier=dos, n=n, t0=t0)
        cfg = dict(engine='studio.html', width=self.w, height=self.h, fps=30, duration=D, acc=self.acc, **self.opt, scenes=out, **k)
        json.dump(cfg, open(path, 'w'), ensure_ascii=False); json.dump(sons(out) if bruits else [], open(re.sub(r'\.json$', '_sfx.json', path), 'w'))
        mx = 7 if self.w > self.h else 5
        lent = [f"{s['k']} à {s['t']:.1f} s ({s['e'] - s['t']:.1f} s)" for s in out[:-1] if s['e'] - s['t'] > mx and s['k'] not in ('visage', 'carrousel')]
        if lent: print(f'⚠ scènes longues (plus de {mx} s), à couper en deux : ' + ', '.join(lent))
        plein = sum(s['e'] - s['t'] for s in out if s['k'] != 'visage')
        print(f"{len(out)} scènes, {D} s" + (f', animation plein écran {plein / D:.0%} du temps' if any(s['k'] == 'visage' for s in out) else '')); return cfg

def sons(S):
    """bruitages posés d'après ce qui bouge à l'image : discrets partout, plus forts sur l'élément important"""
    ev = []; a = lambda t, n, d=-6: ev.append([round(max(0, t), 2), n, d])
    def it(s, d, p, n='pop', v=-5, c='items'): [a(x.get('t', s['t'] + d + q * p) if isinstance(x, dict) else s['t'] + d + q * p, n, v) for q, x in enumerate(s[c])]
    for i, s in enumerate(S):
        t, k, e = s['t'], s['k'], s['e']
        if i and s['tr'] != 'coupe': a(t - .2, 'whoosh', -1 if s['tr'] == 'lumiere' else -4); s['tr'] == 'lumiere' and a(t, 'ui:mechanical/press', 1)
        for lg in s['lignes']:
            for g in lg:
                if g['k'] in 'gsca': a(g['m'][0][1], 'pop', -8)
                elif g['k'] == 'b': a(g['m'][-1][2] + .15, 'whoosh', -7)
                else: [a(w[1] - .05, 'tic', -8) for w in g['m']]
        if k == 'chapitre': a(t + .05, 'ui:mechanical/press', 2)
        elif k == 'parcours': [a(t + .15 + q * .09, 'tic', -5) for q in range(len(s['items']))]; [a(x.get('t', t + .7 + q * .3) if isinstance(x, dict) else t + .7 + q * .3, 'clic', -3) for q, x in enumerate(s['items'][:s.get('actif') or 99])]
        elif k == 'carrousel': d = max(.8, (e - t - .6) / len(s['items'])); it(s, -.1, d, 'whoosh', -5)
        elif k == 'schema': a(t + .1, 'whoosh', -7); it(s, .7, .55, 'clic', -4)
        elif k == 'cles': it(s, .2, .28, 'pop', -3)
        elif k == 'anneau': a(t + .1, 'whoosh', -4); [a(t + .8 + q * .35, 'tic', -8) for q in range(int((e - t - .8) / .35))]
        elif k == 'colonnes': it(s, .3, .45, 'whoosh', -6); it(s, .75, .45, 'pop', -4)
        elif k == 'seuil': [a(x.get('passe', x.get('t', t + 1.3 + q * .7)) + .15, 'ding', -5) for q, x in enumerate(s['items'])]; it(s, .2, .16, 'pop', -7)
        elif k == 'jetons': it(s, .25, .5, 'pop', -2)
        elif k == 'reseau': a(t + .1, 'pop', -3); [a(t + .45 + q * .18, 'tic', -3) for q in range(len(s.get('entrees', [])))]; z = s.get('sort', t + 1.3); [a((x.get('t') if isinstance(x, dict) and x.get('t') else z + q * .35) + .35, 'pop', -4) for q, x in enumerate(s.get('sorties', []))]
        elif k == 'fenetre': a(t + .15, 'whoosh', -5); [a(t + .4 + q * .07, 'tic', -6) for q in range(len(s['items']))]; s.get('clic') is not None and a(s.get('clicT', t + 1.6), 'clic', 0); [a(t + 1.05 + q * .2, 'pop', -4) for q in range(len(s.get('pastilles', [])))]
        elif k == 'recu': it(s, .42, .28, 'tic', -1); z = s.get('totalT', max(x.get('t', t + .4 + q * .28) for q, x in enumerate(s['items'])) + .5); a(z, 'ui:mechanical/press', 3); a(z + .12, 'ding', -2)
        elif k == 'prix': b = s.get('barreT', t + .9); z = s.get('prixT', b + .35); a(t + .1, 'whoosh', -6); s.get('ancien') and a(b + .05, 'whoosh', -4); a(z + .05, 'ui:mechanical/press', 4); a(z + .15, 'ding', -1)
        elif k == 'phases': it(s, .6, (e - t - 1.2) / len(s['items']), 'tic', -3); a(e - .45, 'ding', -4)
        elif k == 'courbe': [a(t + .4 + q * .22, 'tic', -5) for q in range(int((e - t - .8) / .22))]
        elif k == 'parts': it(s, .22, .5, 'pop', -2)
        elif k == 'cible': C = s.get('cibles') or [s]; [a((c.get('t0') or (c.get('t') if c is not s else None) or t + .3 + q * .8) + .3, 'clic', -1) for q, c in enumerate(C)]
        elif k == 'citation': a(t + .1, 'whoosh', -6)
        elif k == 'visage': s.get('items') and it(s, .52, .5, 'pop', -3); s.get('carte') and a(s.get('carteT', t + .6), 'whoosh', -5)
        elif k == 'mur': a(t + .1, 'whoosh', -3)
        elif k == 'collage': a(t + .15, 'whoosh', -4); z = s.get('motT', t + .15); a(z + .1, 'ui:mechanical/press', 3); a(z + .65, 'whoosh', -7)
        elif k == 'eclats': it(s, .04, (e - t) / len(s['items']), 'ui:mechanical/press', 1)
        elif k == 'compte': z = s.get('compteT', t + .4); n = s['n']; D = min(1.8, n * .14 + .2); [a(z + D * q / n, 'tic', -2) for q in range(n)]; a(z + D, 'ding', -3)
    T = sorted(x[0] for x in ev) + [S[-1]['e']]      # l'image bouge encore mais plus rien ne sonne : un petit tic discret
    for x, y in zip([0] + T, T):
        if y - x > 1.6: n = int((y - x) / 1.1); [a(x + (y - x) * (q + 1) / (n + 1), 'tic', -7) for q in range(n)]
    ev.sort(key=lambda e: e[0]); out = []
    for e in ev:
        if not out or e[0] - out[-1][0] > .05: out.append(e)
        elif e[2] > out[-1][2] and e[1] != 'tic': out[-1] = e
    return out
