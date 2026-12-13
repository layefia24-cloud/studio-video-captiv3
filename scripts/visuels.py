#!/usr/bin/env python3
"""Images à la marque : miniatures et couvertures, carrousels, fiches ressources (PNG).

  python3 visuels.py miniature --titre "J'ai testé *Claude* 7 jours" [--video v.mp4 [--t 3.2] | --image photo.jpg]
          [--detoure mascotte.png] [--marque marque.json] [--formats youtube,couverture] --out mini
        → mini_youtube.png (1280×720) et mini_couverture.png (1080×1920, texte dans le carré visible de la grille)
          Le mot entre *astérisques* est surligné. Pas de texte sur un visage : le titre se met du côté libre.
          Sans --t, l'image la plus nette de la vidéo est choisie (regarde-la quand même).
  python3 visuels.py carrousel slides.md [--marque marque.json] --out carrousel/
        → carrousel/01.png … (1080×1350). slides.md : diapos séparées par une ligne « --- ».
          Diapo 1 = couverture (« # titre », une ligne de sous-titre). Les autres : « ## titre » puis texte ou liste.
          Une dernière diapo « commente MOT » est ajoutée depuis marque.json (cta.mot, cta.recompense) si le .md
          n'en a pas. Texte du carrousel : skill ig-carousel.
  python3 visuels.py fiche ressource.md --mot MOT [--marque marque.json] [--pages] --out fiche.png
        → la fiche « tu as commenté MOT » en une longue image (1080 de large) ; --pages la coupe aussi
          en pages 1080×1350 (fiche_1.png…) pour l'envoyer en carrousel ou en DM.
          ressource.md : « # Titre », puis sections « ### », listes, blocs de code, tableaux (nom | ce que ça fait | lien).

Les couleurs, le @compte et les polices viennent de marque.json (sinon le style du studio : noir, citron vert).
Un texte trop long est réduit tout seul ; si une diapo affiche ⚠, raccourcis-la.
"""
import argparse, glob, html, json, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marque import contraste, lisible, rgba

K = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(K, 'fonts')
FONTS = f'''
@font-face{{font-family:Poppins;font-weight:400;src:url(file://{F}/Poppins-Regular.ttf)}}
@font-face{{font-family:Poppins;font-weight:500;src:url(file://{F}/Poppins-Medium.ttf)}}
@font-face{{font-family:Poppins;font-weight:700 900;src:url(file://{F}/Poppins-Bold.ttf)}}
@font-face{{font-family:Inter;font-weight:400;src:url(file://{F}/inter-latin-400-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:600;src:url(file://{F}/inter-latin-600-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:700;src:url(file://{F}/inter-latin-700-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:800 900;src:url(file://{F}/inter-latin-800-normal.woff2)}}
@font-face{{font-family:Mono;font-weight:700;src:url(file://{F}/jetbrains-mono-latin-700-normal.woff2)}}
*{{box-sizing:border-box;margin:0;padding:0}}
'''
# réduit la police d'un bloc tant qu'il déborde
AJUSTE = '''<script>
document.fonts.ready.then(()=>{for(const e of document.querySelectorAll('[data-ajuste]')){
 let s=parseFloat(getComputedStyle(e).fontSize),n=0;
 while((e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2)&&n++<40){s*=.95;e.style.fontSize=s+'px'}}});
</script>'''


def charte(mpath):
    m = json.load(open(mpath)) if mpath else {}
    c = m.get('couleurs', {})
    sombre, clair = c.get('sombre', '#101318'), c.get('clair', '#F4F1EA')
    acc = lisible([c.get('accent'), c.get('primaire')], [sombre], 3) if c else '#C8FF2E'
    prim = c.get('primaire', acc)
    encre_acc = '#111111' if contraste(acc, '#111111') >= contraste(acc, '#FFFFFF') else '#FFFFFF'
    police = (m.get('polices') or {}).get('texte', 'Poppins')
    police = police if police in ('Poppins', 'Inter') else 'Poppins'
    blanche = m.get('marque_blanche', False)
    return dict(sombre=sombre, clair=clair, acc=acc, prim=prim, encre_acc=encre_acc, police=police,
                handle=m.get('handle', ''), nom=m.get('nom', '') or ('' if blanche else 'Studio Captiv'),
                logo=os.path.join(os.path.dirname(os.path.abspath(mpath)), m['logo']) if m.get('logo') else '',
                cta=m.get('cta', {}))


def surligne(t, C):
    t = html.escape(t)
    return re.sub(r'\*(.+?)\*', lambda x: f'<span class=hl>{x.group(1)}</span>', t)


def capturer(taches):
    tmp = tempfile.mktemp(suffix='.json'); json.dump(taches, open(tmp, 'w'))
    r = subprocess.run(['node', os.path.join(K, 'capture_html.cjs'), tmp], capture_output=True, text=True, cwd=K)
    print(r.stdout.strip() or r.stderr[-600:])


# ---------- miniature ----------
def image_source(a, dossier):
    if a.image:
        return os.path.abspath(a.image)
    if not a.video:
        return ''
    out = os.path.join(dossier, 'source.jpg')
    if a.t is not None:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.t), '-i', a.video, '-frames:v', '1', '-q:v', '2', out], check=True)
        return out
    import cv2
    cap = cv2.VideoCapture(a.video); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    best = (-1, None)
    for k in range(1, 13):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * k / 13)); ok, im = cap.read()
        if not ok: continue
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        nett = cv2.Laplacian(g, cv2.CV_64F).var() * (0.6 + g.mean() / 255)
        if nett > best[0]: best = (nett, im)
    cv2.imwrite(out, best[1]); return out


def cote_visage(img):
    """'gauche' / 'droite' si un visage est trouvé (le titre ira de l'autre côté), sinon ''"""
    if not img: return ''
    import cv2
    im = cv2.imread(img); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    cc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    f = cc.detectMultiScale(g, 1.1, 6, minSize=(g.shape[1] // 14,) * 2)
    if not len(f): return ''
    x, y, w, h = max(f, key=lambda r: r[2] * r[3])
    return 'gauche' if x + w / 2 < g.shape[1] / 2 else 'droite'


def miniature(a):
    C = charte(a.marque); base = os.path.abspath(a.out)
    dossier = os.path.dirname(base) or '.'; os.makedirs(dossier, exist_ok=True)
    src = image_source(a, dossier); vis = cote_visage(src) if not a.detoure else ''
    det = os.path.abspath(a.detoure) if a.detoure else ''
    titre = surligne(a.titre, C)
    taches = []
    for fmt in a.formats.split(','):
        W, H = (1280, 720) if fmt == 'youtube' else (1080, 1920)
        if fmt == 'youtube':
            # titre du côté opposé au visage (ou à l'image détourée, toujours à droite)
            cote = 'droite' if vis == 'gauche' else 'gauche'
            fond = f"background:url('file://{src}') center/cover" if src else f'background:{C["sombre"]}'
            grad = 'to right' if cote == 'gauche' else 'to left'
            zone = f"{'left' if cote == 'gauche' else 'right'}:56px;width:{'45%' if det else '58%' if vis else '86%'}"
            corps = f'''<div class=bg style="{fond}"></div>
<div class=voile style="background:linear-gradient({grad},{rgba(C['sombre'], .92)} 0%,{rgba(C['sombre'], .72)} 45%,{rgba(C['sombre'], 0)} 80%)"></div>
{f'<img class=det src="file://{det}">' if det else ''}
<div class=t data-ajuste style="{zone}"><div>{titre}</div></div>
<div class=pied style="{zone}">{html.escape(C['handle'])}</div>'''
            css = f'''.bg,.voile{{position:absolute;inset:0}}.det{{position:absolute;right:20px;bottom:0;height:96%;filter:drop-shadow(0 18px 30px #0008)}}
.t{{position:absolute;top:70px;height:500px;display:flex;align-items:center;font:900 112px/1.12 {C['police']};color:#fff;letter-spacing:-.01em;text-shadow:0 6px 24px #0009;text-transform:uppercase}}
.pied{{position:absolute;bottom:42px;font:700 30px {C['police']};color:{C['acc']}}}'''
        else:
            fond = f"background:url('file://{src}') center/cover" if src else f'background:{C["sombre"]}'
            corps = f'''<div class=bg style="{fond}"></div><div class=voile></div>
{f'<img class=det src="file://{det}">' if det else ''}
<div class=cadre><div class=t data-ajuste><div>{titre}</div></div></div>
<div class=pied>{html.escape(C['handle'])}</div>'''
            # la grille Instagram montre le centre en 3:4 (1080×1440) : le titre reste dans ce cadre
            css = f'''.bg{{position:absolute;inset:0}}.voile{{position:absolute;inset:0;background:linear-gradient(180deg,{rgba(C['sombre'], .15)},{rgba(C['sombre'], .55)} 45%,{rgba(C['sombre'], .85)})}}
.det{{position:absolute;left:50%;transform:translateX(-50%);bottom:240px;height:46%;filter:drop-shadow(0 18px 30px #0008)}}
.cadre{{position:absolute;left:70px;right:70px;top:300px;height:620px;display:flex;align-items:center;justify-content:center}}
.t{{height:620px;width:100%;display:flex;align-items:center;justify-content:center;text-align:center;font:900 124px/1.04 {C['police']};color:#fff;text-transform:uppercase;text-shadow:0 6px 24px #0009}}
.pied{{position:absolute;bottom:260px;width:100%;text-align:center;font:700 38px {C['police']};color:{C['acc']}}}'''
        doc = f'''<!doctype html><meta charset=utf-8><style>{FONTS}body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:{C['sombre']}}}
.hl{{background:{C['acc']};color:{C['encre_acc']};padding:0 .14em;border-radius:.12em;box-decoration-break:clone;-webkit-box-decoration-break:clone;text-shadow:none}}
{css}</style>{corps}{AJUSTE}'''
        p = f'{base}_{fmt}.html'; open(p, 'w').write(doc)
        taches.append(dict(html=p, out=f'{base}_{fmt}.png', w=W, h=H))
    capturer(taches)
    for t in taches: os.remove(t['html'])
    if vis: print(f'visage trouvé à {vis} : titre placé de l\'autre côté sur la miniature YouTube')


# ---------- carrousel ----------
def md_html(t):
    import markdown
    # une liste collée à la phrase d'avant n'est pas reconnue : on ajoute la ligne vide
    t = re.sub(r'(?m)^(?!\s*([-*+]|\d+\.)\s)(.+)\n(?=\s*([-*+]|\d+\.)\s)', r'\2\n\n', t)
    return markdown.markdown(t, extensions=['fenced_code', 'sane_lists', 'tables'], tab_length=2)


def carrousel(a):
    C = charte(a.marque); out = os.path.abspath(a.out); os.makedirs(out, exist_ok=True)
    diapos = [d.strip() for d in re.split(r'(?m)^---\s*$', open(a.md).read()) if d.strip()]
    mot = (C['cta'] or {}).get('mot', '')
    if mot and not re.search(r'(?i)commente', diapos[-1]):
        rec = (C['cta'] or {}).get('recompense', '') or 'la ressource'
        diapos.append(f'## Commente « {mot} »\n\npour recevoir {rec} tout de suite, si t\'es abonné.')
    n = len(diapos); taches = []
    for i, d in enumerate(diapos, 1):
        clair = i % 2 == 0 and i != n
        fond, encre, sous = (C['clair'], '#15171C', '#5B6070') if clair else (C['sombre'], '#FFFFFF', '#B9C0CC')
        acc_txt = lisible([C['acc'], C['prim']], [fond], 3)
        if i == 1:
            m = re.match(r'#\s+([^\n]+)\n?(.*)', d, re.S)
            titre, st = (m.group(1), m.group(2).strip()) if m else (d, '')
            corps = f'''<div class=tag>{html.escape(C['handle'] or C['nom'])}</div>
<div class=couv data-ajuste><div>{surligne(titre, C)}</div></div><div class=st>{html.escape(st)}</div>
<div class=swipe>Glisse →</div>'''
        elif re.search(r'(?i)commente', d) and i == n:
            m = re.search(r'«\s*(.+?)\s*»', d) or re.search(r'(?i)commente\s+(\S+)', d)
            w = m.group(1) if m else mot
            reste = re.sub(r'^##.*\n?', '', d).strip()
            taille = min(190, int(1500 / max(1, len(w))))
            corps = f'''<div class=fin><div class=petit>Commente</div><div class=mot style="font-size:{taille}px">{html.escape(w.upper())}</div>
<div class=rec>{html.escape(re.sub(r'(?i)^pour', 'pour', reste))}</div></div>'''
        else:
            m = re.match(r'##\s+(.+?)\n(.*)', d + '\n', re.S)
            titre, txt = (m.group(1), m.group(2)) if m else ('', d)
            corps = f'''<div class=num>{i - 1:02d}</div><h2>{surligne(titre, C)}</h2><div class=txt data-ajuste>{md_html(txt)}</div>'''
        doc = f'''<!doctype html><meta charset=utf-8><style>{FONTS}
body{{width:1080px;height:1350px;position:relative;overflow:hidden;background:{fond};color:{encre};font-family:{C['police']}}}
.hl{{background:{C['acc']};color:{C['encre_acc']};padding:0 .12em;border-radius:.1em;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.tag{{position:absolute;top:90px;left:90px;font:700 34px {C['police']};color:{acc_txt}}}
.couv{{position:absolute;left:90px;right:90px;top:250px;height:650px;display:flex;align-items:center;font:900 112px/1.14 {C['police']};letter-spacing:-.01em}}
.st{{position:absolute;left:90px;right:90px;top:930px;font:500 40px/1.35 {C['police']};color:{sous}}}
.swipe{{position:absolute;right:90px;bottom:90px;background:{C['acc']};color:{C['encre_acc']};font:700 36px {C['police']};padding:18px 34px;border-radius:999px}}
.num{{position:absolute;top:80px;left:90px;font:900 150px/1 {C['police']};color:{acc_txt};opacity:.9}}
h2{{position:absolute;top:270px;left:90px;right:90px;font:800 80px/1.12 {C['police']}}}
.txt{{position:absolute;top:540px;left:90px;right:90px;bottom:170px;font:500 52px/1.45 {C['police']};overflow:hidden}}
.txt p{{margin:0 0 26px}}.txt strong{{font-weight:800;color:{acc_txt}}}
.txt ul,.txt ol{{margin:0 0 20px 0;padding-left:0;list-style:none}}.txt li{{position:relative;padding-left:56px;margin:0 0 22px}}
.txt li:before{{content:"";position:absolute;left:4px;top:.42em;width:26px;height:26px;border-radius:8px;background:{C['acc']}}}
.txt code,.txt pre{{font-family:Mono;font-size:.8em;background:{rgba(encre if encre != '#FFFFFF' else '#FFFFFF', .1)};border-radius:10px;padding:2px 10px}}
.txt pre{{padding:22px 26px;white-space:pre-wrap}}
.fin{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 80px}}
.petit{{font:700 56px {C['police']};color:{sous}}}
.mot{{font:900 190px/1.1 {C['police']};background:{C['acc']};color:{C['encre_acc']};padding:10px 50px;border-radius:30px;margin:30px 0 50px;max-width:920px;white-space:nowrap;overflow:hidden}}
.rec{{font:600 46px/1.35 {C['police']}}}
.pg{{position:absolute;bottom:90px;left:90px;font:700 30px {C['police']};color:{sous}}}
</style>{corps}<div class=pg>{i}/{n}{('  ·  ' + html.escape(C['handle'])) if C['handle'] and i > 1 else ''}</div>{AJUSTE}'''
        p = os.path.join(out, f'{i:02d}.html'); open(p, 'w').write(doc)
        taches.append(dict(html=p, out=os.path.join(out, f'{i:02d}.png'), w=1080, h=1350))
    capturer(taches)
    for t in taches: os.remove(t['html'])
    print(f'{n} diapos dans {out}/')


# ---------- fiche ressource ----------
def fiche(a):
    C = charte(a.marque); t = open(a.md).read()
    m = re.search(r'^#\s+(.+)$', t, re.M)
    titre = re.sub(r'^Ressource\s+\S+\s*:\s*', '', m.group(1)) if m else a.mot
    corps = t[m.end():] if m else t
    def tab(mm):
        out = []
        for row in mm.group(0).strip().split('\n')[2:]:
            c = [x.strip() for x in row.strip('|').split('|')] + ['', '']
            out.append(f'<div class=card><b>{c[0]}</b>{c[1]}<div class=u>{c[2].replace("https://", "")}</div></div>')
        return '\n'.join(out) + '\n'
    corps = re.sub(r'(?m)(^\|.*\|\n?)+', tab, corps)
    acc_clair = lisible([C['acc'], C['prim']], [C['clair'], '#FFFFFF'], 3)
    doc = f'''<!doctype html><meta charset=utf-8><style>{FONTS}
body{{width:1080px;background:{C['clair']};font-family:{C['police']},'Noto Color Emoji',sans-serif;color:#15171C;font-size:31px;line-height:1.45}}
.hd{{background:{C['sombre']};color:#fff;padding:70px 70px 60px;position:relative;overflow:hidden}}
.hd:after{{content:"";position:absolute;right:-120px;top:-120px;width:420px;height:420px;border-radius:50%;background:radial-gradient({rgba(C['acc'], .35)},transparent 70%)}}
.tag{{display:inline-block;background:{C['acc']};color:{C['encre_acc']};font-weight:900;font-size:30px;letter-spacing:.06em;padding:10px 26px;border-radius:999px}}
h1{{font-weight:800;font-size:68px;line-height:1.08;margin-top:34px}}
.sub{{color:#B9C0CC;margin-top:18px;font-size:30px}}
.bd{{padding:50px 60px 30px}}.bd p{{margin:0 0 24px}}.bd strong{{font-weight:800}}
.bd ul,.bd ol{{list-style:none;margin:0 0 26px}}.bd li{{position:relative;padding-left:40px;margin:0 0 14px}}
.bd li:before{{content:"";position:absolute;left:6px;top:.55em;width:14px;height:14px;border-radius:4px;background:{C['acc']};outline:3px solid {C['sombre']}}}
.bd h2,.bd h3{{font-size:40px;font-weight:800;margin:40px 0 18px;padding-top:30px;border-top:3px solid {C['sombre']}}}
.bd>h2:first-child,.bd>h3:first-child{{margin-top:0;padding-top:0;border:0}}
pre{{background:{C['sombre']};color:#EDEFF2;border-radius:22px;padding:30px 34px;margin:6px 0 28px;font-family:Mono,monospace;font-size:25px;line-height:1.5;white-space:pre-wrap;word-break:break-word;border-left:10px solid {C['acc']}}}
code{{font-family:Mono,monospace;font-size:.86em;background:{rgba(C['sombre'], .1)};padding:2px 9px;border-radius:8px}}pre code{{background:none;padding:0}}
a{{color:{acc_clair};text-decoration:none;font-weight:700}}
.card{{background:#fff;border-radius:24px;padding:28px 32px;margin:0 0 20px;border:3px solid {C['sombre']};box-shadow:8px 8px 0 {C['sombre']}}}
.card b{{font-size:36px;font-weight:800;display:block;margin-bottom:6px}}.card .u{{font-family:Mono,monospace;font-size:23px;color:#4B5563;margin-top:10px;word-break:break-all}}
.ft{{margin:10px 60px 60px;padding-top:26px;border-top:3px solid {C['sombre']};display:flex;justify-content:space-between;font-weight:700;font-size:26px;color:#4B5563}}
</style>
<div class=hd><span class=tag>TU AS COMMENTÉ « {html.escape(a.mot.upper())} »</span><h1>{html.escape(titre[0].upper() + titre[1:])}</h1><div class=sub>Gratuit · à garder dans tes favoris</div></div>
<div class=bd>{md_html(corps.replace('https://', ''))}</div><div class=ft><span>{html.escape(C['handle'] or C['nom'])}</span><span>Ressource {html.escape(a.mot.lower())}</span></div>'''
    out = os.path.abspath(a.out); os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    p = out[:-4] + '.html'; open(p, 'w').write(doc)
    capturer([dict(html=p, out=out, w=1080, h=1350, page_entiere=True, blocs='.bd h2,.bd h3,.bd p,.bd li,.bd pre,.card,.ft')]); os.remove(p)
    if a.pages:
        from PIL import Image
        im = Image.open(out).convert('RGB'); H = im.height; k = 0; y = 0
        d = {}
        for top, tit in json.load(open(out + '.blocs.json')): d[top] = max(d.get(top, 0), tit)
        bl = sorted(d.items()); os.remove(out + '.blocs.json')
        while y < H - 20:
            fin = min(H, y + 1350)
            if fin < H:  # coupe juste au-dessus d'un bloc ; un titre reste avec ce qui le suit
                cands = [(top, tit) for top, tit in bl if y + 300 < top - 16 <= fin]
                if cands:
                    c = cands[-1]
                    if H - (c[0] - 16) < 240 and len(cands) > 1: c = cands[-2]   # pas de dernière page avec seulement le pied de page
                    top, _ = c; idx = bl.index(c)
                    while idx > 0 and bl[idx - 1][1] and bl[idx - 1][0] > y + 300: idx -= 1; top = bl[idx][0]
                    fin = top - 16
            k += 1; pg = Image.new('RGB', (1080, 1350), C['clair']); pg.paste(im.crop((0, y, 1080, fin)), (0, 0))
            pg.save(out[:-4] + f'_{k}.png'); y = fin
        print(f'{k} pages 1080×1350 : {out[:-4]}_N.png')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('miniature'); q.add_argument('--titre', required=True); q.add_argument('--video'); q.add_argument('--t', type=float)
    q.add_argument('--image'); q.add_argument('--detoure'); q.add_argument('--marque'); q.add_argument('--formats', default='youtube,couverture')
    q.add_argument('--out', default='miniature')
    q = sp.add_parser('carrousel'); q.add_argument('md'); q.add_argument('--marque'); q.add_argument('--out', default='carrousel')
    q = sp.add_parser('fiche'); q.add_argument('md'); q.add_argument('--mot', required=True); q.add_argument('--marque')
    q.add_argument('--pages', action='store_true'); q.add_argument('--out', default='fiche.png')
    a = ap.parse_args()
    {'miniature': miniature, 'carrousel': carrousel, 'fiche': fiche}[a.cmd](a)
