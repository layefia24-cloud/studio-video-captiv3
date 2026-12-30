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
CHOSES = ('titre chapitre parcours carrousel schema cles anneau colonnes seuil jetons reseau fenetre recu prix phases courbe parts cible cinema citation visage mur collage eclats compte '
          'arcs isole tableau aspire flotte frise demande palette avantapres messages ecran calendrier corrige compare pistes podium plan ondes equation telephone decompte rampe decoupe liste dossier document roue classement offre numero tourne').split()
FONDS = 'rideau nuages charbon creme blanc plein nuit brume sable encre'.split()
PASSAGES = 'zoom lumiere glisse plonge coupe rayons cercle voile paupiere store cote degrade pousse monte ouvre reduit'.split()
AVANCE = dict(coupe=0, zoom=.08, lumiere=.05, glisse=.3, plonge=.3, rayons=0, cercle=0, voile=0, paupiere=0, store=.2, cote=.2, degrade=.2, pousse=.25, monte=.25, ouvre=.3, reduit=.25)
CAMERAS = 'avance recule gauche droite monte descend fixe'.split()
ENTREES = 'eparse lumiere machine danse monte'.split()
FORMATS = {'16:9': (1920, 1080), '9:16': (1080, 1920), '4:5': (1080, 1350), '1:1': (1080, 1080)}
BESOIN = dict(parcours='items', carrousel='items', schema='image items', cles='items', anneau='images', colonnes='items', seuil='items', jetons='items', reseau='coeur', fenetre='items', recu='items total', prix='prix',
              phases='items', courbe='points', parts='items', cible='image', cinema='image', citation='qui', mur='images', collage='sujet mot', eclats='items', compte='n',
              isole='items', tableau='colonnes', aspire='images', flotte='images', frise='items', demande='texte', palette='image points', avantapres='avant', messages='messages', calendrier='jours', corrige='texte', compare='items', pistes='items',
              podium='items', plan='items', ondes='coeur', equation='items resultat', telephone='images', decompte='de', rampe='items', decoupe='sujet', liste='items', dossier='items', document='texte', roue='mots', classement='rangs', offre='image prix', tourne='sujet')
LIM = dict(parcours=(2, 7), cles=(2, 6), colonnes=(2, 5), seuil=(2, 4), jetons=(2, 4), phases=(2, 4), schema=(1, 4), fenetre=(2, 8), recu=(2, 8), parts=(2, 3), carrousel=(2, 8), isole=(4, 12), frise=(2, 7), compare=(2, 2), pistes=(2, 5), podium=(3, 3), plan=(2, 6), equation=(2, 3), rampe=(2, 6), liste=(2, 7), dossier=(2, 6))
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

def couleur(photo, x, y):
    """la couleur d'un endroit de la photo (x et y de 0 à 1)"""
    from PIL import Image
    im = Image.open(photo).convert('RGB'); w, h = im.size; r = max(2, min(w, h) // 60)
    return '#%02x%02x%02x' % im.crop((int(max(0, x * w - r)), int(max(0, y * h - r)), int(min(w, x * w + r)), int(min(h, y * h + r)))).resize((1, 1), Image.BOX).getpixel((0, 0))

class Studio(Affiche):
    def __init__(self, words=None, format='9:16', acc='#c9643b', fond='charbon', marque=None, entree=None, deco=None, estime=None, sous_titres=False, **k):
        super().__init__(words, acc, fond=fond, estime=estime, **k)
        if format not in FORMATS: sys.exit(f'✗ format inconnu : {format} ({", ".join(FORMATS)})')
        if not re.fullmatch('#[0-9a-fA-F]{6}', acc): sys.exit(f'✗ acc doit être une couleur comme #c9643b, pas « {acc} »')
        self.w, self.h = FORMATS[format]; self.opt = {a: b for a, b in dict(marque=marque, entree=entree, deco=deco).items() if b is not None}; self.st = [] if sous_titres and words else None
    def scene(self, phrase, k='titre', th=None, tr=None, legende=True, titre=None, **r):
        """legende=False : la voix dit la phrase mais elle ne s'écrit pas ; titre='Juste *ton téléphone*' : un titre court à la place de la phrase dite"""
        if k not in CHOSES: sys.exit(f'✗ scène inconnue : {k} ({", ".join(CHOSES)})')
        if tr and tr not in PASSAGES: sys.exit(f'✗ passage inconnu : {tr} ({", ".join(PASSAGES)})')
        if (th or self.fond) not in FONDS: sys.exit(f'✗ fond inconnu : {th or self.fond} ({", ".join(FONDS)})')
        for c in BESOIN.get(k, '').split():
            if c not in r: sys.exit(f'✗ la scène « {k} » a besoin de {c}=')
        if k in LIM and not LIM[k][0] <= len(r['items']) <= LIM[k][1]: sys.exit(f"✗ la scène « {k} » prend de {LIM[k][0]} à {LIM[k][1]} éléments, pas {len(r['items'])}")
        if k == 'visage' and not (r.get('image') or r.get('video')): sys.exit('✗ la scène « visage » a besoin de image= ou video=')
        if k == 'cible' and not (r.get('boite') or r.get('cibles')): sys.exit('✗ la scène « cible » a besoin de boite=[x, y, largeur, hauteur] (de 0 à 1)')
        if r.get('cam') and r['cam'] not in CAMERAS: sys.exit(f"✗ caméra inconnue : {r['cam']} ({', '.join(CAMERAS)})")
        if (r.get('entree') or self.opt.get('entree')) not in [None, ''] + ENTREES: sys.exit(f'✗ entrée de texte inconnue ({", ".join(ENTREES)})')
        if k == 'palette' and not 2 <= len(r['points']) <= 4: sys.exit('✗ la scène « palette » prend de 2 à 4 points')
        if k in ('ondes', 'telephone') and len(r.get('items') or []) > 6: sys.exit(f'✗ la scène « {k} » prend 6 éléments au plus')
        if k == 'tableau' and not (2 <= len(r['colonnes']) <= 4 and max(len(c['items']) for c in r['colonnes']) <= 4): sys.exit('✗ la scène « tableau » prend 2 à 4 colonnes de 4 cartes au plus')
        if k == 'classement' and not (2 <= len(r['rangs']) <= 4 and max(len(c['items']) for c in r['rangs']) <= 6): sys.exit('✗ la scène « classement » prend 2 à 4 rangées de 6 éléments au plus')
        if k == 'decompte' and not re.fullmatch(r'\d+(:\d\d){0,2}', r['de']): sys.exit("✗ la scène « decompte » veut de='72:00:00'")
        i0 = self.i; L, ws = self.lignes(phrase, k, r) if phrase else ([], [])
        t = r.pop('t', None)
        if t is None:
            if not ws: sys.exit(f'✗ scène « {k} » sans phrase : donne son début avec t=')
            t = ws[0][1] - .14
        if self.st is not None: self.sous(L)
        if titre is not None:                    # le titre n'est pas dit : ses mots arrivent vite, au début de la scène
            garde = self.W, self.i, self.libre; self.W, self.i, self.libre = [], 0, True
            L = self.lignes(titre, k, dict(t=max(0, t) + .02))[0] if titre else []; self.W, self.i, self.libre = garde
            for lg in L:
                for g in lg:
                    for m in g['m']: m[1] = round(t + (m[1] - t) * .45, 2); m[2] = round(t + (m[2] - t) * .45, 2)
            legende = True
        s = dict(t=round(max(0, t), 2) if self.S else 0, k=k, th=th or self.fond, tr=tr or 'zoom', lignes=L if legende else [], _w=ws, **r)
        self.S.append(s); return s
    def sous(self, L):
        """petits sous-titres : 3 mots au plus, coupés aux signes de ponctuation"""
        g = []
        for w in [w for lg in L for s in lg for w in s['m']]:
            if g and (len(g) > 2 or sum(len(x[0]) for x in g) + len(w[0]) > 22 or g[-1][0][-1] in '.,!?:;'): self.st.append(g); g = []
            g.append(w)
        if g: self.st.append(g)
    def ecrire(self, path, fin=1.6, bruits=True, **k):
        if self.i < len(self.W): print(f'⚠ {len(self.W) - self.i} mots de la voix sans scène, à partir de « {self.W[self.i][0]} »')
        D = round(max(self.W[-1][2] if self.W else 0, self.S[-1]['t']) + fin + .049, 1); out = []; base = os.path.dirname(os.path.abspath(path)); nom = os.path.basename(path)[:-5]
        for i, s in enumerate(self.S):
            w = s['_w']; s = {a: (self._res(b, dict(k=s['k'], _w=w)) if a not in ('lignes', '_w') else b) for a, b in s.items()}
            s['e'] = self.S[i + 1]['t'] if i + 1 < len(self.S) else D + .1
            if s['e'] - s['t'] < .5: sys.exit(f"✗ scène « {s['k']} » à {s['t']} s : trop courte ({s['e'] - s['t']:.2f} s)")
            s.pop('_w'); s['d'] = AVANCE[s['tr']] if i else 0; out.append(s)
        for s in out:                            # la palette : les vraies couleurs de la photo, aux points demandés
            if s['k'] == 'palette' and not s.get('couleurs'):
                f = os.path.join(base, s['image'])
                if not os.path.exists(f): sys.exit(f"✗ image introuvable dans proj/ : {s['image']}")
                s['couleurs'] = [couleur(f, x, y) for x, y in s['points']]
        manque = set()
        def voir(o, c=''):
            if isinstance(o, str):
                if re.search(r'\.(png|jpe?g|webp|svg|mp4|mov|webm)$', o, re.I):
                    if not o.startswith('/') and not os.path.exists(os.path.join(base, o)): manque.add(o)
                elif c in ('n', 'objet', 'coeur', 'qui', 'sujet') and o not in OBJETS: sys.exit(f'✗ objet inconnu : {o} (cherche avec : python3 scripts/objets.py {o})')
                elif c in ('image', 'images', 'carte', 'avant', 'apres', 'autour') and o not in OBJETS and o not in MEDIAS: sys.exit(f'✗ image inconnue : {o} (un fichier de proj/, un objet du kit, ou {", ".join(MEDIAS)})')
            elif isinstance(o, dict): [voir(x, y) for y, x in o.items() if y not in ('lignes', 's', 'nom', 'adresse', 'texte', 'messages', 'mots')]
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
        cfg = dict(engine='studio.html', width=self.w, height=self.h, fps=30, duration=D, acc=self.acc, **self.opt, **({'st': self.st} if self.st else {}), scenes=out, **k)
        json.dump(cfg, open(path, 'w'), ensure_ascii=False); json.dump(sons(out) if bruits else [], open(re.sub(r'\.json$', '_sfx.json', path), 'w'))
        mx = 7 if self.w > self.h else 5
        lent = [f"{s['k']} à {s['t']:.1f} s ({s['e'] - s['t']:.1f} s)" for s in out[:-1] if s['e'] - s['t'] > mx and s['k'] not in ('visage', 'carrousel', 'frise', 'plan', 'document')]
        if lent: print(f'⚠ scènes longues (plus de {mx} s), à couper en deux : ' + ', '.join(lent))
        plein = sum(s['e'] - s['t'] for s in out if s['k'] != 'visage')
        print(f"{len(out)} scènes, {D} s" + (f', animation plein écran {plein / D:.0%} du temps' if any(s['k'] == 'visage' for s in out) else '')); return cfg

def sons(S):
    """bruitages posés d'après ce qui bouge à l'image : discrets partout, plus forts sur l'élément important"""
    ev = []; a = lambda t, n, d=-6: ev.append([round(max(0, t), 2), n, d])   # (instant, bruit, volume)
    def it(s, d, p, n='pop', v=-5, c='items'): [a(x.get('t', s['t'] + d + q * p) if isinstance(x, dict) else s['t'] + d + q * p, n, v) for q, x in enumerate(s[c])]
    for i, s in enumerate(S):
        t, k, e = s['t'], s['k'], s['e']
        if i and s['tr'] != 'coupe':
            fort = s['tr'] in ('lumiere', 'rayons', 'cercle', 'voile', 'paupiere'); a(t - {'rayons': .5, 'cercle': .5, 'degrade': .55, 'reduit': .5, 'ouvre': .4, 'store': .27, 'cote': .27}.get(s['tr'], .2), 'whoosh', -1 if fort else -4); fort and a(t, 'ui:mechanical/press', 1)
        s.get('eclat') is not None and a(s['eclat'], 'ui:mechanical/press', 1); s.get('choc') is not None and a(s['choc'], 'ui:mechanical/press', 4); s.get('loupe') and a((list(s['loupe']) + [None] * 4)[3] or t + .6, 'whoosh', -7)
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
        elif k == 'tourne': a(t + .05, 'whoosh', -3); a(s.get('refletT', t + .9) + .1, 'whoosh', -8)
        elif k == 'numero': a(t + .05, 'ui:mechanical/press', 2)
        elif k == 'offre': b = s.get('barreT', t + .7); q = s.get('prixT', b + .35); g = s.get('garantieT', q + .9); z = s.get('boutonT', g + 1); a(t + .1, 'pop', -4); s.get('ancien') and a(b, 'whoosh', -7); a(q, 'ding', -3); s.get('garantie') and a(g, 'pop', -5); s.get('bouton') and (a(z, 'pop', -2), a(z + .4, 'whoosh', -7))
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
        elif k == 'arcs': a(t + .05, 'whoosh', -3)
        elif k == 'isole': it(s, .05, .045, 'tic', -8); z = s.get('choixT', t + 1.2); a(z, 'whoosh', -3); a(z + .3, 'pop', -2)
        elif k == 'tableau': n = sum(len(c['items']) for c in s['colonnes']); z = s.get('rangeT', t + .75); [a(z + q * min(.12, 1.6 / n) + .2, 'tic', -3) for q in range(n)]
        elif k == 'aspire': z = s.get('aspireT', t + 1); a(z, 'whoosh', 0); [a(z + .3 + q * .09, 'tic', -6) for q in range(8)]; a(z + 1.1, 'pop', 0)
        elif k == 'flotte': a(t + .05, 'whoosh', -4)
        elif k == 'frise': n = len(s['items']); it(s, .15, max(.5, (e - t - 1.9) / n), 'pop', -3); z = s.get('recul', max(s['items'][-1].get('t', 0) + .7 if isinstance(s['items'][-1], dict) else 0, e - 1.7)); a(z + .2, 'whoosh', -4)
        elif k == 'demande': n = len(s['texte']); z = s.get('ecritT', t + .45); c = s.get('clicT', min(e - .35, z + min(2.6, n / 26) + .5)); f = s.get('finT', max(z + .4, c - .45)); [a(z + q * .085, 'tic', -6) for q in range(int((f - z) / .085))]; a(c, 'clic', 1); a(c + .1, 'whoosh', -6)
        elif k == 'palette': [a(t + .5 + q * .5, 'pop', -3) for q in range(len(s['points']))]; [a(t + 1.05 + q * .5, 'clic', -5) for q in range(len(s['points']))]
        elif k == 'avantapres': z = s.get('passeT', t + .9); a(z + .25, 'whoosh', -1); a(z + 1.4, 'whoosh', -6)
        elif k == 'messages': [a(t + .1 + q * .16, 'pop', -7) for q in range(4)]; s.get('chiffre') and a(s.get('chiffreT', t + .7) + .9, 'ding', -3)
        elif k == 'ecran': a(t + .05, 'whoosh', -3); a(s.get('defileT', t + .8) + .2, 'whoosh', -7)
        elif k == 'calendrier': n = len(s['jours']); [a(s.get('joursT', t + .75) + q * min(.22, (e - t - 1.3) / n), 'tic', -1) for q in range(n)]
        elif k == 'corrige': n = len(re.findall(r'~[^~]+~', s['texte'])); z = s.get('barreT', t + .9); [a(z + q * .22, 'whoosh', -6) for q in range(n)]; '*' in s['texte'] and a(s.get('surligneT', z + n * .22 + .25), 'pop', -3)
        elif k == 'compare': it(s, .1, .35, 'whoosh', -6); z = s.get('gagnantT', t + 1.5); a(z, 'pop', -1); a(z + .15, 'ding', -4)
        elif k == 'pistes': a(t + .1, 'whoosh', -6); [a(t + .5 + q * .3, 'tic', -4) for q in range(int((s.get('finT', e - .4) - t - .5) / .3))]
        elif k == 'podium': [a((s['items'][x].get('t') if isinstance(s['items'][x], dict) else None) or t + .3 + (2 - x) * .55, 'whoosh' if x else 'ui:mechanical/press', -5 if x else 2) for x in (2, 1, 0)]; a(t + 1.75, 'ding', -3)
        elif k == 'plan': n = len(s['items']); [a((x.get('t') if isinstance(x, dict) else None) or t + .1 + q * max(.7, (e - t - 1.9) / n), 'whoosh', -5) for q, x in enumerate(s['items'])]; a(s.get('recul', e - 1.6), 'whoosh', -4)
        elif k == 'ondes': a(t + .05, 'pop', -2); s.get('items') and it(s, .6, .4, 'pop', -4)
        elif k == 'equation': it(s, .15, .6, 'pop', -2); a((s['resultat'].get('t') if isinstance(s['resultat'], dict) else None) or t + .35 + len(s['items']) * .6, 'ding', -2)
        elif k == 'telephone': n = s.get('arret', len(s['images']) - 1); d = s.get('pas') or max(.28, min(.6, (e - t - 1.7) / max(1, n))); [a(t + .7 + q * d, 'whoosh', -6) for q in range(n)]; [a((x.get('t') if isinstance(x, dict) else None) or t + 1.5 + q * .45, 'pop', -2) for q, x in enumerate(s.get('notifs', []))]
        elif k == 'decompte': f = s.get('finT', e - .5); [a(t + .4 + q * .16, 'tic', -4) for q in range(int((f - t - .4) / .16))]; a(f, 'ui:mechanical/press', 3)
        elif k == 'rampe': it(s, .4, min(.45, (e - t - 1.1) / len(s['items'])), 'clic', -3)
        elif k == 'decoupe': z = s.get('decoupeT', t + .05); a(z, 'whoosh', -1); a(z + .35, 'ui:mechanical/press', 1)
        elif k == 'liste': it(s, .1, .09, 'tic', -5); n = s.get('faits') or 0; [a(t + .85 + q * .32, 'clic', -2) for q in range(n)]; [a(x['faitT'], 'clic', -2) for x in s['items'] if isinstance(x, dict) and x.get('faitT') is not None]; s.get('encours') is not None and a(s.get('encoursT', max(t + 1, t + .98 + n * .32)), 'pop', 0)
        elif k == 'dossier': z = s.get('ouvreT', t + .55); a(z, 'whoosh', -2); [a(z + .2 + q * .07, 'tic', -3) for q in range(len(s['items']))]
        elif k == 'document': n = len(s['texte']); [a((x.get('t') if isinstance(x, dict) else None) or t + .4 + q * max(.4, (e - t - .9) / n), 'tic', -3) for q, x in enumerate(s['texte'])]
        elif k == 'roue': n = len(s['mots']); z = [(x.get('t') if isinstance(x, dict) else None) or t + .35 + q * max(.22, (e - t - 1.6) / (n - 1 or 1)) for q, x in enumerate(s['mots'])]; [a(x - .05, 'tic', -1) for x in z[1:-1]]; a(z[-1], 'pop', 1)
        elif k == 'classement': n = sum(len(c['items']) for c in s['rangs']); d = min(.45, (e - t - 1.6) / n); [a(t + .7 + q * d + .2, 'pop', -4) for q in range(n)]
        elif k == 'compte': z = s.get('compteT', t + .4); n = s['n']; D = min(1.8, n * .14 + .2); [a(z + D * q / n, 'tic', -2) for q in range(n)]; a(z + D, 'ding', -3)
    T = sorted(x[0] for x in ev) + [S[-1]['e']]      # l'image bouge encore mais plus rien ne sonne : un petit tic discret
    for x, y in zip([0] + T, T):
        if y - x > 1.6: n = int((y - x) / 1.1); [a(x + (y - x) * (q + 1) / (n + 1), 'tic', -7) for q in range(n)]
    ev.sort(key=lambda e: e[0]); out = []
    for e in ev:
        if not out or e[0] - out[-1][0] > .05: out.append(e)
        elif e[2] > out[-1][2] and e[1] != 'tic': out[-1] = e
    return out
