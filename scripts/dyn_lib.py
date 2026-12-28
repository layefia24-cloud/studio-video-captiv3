"""Aide au montage « dynamique » (moteur dyn.html) : mots minutés, recherche d'un mot,
mots-clés encadrés, fin avec commentaire + DM, écriture de la config.

  from dyn_lib import *
  W = mots('dossier/work/words.json', fusions=[(['slash','clean','up'], '/cleanup')])
  t = T(W)                       # t('Commente') -> début du mot ; t('Un', 2) -> 2e « Un »
  beats = [B(0, 'dark', 'serieuse', [big('CHALLENGE IA', y=.2)]), ...]
  ecrire('config.json', 'neon', W, beats, cles=[('photographe',1)], fin=fin_cta(t, 'PHOTO'))
"""
import json, os, re, unicodedata

def _n(s):  # minuscules, sans accents ni ponctuation, sans élision (« l'installer » -> « installer »)
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower().replace('’', "'")) if unicodedata.category(c) != 'Mn' and (c.isalnum() or c == "'"))
    return re.sub(r"^(?:[a-z]|qu|jusqu|lorsqu|puisqu)'", '', s).replace("'", '')

def mots(path, fusions=(), corr=None):
    """lit words.json [[mot, début, fin]], recolle la ponctuation isolée, fusionne des suites de mots
    (« slash clean up » -> « /cleanup ») et corrige l'orthographe affichée (corr={'chatgpt': 'ChatGPT'})"""
    corr = corr or {}
    out = []
    for w, s, e in json.load(open(path)):
        w = w.replace('«', '').replace('»', '').strip()
        if not w: continue
        if out and (w[:1] in "'-" or re.fullmatch(r'[?!.,:;]+', w)):
            out[-1][0] += ('' if w[:1] in "'-" else ' ' if w in '?:!;' else '') + w; out[-1][2] = e; continue
        out.append([w, s, e])
    res, i = [], 0
    while i < len(out):
        for toks, disp in fusions:
            n = len(toks)
            if [_n(x[0]) for x in out[i:i + n]] == [_n(t) for t in toks]:
                last = out[i + n - 1][0]; p = last[len(re.sub(r'[\s?!.,:;]+$', '', last)):]
                res.append([disp + p, out[i][1], out[i + n - 1][2]]); i += n; break
        else:
            res.append(out[i]); i += 1
    for o in res:
        k = re.sub(r'[\s?!.,:;]+$', '', o[0]); p = o[0][len(k):]
        if k.lower() in corr: o[0] = corr[k.lower()] + p
    return res

class T:
    def __init__(self, W): self.W = W
    def idx(self, word, n=1):
        k = 0; seq = list(enumerate(self.W))
        if n < 0: seq, n = seq[::-1], -n   # -1 : dernière occurrence
        for i, w in seq:
            a, b = _n(w[0]), _n(word)
            if a == b or (a.startswith(b) and len(b) > 3):
                k += 1
                if k == n: return i
        raise KeyError(f'{word} n°{n}')
    def __call__(self, word, n=1, end=False):
        w = self.W[self.idx(word, n)]; return round(w[2] if end else w[1], 2)
    def last(self): return self.W[-1][2]

def B(t, bg, pose, w, **k):
    d = dict(t=round(t, 2), bg=bg, pose=pose, w=w); d.update(k); return d

def fin_cta(t, mot, n=1, notifs=1):
    """fin de vidéo : le mot se tape au début de « Commente », les notifications arrivent toutes les 0,35 s,
    puis 1,4 s de tenue (au-delà, le contrôle « silence » échoue). Rend (durée, heure de la 1re notification)."""
    tc = t('Commente', n); tn = tc + .3 + .12 * len(mot) + .5
    return round(max(t.last() + 1.2, tn + .35 * (notifs - 1) + 1.4), 2), round(tn, 2)

LOGOS = {'claude': 'claude.png'}  # vrais logos (scripts/logos/) : remplacent le dessin par défaut, partout


def _logos(cfg, path):
    """tuiles app('claude') et notifications icon='claude' → logo officiel 3D, copié à côté du config"""
    import shutil
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logos')
    used = set()
    def walk(o):
        if isinstance(o, dict):
            g = o.get('glyph')
            if o.get('k') in ('app',) and g in LOGOS and not o.get('img'): o['img'] = 'logo_' + LOGOS[g]; o['raw'] = True; used.add(g)
            if o.get('icon') in LOGOS: used.add(o['icon'])
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(cfg)
    for g in used:
        shutil.copy(os.path.join(here, LOGOS[g]), os.path.join(os.path.dirname(os.path.abspath(path)), 'logo_' + LOGOS[g]))
    if 'claude' in used: cfg['logoClaude'] = 'logo_claude.png'


def ecrire(path, palette, W, beats, cles=(), fin=None, mascotte=None, **k):
    """mascotte=None : le personnage de <dossier de la config>/mascotte/ s'il existe, sinon aucun (la mise en page se recentre) ;
    mascotte=False : pas de personnage même si le dossier existe"""
    t = T(W)
    hl = sorted({t.idx(w, n) for w, n in cles})
    beats = sorted(beats, key=lambda b: b['t'])
    if mascotte is None: mascotte = personnage(path, beats)
    cfg = dict(width=1080, height=1920, fps=30, palette=palette, duration=fin or round(t.last() + 1.5, 2),
               words=W, hl=hl, beats=beats, mascot=mascotte or {'off': True})
    if not mascotte: cfg['sans_perso'] = True
    cfg.update(k)
    _logos(cfg, path)
    json.dump(cfg, open(path, 'w'), ensure_ascii=False, indent=0)
    return cfg


# si une pose demandée n'existe pas, la plus proche qui existe
PROCHES = dict(bras_croises='serieuse mains', mains='bras_croises montre_haut', pensive='doute idee serieuse', pouce='bravo joie salut fin', serieuse='bras_croises stop',
               montre_haut='idee mains', montre_gauche='mains', montre_droite='mains', salut='joie pouce', surprise='peur joie', joie='rire bravo pouce', colere='serieuse stop',
               triste='doute serieuse', rire='joie', peur='surprise', doute='pensive', stop='non serieuse', chut='serieuse', telephone='mains', argent='telephone mains',
               idee='montre_haut', coeur='joie', bravo='applaudit pouce', applaudit='bravo pouce', oui='pouce', non='stop', fin='salut pouce')

def personnage(path, beats=()):
    """lit proj/mascotte/ (images faites avec mascotte.py) : poses, bouches (<pose>__b1, <pose>__b2) et mouvement des lèvres.
    Plusieurs personnages : un sous-dossier chacun (mascotte/awa/), et la pose s'écrit 'awa/pouce'."""
    d = os.path.join(os.path.dirname(os.path.abspath(path)), 'mascotte')
    F = sorted(os.path.relpath(os.path.join(r, f), d).replace(os.sep, '/')[:-4] for r, _, fs in os.walk(d) for f in fs if f.endswith('.png'))
    poses = {f: f'mascotte/{f}.png' for f in F if '__b' not in f}
    if not poses: return None
    bouches = {}
    for f in F:
        if '__b' in f and f.split('__b')[0] in poses: bouches.setdefault(f.split('__b')[0], []).append(f'mascotte/{f}.png')
    def proche(p):
        if not p or p in poses: return p
        q, n = p.rsplit('/', 1) if '/' in p else ('', p); q = q and q + '/'
        meme = [x for x in poses if x.startswith(q)] or list(poses)
        return next((q + x for x in PROCHES.get(n, '').split() if q + x in poses), meme[0])
    for b in beats:
        b['pose'] = proche(b.get('pose'))
        if b.get('gestes'): b['gestes'] = [[g[0], proche(g[1])] for g in b['gestes']]
    m = {'poses': poses, 'default': proche('mains')}; j = os.path.join(d, 'mascotte.json')
    if os.path.exists(j): m.update(json.load(open(j)))
    if bouches:
        m['bouches'] = bouches; nom = os.path.splitext(os.path.basename(path))[0]
        for v in ('voix_finale.wav', os.path.join(os.path.dirname(d), '..', nom, 'voix_finale.wav')):
            if os.path.exists(v): m['levre'] = levres(v); break
    return m

def levres(wav, fps=30):
    """ouverture de la bouche (0 fermée, 1 à moitié, 2 grande) image par image, d'après le volume de la voix"""
    import subprocess, numpy as np
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '12000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(r, np.int16).astype(float); n = 12000 // fps; e = np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1) + 1)
    e = np.convolve(e, [.25, .5, .25], 'same'); e /= max(np.percentile(e, 92), 1)
    o = np.where(e < .16, 0, np.where(e < .62, 1, 2)); out = o.copy()
    for i in range(1, len(o)):                                                 # chaque bouche tient au moins 2 images
        if out[i] != out[i - 1] and i > 1 and out[i - 1] != out[i - 2]: out[i] = out[i - 1]
    return [int(x) for x in out]

# raccourcis d'éléments
def big(text, y=.3, size=18, **k): return dict(k='big', text=text, y=y, size=size, **k)
def card(n, code, title, sub='', y=.27, **k): return dict(k='card', n=n, code=code, title=title, sub=sub, y=y, **k)
def wipe(a, b, y=.27, w=.5, **k): return dict(k='wipe', a=a, b=b, y=y, w=w, **k)
def pill(text, y=.45, **k): return dict(k='pill', text=text, y=y, **k)
def app(glyph, y=.2, size=20, **k): return dict(k='app', glyph=glyph, y=y, size=size, **k)
def lst(items, y=.27, **k): return dict(k='list', items=items, y=y, **k)
def chips(items, y=.2, **k): return dict(k='chips', items=items, y=y, **k)
def stamp(text, y=.3, **k): return dict(k='stamp', text=text, y=y, **k)
def chat(msgs, y=.27, **k): return dict(k='chat', msgs=msgs, y=y, **k)
def comment(word, y=.27, **k): return dict(k='comment', word=word, y=y, **k)
def notifs(items, y=.2, **k): return dict(k='notifs', items=items, y=y, **k)

def bruitages(cfg, path):
    """bruitages posés d'après les éléments : whoosh au changement de fond, pop à l'arrivée d'un élément,
    whoosh au volet avant/après, tic pour le mot-clé tapé, ding pour une notification ou un tampon"""
    ev, bg = [], None
    for b in cfg['beats']:
        if bg is not None: ev.append([b['t'], 'whoosh', -6 if b.get('bg') != bg else -12])  # chaque changement de plan
        bg = b.get('bg')
        for w in b.get('w', []):
            at = w.get('at', b['t']); k = w['k']
            if k == 'wipe': ev.append([at + w.get('d', .5), 'whoosh', -4])
            elif k == 'stamp': ev.append([at + .05, 'ding', -3])
            elif k == 'notifs':
                for i, it in enumerate(w['items']): ev.append([it.get('at', at + i * w.get('stagger', .3)), 'ding', -4])
            elif k == 'comment':
                for j in range(len(w['word'])): ev.append([at + w.get('type', .3) + .12 * j, 'tic', -8])
            elif k == 'follow': ev.append([at, 'pop', -6]); ev.append([at + w.get('press', 1.0), 'clic', -2]); ev.append([at + w.get('press', 1.0) + .05, 'ding', -8])
            elif k == 'card': ev.append([at, 'pop', -4]); ev.append([at + .4, 'whoosh', -10])
            elif k == 'persona':
                ev.append([at, 'pop', -5])
                if w.get('vAt') is not None: ev.append([w['vAt'] + .05, 'ding', -5])
            else: ev.append([at, 'pop', -6])
    for c in cfg.get('camkeys', []):
        if c.get('z', 1) > 1.15: ev.append([c['t'], 'whoosh', -10])
    for e in cfg.get('scene', []):  # scène continue : pop à l'arrivée, whoosh aux déplacements, ding aux pulsations et badges
        k = e['w']['k']
        if k == 'link': ev.append([e['in'], 'whoosh', -14]); continue
        ev.append([e['in'], 'ding' if k in ('tag', 'stamp') else 'pop', -5 if k in ('tag', 'stamp') else -7])
        for kk in e.get('keys', []):
            if kk.get('x') is not None or kk.get('y') is not None: ev.append([kk['t'], 'whoosh', -12])
        for pt in e.get('pulse', []): ev.append([pt, 'tic', -9])
        for pt in e.get('burst', []): ev.append([pt, 'ding', -6])
        if k == 'map':
            for nd in e['w']['nodes']:
                if nd.get('at') is not None: ev.append([nd['at'] - .3, 'whoosh', -13]); ev.append([nd['at'], 'ding', -4])
        if k == 'odo':
            t0 = e['in'] + e['w'].get('t0', .15); du = e['w'].get('dur', 1.6)
            for j in range(int(du / .12)): ev.append([t0 + j * .12, 'tic', -14])
            ev.append([t0 + du, 'ding', -3])
        if k == 'doc':
            for l in e['w'].get('lines', []):
                if l.get('strike') is not None: ev.append([l['strike'], 'whoosh', -9])
        if k == 'notifs':
            for i, it in enumerate(e['w']['items']): ev.append([it.get('at', e['in'] + i * e['w'].get('stagger', .3)), 'ding', -6])
        if k == 'comment':
            for j in range(len(e['w']['word'])): ev.append([e['in'] + e['w'].get('type', .3) + .12 * j, 'tic', -8])
    ev.sort(); out = []
    for e in ev:  # pas deux sons à moins de 0,12 s
        if not out or e[0] - out[-1][0] > .12: out.append([round(e[0], 2)] + e[1:])
    json.dump(out, open(path, 'w'))
    return out
def shot(src, y=.3, w=.62, h=1.0, **k): return dict(k='shot', src=src, y=y, w=w, h=h, **k)
def seq(frames, y=.3, w=.6, fps=15, d=0, **k): return dict(k='seq', seq=list(frames), y=y, w=w, fps=fps, d=d, **k)
def bascules(items, y=.3, w=.62, **k):
    """interrupteurs iOS qui passent au vert : items=[dict(t='Un seul clip', at=)]"""
    return dict(k='bascules', items=items, y=y, w=w, **k)
def checklist(items, y=.3, w=.74, title='Claude édite ta vidéo', **k):
    """progression avec coches vertes et barre : items=[dict(t='Visage trouvé', r='0,4 s', at=)]"""
    return dict(k='checklist', items=items, y=y, w=w, title=title, **k)
def led(text, y=.2, w=.8, col='#ffd35a', res=11, **k):
    """enseigne à ampoules qui s'allument (texte en majuscules, \n pour 2 lignes)"""
    return dict(k='led', text=text, y=y, w=w, col=col, res=res, **k)
def halo(text=None, y=.2, sz=22, n=None, sub=None, **k):
    """gros chiffre doré italique dans un halo avec rayons et étincelles ; n= nombre qui monte"""
    d = dict(k='halo', y=y, sz=sz, **k)
    if text is not None: d['text'] = text
    if n is not None: d['n'] = n
    if sub: d['sub'] = sub
    return d
def murmots(txt, hl=(), y=.25, w=.9, h=.3, sz=4.2, **k):
    """mur de mots qui défile (fond façon affiche), mots de hl surlignés en rouge"""
    return dict(k='murmots', txt=txt, hl=list(hl), y=y, w=w, h=h, sz=sz, **k)
def verre(cards, y=.25, **k):
    """cartes en verre dépoli qui flottent : cards=[dict(k='stat'|'anneau'|'barres'|'courbe', v=, l=, p=, vals=, dx=, dy=, cw=, at=)]"""
    return dict(k='verre', cards=cards, y=y, **k)
def photo(src, y=.3, w=.6, **k): return dict(k='photo', src=src, y=y, w=w, **k)
def days(cur, y=.3, title='CHALLENGE 21 JOURS', **k): return dict(k='days', cur=cur, y=y, title=title, **k)
def follow(press, y=.3, name='Challenge IA', sub='21 jours pour maîtriser l’IA et ses secrets', img=None, **k):
    # pas de photo de la mascotte dans l'avatar : elle est déjà à l'écran (jamais deux fois le même visage)
    """carte de profil : le bouton « S'abonner » est touché press secondes après l'apparition de la carte"""
    d = dict(k='follow', press=press, y=y, name=name, sub=sub, **k)
    if img: d['img'] = img
    return d
def persona(y=.3, x=.5, **k):
    """identité d'un rôle : img (photo d'une personne citée) ou emo (emoji) + name + role ; v/vAt : verdict tamponné"""
    return dict(k='persona', x=x, y=y, **k)
def fin_recompense(t, mot, n=1):
    """fin « commente MOT » : le mot se tape au début de « commente », puis le plan final (mot en très grand + ce qu'on
    reçoit) dure jusqu'à la fin, au moins 3 s. Rend (durée, début du plan final)."""
    tc = t('commente', n); tf = tc + .3 + .12 * len(mot) + .6
    return round(max(t.last() + 1.3, tf + 3.0), 2), round(tf, 2)
def recompense(mot, items, tf, y=.2, sous='en DM, tout de suite', dw=None):
    """plan final : le mot à commenter en très grand, les documents reçus (items : t, icon) et la mention « en DM »"""
    dw = dw or min(.3, .86 / (len(items) * .82 + .2))   # cartes aussi grandes que possible
    return [big(mot, y=y, size=21, box=True, rays=True), dict(k='docs', items=items, y=y + .08 + dw * .366, dw=dw, at=tf + .35),
            pill(sous, y=y + .165 + dw * .73, at=tf + .9, size=4.6)]
def mot_cta(W, t, n=1):
    """le mot à commenter est écrit en minuscules dans voix.txt (pour que la voix le prononce comme un mot) :
    on l'affiche en MAJUSCULES dans les sous-titres"""
    i = t.idx('commente', n) + 1; W[i][0] = W[i][0].upper(); return W[i][0].strip(' .,!?')

# ---------- scène continue (éléments qui restent à l'écran, bougent et pulsent) ----------
def E(id, t_in, w, out=None, keys=(), pulse=(), pr=None, burst=()):
    """élément de scène : apparaît à t_in, part à out ; keys=[dict(t=, x=, y=, s=, a=, r=, d=)] : déplacements ;
    pulse=[t…] : anneau lumineux quand on en parle"""
    d = dict(id=id, w=w, keys=list(keys), pulse=list(pulse), burst=[round(b, 2) for b in burst])
    d['in'] = round(t_in, 2)
    if out is not None: d['out'] = round(out, 2)
    if pr: d['pr'] = pr
    return d
def K(t, **k): return dict(t=round(t, 2), **k)
def lien(id, a, b, t_in, out=None, **k): return E(id, t_in, dict(k='link', **{'from': a, 'to': b}, **k), out=out)
def ticker(b, y=.3, a=0, **k): return dict(k='ticker', a=a, b=b, y=y, **k)
def bars(items, y=.3, mx=1, **k): return dict(k='bars', items=items, y=y, max=mx, **k)
def tag(text, x=.5, y=.3, **k): return dict(k='tag', text=text, x=x, y=y, **k)
def steps(items, y=.07, **k): return dict(k='steps', items=items, y=y, **k)
def doc(title, lines, y=.3, **k): return dict(k='doc', title=title, lines=lines, y=y, **k)
def odo(b, y=.3, a=0, **k): return dict(k='odo', a=a, b=b, y=y, **k)
def carte(nodes, y=.3, **k):
    """carte façon constellation : nodes=[dict(x=, y=, t='1', s='Questions', icon=, at=)] ; « ? » tant que pas débloqué"""
    return dict(k='map', nodes=nodes, y=y, **k)
def cam(t, x=.5, y=.3, z=1, d=.5):
    """clé de caméra : plonge sur le point (x, y) avec le zoom z ; cam(t) revient au plan large"""
    return dict(t=round(t, 2), x=x, y=y, z=z, d=d)
