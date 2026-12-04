#!/usr/bin/env python3
"""Galerie d'exemples vidéo : pour quelqu'un qui n'a pas de vidéo de référence à fournir.

Les vidéos d'exemple sont dans exemples/ (liste et description dans exemples/exemples.json).
On les montre seulement si la personne le veut ; elle dit ensuite ce qui lui plaît
(« J'aime 1 et 5, pas le 3 ») et on part du style choisi (scène, modèle de config).

Usage :
  python3 exemples.py --liste                      # la liste numérotée, par type
  python3 exemples.py --type pub --out galerie     # les exemples d'un type (face, sans-visage, demo, pub ; plusieurs : pub,face)
  python3 exemples.py --out galerie                # tous les exemples
  python3 exemples.py --choix 1,5                  # fiche des exemples choisis : scène, modèle, documentation

Produit dans --out (tout reste léger pour s'ouvrir dans Claude, sur téléphone comme sur ordinateur) :
  - planche.jpg : une ligne de 5 images par exemple, numérotée (une seule image, environ 0,5 Mo) : à envoyer en premier ;
  - les vidéos <n>_<id>.mp4 (0,8 à 1,9 Mo chacune) : à envoyer une par une, seulement celles que la personne veut voir ;
  - choix.txt : les titres numérotés, prêts pour la question à choix.
Option --page : ajoute galerie.html, page légère (aperçus, « J'aime » / « Pas pour moi », « Copier mes choix ») qui lit
les vidéos posées à côté d'elle : elle ne marche qu'ouverte depuis le dossier complet (ordinateur), pas envoyée seule.
"""
import argparse, base64, html, io, json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(HERE, '..', 'exemples')
FONTS = os.path.join(HERE, 'fonts')
# pas d'exemple dédié pour un type : on montre les plus proches
PROCHES = {'demo': ['pub', 'sans-visage']}


def ff():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return 'ffmpeg'


def charge():
    return json.load(open(os.path.join(EX, 'exemples.json'), encoding='utf-8'))


def selection(data, types):
    if not types: return data['exemples'], []
    voulus, notes = [], []
    for t in types:
        if t not in data['types']: sys.exit(f"type inconnu : {t} (choix : {', '.join(data['types'])})")
        if not any(e['type'] == t for e in data['exemples']) and t in PROCHES:
            notes.append(f"Pas encore d'exemple « {data['types'][t]} » : voici les plus proches.")
            voulus += PROCHES[t]
        else: voulus.append(t)
    return [e for e in data['exemples'] if e['type'] in voulus], notes


def duree(path):
    try:
        out = subprocess.run([ff(), '-i', path], capture_output=True, text=True).stderr
        h, m, s = out.split('Duration: ')[1].split(',')[0].split(':')
        return int(h) * 3600 + int(m) * 60 + float(s)
    except Exception: return 30.0


def images(path, n=5, h=320):
    """n images réparties dans la vidéo, hauteur h."""
    d, ims = duree(path), []
    for i in range(n):
        t = d * (i + .5) / n
        r = subprocess.run([ff(), '-v', 'error', '-ss', f'{t:.2f}', '-i', path, '-frames:v', '1', '-vf', f'scale=-2:{h}', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                           capture_output=True)
        if r.stdout: ims.append(Image.open(io.BytesIO(r.stdout)).convert('RGB'))
    return ims


def police(nom, taille):
    try: return ImageFont.truetype(os.path.join(FONTS, nom), taille)
    except Exception: return ImageFont.load_default()


def planche(exs, out):
    H, pad, tete = 320, 16, 62
    lignes = []
    for e in exs:
        ims = images(os.path.join(EX, e['id'] + '.mp4'), 5, H)
        w = sum(i.width for i in ims) + pad * (len(ims) + 1)
        L = Image.new('RGB', (max(w, 900), H + tete + pad), '#f6f3ee')
        d = ImageDraw.Draw(L)
        d.text((pad, 14), f"{e['n']}. {e['titre']}", font=police('Poppins-Bold.ttf', 30), fill='#16130f')
        d.text((pad + 12 + d.textlength(f"{e['n']}. {e['titre']}", font=police('Poppins-Bold.ttf', 30)), 24),
               f"· rythme {e['rythme']}", font=police('Poppins-Medium.ttf', 20), fill='#8a8178')
        x = pad
        for im in ims: L.paste(im, (x, tete)); x += im.width + pad
        lignes.append(L)
    W = max(l.width for l in lignes)
    P = Image.new('RGB', (W, sum(l.height for l in lignes)), '#f6f3ee')
    y = 0
    for l in lignes: P.paste(l, (0, y)); y += l.height
    P.save(os.path.join(out, 'planche.jpg'), quality=86)


PAGE = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Exemples de vidéos</title><style>
:root{--bg:#f6f3ee;--card:#fff;--ink:#16130f;--mut:#7a7168;--line:#e7e1d8;--ok:#2f8f55;--no:#c94a3a}
@media (prefers-color-scheme:dark){:root{--bg:#141210;--card:#1f1c19;--ink:#f3efe9;--mut:#a59c92;--line:#332e29}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{max-width:1100px;margin:0 auto;padding:28px 16px 120px}h1{font-size:28px;margin:0 0 6px}p.lead{color:var(--mut);margin:0 0 22px}
.note{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:0 0 18px;color:var(--mut)}
h2{font-size:15px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);margin:28px 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}
.c{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column;transition:border-color .2s,box-shadow .2s}
.c.oui{border-color:var(--ok);box-shadow:0 0 0 2px var(--ok)}.c.non{opacity:.55}
video{width:100%;aspect-ratio:9/16;background:#000;display:block}
.b{padding:12px 14px 14px;display:flex;flex-direction:column;gap:6px;flex:1}.t{font-weight:700;font-size:16px}.n{color:var(--mut);font-weight:600;margin-right:4px}
.s{color:var(--mut);font-size:14px}.tag{font-size:12px;color:var(--mut)}
.btns{display:flex;gap:8px;margin-top:auto;padding-top:8px}
button{font:inherit;font-size:14px;font-weight:600;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--ink);padding:8px 12px;cursor:pointer;flex:1}
.c.oui .like{background:var(--ok);border-color:var(--ok);color:#fff}.c.non .nope{background:var(--no);border-color:var(--no);color:#fff}
.bar{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:12px 16px;display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap}
.bar span{color:var(--mut);font-size:14px}.bar button{flex:0 0 auto;background:var(--ink);color:var(--bg);border-color:var(--ink);padding:10px 18px}
</style></head><body><main><h1>Exemples de vidéos</h1>
<p class="lead">Ouvre cette page depuis le dossier des exemples (les vidéos doivent être à côté). Regarde les exemples, touche « J'aime » sur ceux qui te plaisent (et « Pas pour moi » sur les autres), puis « Copier mes choix » et colle le résultat dans la conversation.</p>
__NOTES__ __SECTIONS__</main>
<div class="bar"><span id="res">Aucun choix pour l'instant</span><button id="cp">Copier mes choix</button></div>
<script>
const st={};const res=document.getElementById('res');
function txt(){const o=Object.keys(st).filter(k=>st[k]==='oui'),n=Object.keys(st).filter(k=>st[k]==='non');
 if(!o.length&&!n.length)return'';return 'Exemples — J\\'aime : '+(o.join(', ')||'aucun')+(n.length?' · Pas pour moi : '+n.join(', '):'');}
document.querySelectorAll('.c').forEach(c=>{const id=c.dataset.n;
 c.querySelector('.like').onclick=()=>{st[id]=st[id]==='oui'?null:'oui';maj(c,id)};
 c.querySelector('.nope').onclick=()=>{st[id]=st[id]==='non'?null:'non';maj(c,id)};});
function maj(c,id){c.classList.toggle('oui',st[id]==='oui');c.classList.toggle('non',st[id]==='non');if(!st[id])delete st[id];res.textContent=txt()||'Aucun choix pour l\\'instant';}
document.getElementById('cp').onclick=async()=>{const t=txt();if(!t){res.textContent='Choisis au moins un exemple';return}
 try{await navigator.clipboard.writeText(t);res.textContent='Copié : '+t}catch(e){res.textContent=t+'  (copie-le à la main)'}};
</script></body></html>"""


def page(exs, data, notes, out):
    par_type = {}
    for e in exs: par_type.setdefault(e['type'], []).append(e)
    sec = []
    for t, lst in par_type.items():
        cartes = []
        for e in lst:
            nom = f"{e['n']}_{e['id']}.mp4"
            src = nom
            poster = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(EX, e['id'] + '.jpg'), 'rb').read()).decode()
            cartes.append(f"""<div class="c" data-n="{e['n']}"><video controls playsinline preload="metadata" poster="{poster}" src="{src}"></video>
<div class="b"><div class="t"><span class="n">{e['n']}.</span>{html.escape(e['titre'])}</div><div class="s">{html.escape(e['style'])}</div>
<div class="tag">Rythme {html.escape(e['rythme'])} · pour {html.escape(e['pour'])}</div>
<div class="btns"><button class="like">J'aime</button><button class="nope">Pas pour moi</button></div></div></div>""")
        sec.append(f"<h2>{html.escape(data['types'][t])}</h2><div class=\"grid\">{''.join(cartes)}</div>")
    n = ''.join(f'<div class="note">{html.escape(x)}</div>' for x in notes)
    open(os.path.join(out, 'galerie.html'), 'w', encoding='utf-8').write(PAGE.replace('__NOTES__', n).replace('__SECTIONS__', ''.join(sec)))


def main():
    ap = argparse.ArgumentParser(description="Galerie d'exemples vidéo")
    ap.add_argument('--type', default='', help='face, sans-visage, demo, pub (plusieurs : pub,face) ; vide = tout')
    ap.add_argument('--out', help='dossier de sortie')
    ap.add_argument('--liste', action='store_true')
    ap.add_argument('--choix', help='numéros choisis, ex. 1,5 : affiche la fiche de fabrication')
    ap.add_argument('--page', action='store_true', help='ajoute galerie.html (légère, lit les vidéos du dossier)')
    ap.add_argument('--sans-planche', action='store_true')
    a = ap.parse_args()
    data = charge()
    exs, notes = selection(data, [t.strip() for t in a.type.split(',') if t.strip()])
    if a.choix:
        nums = {int(x) for x in a.choix.replace(' ', '').split(',') if x}
        for e in data['exemples']:
            if e['n'] in nums:
                print(f"{e['n']}. {e['titre']} ({data['types'][e['type']]})\n   style : {e['style']}\n   rythme : {e['rythme']}"
                      f"\n   scène du moteur : {e['scene']} · modèle : {e['modele']} · réglages : {e['doc']}\n   vidéo : exemples/{e['id']}.mp4")
        return
    if a.liste or not a.out:
        for x in notes: print(x)
        cur = None
        for e in exs:
            if e['type'] != cur: cur = e['type']; print(f"\n{data['types'][cur]}")
            print(f"  {e['n']}. {e['titre']} — {e['style']} (rythme {e['rythme']})")
        return
    os.makedirs(a.out, exist_ok=True)
    for e in exs: shutil.copy(os.path.join(EX, e['id'] + '.mp4'), os.path.join(a.out, f"{e['n']}_{e['id']}.mp4"))
    if a.page: page(exs, data, notes, a.out)
    if not a.sans_planche: planche(exs, a.out)
    with open(os.path.join(a.out, 'choix.txt'), 'w', encoding='utf-8') as f:
        for x in notes: f.write(x + '\n')
        for e in exs: f.write(f"{e['n']}. {e['titre']} ({data['types'][e['type']]}, rythme {e['rythme']}) : {e['style']}\n")
    for x in notes: print(x)
    print(f"✓ {len(exs)} exemples dans {a.out} : " + ('' if a.sans_planche else 'planche.jpg, ') + 'vidéos <n>_<id>.mp4, choix.txt' + (', galerie.html' if a.page else ''))


if __name__ == '__main__':
    main()
