#!/usr/bin/env python3
"""Page de validation pour le client : il regarde la vidéo, pose ses retours au bon moment, valide ou demande
des retouches, et t'envoie le tout en un message WhatsApp (ou le copie). Fini les vocaux « vers le milieu… ».

  python3 validation.py video.mp4 --nom client_sujet_v1 [--marque marque.json] [--whatsapp 221771234567]
        [--autres video_4x5.mp4 …] [--out validation_client_sujet_v1]
  → validation_<nom>/index.html + la ou les vidéos. Page autonome, sans serveur ni compte :
    envoie le dossier zippé, ou mets-le en ligne (Netlify, Google Drive en site, ton hébergement) et envoie le lien.

Le numéro WhatsApp est celui qui RECOIT les retours (le tien, freelance ou agence), au format international
sans + ni espaces. Les retours restent aussi dans le navigateur du client s'il ferme la page.
"""
import argparse, html, json, os, shutil

PAGE = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITRE__</title>
<style>
:root{--c:__COUL__;--ink:#14161a;--bg:#f4f2ee;--card:#fff;--mute:#6b7076;--line:#e3dfd8;--on:__ON__}
@media (prefers-color-scheme:dark){:root{--ink:#eef0f2;--bg:#121418;--card:#1b1e24;--mute:#9aa0a8;--line:#2a2e36}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
.w{max-width:1040px;margin:0 auto;padding:20px 16px 60px}
h1{font-size:22px;margin:4px 0 2px}.s{color:var(--mute);margin:0 0 18px;font-size:14px}
.g{display:grid;grid-template-columns:minmax(0,420px) 1fr;gap:22px;align-items:start}
@media(max-width:760px){.g{grid-template-columns:1fr}}
video{width:100%;border-radius:16px;background:#000;display:block;max-height:78vh}
.tabs{display:flex;gap:8px;margin:0 0 10px;flex-wrap:wrap}.tabs button{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:6px 14px;font-weight:600;cursor:pointer}
.tabs button.on{background:var(--c);color:var(--on);border-color:var(--c)}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px}
.b{display:inline-flex;align-items:center;gap:8px;border:0;border-radius:12px;padding:12px 16px;font-weight:700;font-size:15px;cursor:pointer}
.p{background:var(--c);color:var(--on)}.o{background:transparent;color:var(--ink);border:1.5px solid var(--line)}
.ok{background:#15803d;color:#fff}
textarea{width:100%;min-height:70px;border:1.5px solid var(--line);border-radius:12px;padding:10px;font:inherit;background:var(--bg);color:var(--ink);resize:vertical}
.t{font-variant-numeric:tabular-nums;font-weight:800;color:var(--c);cursor:pointer;margin-right:8px;background:none;border:0;font-size:15px;padding:0}
ul{list-style:none;padding:0;margin:12px 0}li{padding:10px 0;border-top:1px solid var(--line);display:flex;gap:6px;align-items:flex-start}
li span{flex:1}li .x{background:none;border:0;color:var(--mute);cursor:pointer;font-size:18px}
.row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}.hint{color:var(--mute);font-size:13px;margin:6px 0 0}
.st{margin-top:14px;padding:10px 12px;border-radius:10px;background:var(--bg);font-weight:600;display:none}
</style></head><body><div class="w">
<h1>__TITRE__</h1><p class="s">__SOUS__</p>
<div class="g"><div>
__TABS__
<video id="v" src="__SRC0__" controls playsinline preload="metadata"></video>
<p class="hint">Mets la vidéo en pause au moment voulu, puis écris ton retour : le moment est noté tout seul.</p>
</div><div class="card">
<label for="c"><b>Ton retour à <span id="now">0:00</span></b></label>
<textarea id="c" placeholder="Ex. : le texte cache le produit, mets plutôt le prix en grand"></textarea>
<div class="row"><button class="b p" id="add">Ajouter ce retour</button></div>
<ul id="l"></ul>
<div class="row">
<button class="b ok" id="valid">✓ Je valide cette version</button>
<button class="b p" id="wa">Envoyer mes retours sur WhatsApp</button>
<button class="b o" id="cp">Copier</button></div>
<div class="st" id="st"></div>
</div></div></div>
<script>
const NOM=__NOM__,WA=__WA__,FMT=__FMTS__,KEY='val_'+NOM;const v=document.getElementById('v');let fmt=0;
let R=[];try{R=JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){}
const mm=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(R))}catch(e){}};
function draw(){const l=document.getElementById('l');l.innerHTML='';R.sort((a,b)=>a.t-b.t).forEach((r,i)=>{const li=document.createElement('li');
 const b=document.createElement('button');b.className='t';b.textContent=mm(r.t);b.onclick=()=>{v.currentTime=r.t;v.play()};
 const s=document.createElement('span');s.textContent=(FMT.length>1?'['+r.f+'] ':'')+r.c;const x=document.createElement('button');x.className='x';x.textContent='×';x.title='Retirer';
 x.onclick=()=>{R.splice(i,1);save();draw()};li.append(b,s,x);l.append(li)})}
v.addEventListener('timeupdate',()=>document.getElementById('now').textContent=mm(v.currentTime));
document.getElementById('c').addEventListener('focus',()=>v.pause());
document.getElementById('add').onclick=()=>{const c=document.getElementById('c');if(!c.value.trim())return;R.push({t:v.currentTime,c:c.value.trim(),f:FMT[fmt][0]});c.value='';save();draw()};
document.querySelectorAll('.tabs button').forEach((b,i)=>b.onclick=()=>{fmt=i;v.src=FMT[i][1];document.querySelectorAll('.tabs button').forEach((x,j)=>x.classList.toggle('on',j==i))});
function texte(ok){return ok?`✅ ${NOM} : je valide cette version.`+(R.length?'\nPetites remarques :\n'+R.map(r=>`- à ${mm(r.t)}${FMT.length>1?' ('+r.f+')':''} : ${r.c}`).join('\n'):'')
 :`✏️ ${NOM} : mes retours (${R.length})\n`+R.map(r=>`- à ${mm(r.t)}${FMT.length>1?' ('+r.f+')':''} : ${r.c}`).join('\n')}
function msg(s){const e=document.getElementById('st');e.textContent=s;e.style.display='block'}
function envoie(ok){const t=texte(ok);if(WA){window.open('https://wa.me/'+WA+'?text='+encodeURIComponent(t),'_blank')}else{navigator.clipboard.writeText(t).then(()=>msg('Copié : colle-le dans ton message.'),()=>msg(t))}}
document.getElementById('wa').onclick=()=>{if(!R.length){msg('Ajoute au moins un retour, ou valide la version.');return}envoie(false)};
document.getElementById('valid').onclick=()=>{envoie(true);msg('Merci ! Ta validation est prête à envoyer.')};
document.getElementById('cp').onclick=()=>navigator.clipboard.writeText(texte(false)).then(()=>msg('Retours copiés.'),()=>msg(texte(false)));
draw();
</script></body></html>'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--nom', required=True); ap.add_argument('--marque')
    ap.add_argument('--whatsapp', default=''); ap.add_argument('--autres', nargs='*', default=[]); ap.add_argument('--out')
    a = ap.parse_args()
    m = json.load(open(a.marque)) if a.marque else {}
    coul = (m.get('couleurs') or {}).get('primaire', '#E3262D')
    from marque import contraste
    on = '#FFFFFF' if contraste('#FFFFFF', coul) >= contraste('#111111', coul) else '#111111'
    out = a.out or f'validation_{a.nom}'
    os.makedirs(out, exist_ok=True)
    fmts = []
    for v in [a.video] + a.autres:
        shutil.copy(v, os.path.join(out, os.path.basename(v)))
        nb = os.path.basename(v)
        lab = max((f for f in ('9x16', '4x5', '1x1', '16x9') if f in nb), key=nb.rfind, default='vidéo')
        fmts.append([lab.replace('x', ':'), os.path.basename(v)])
    tabs = ''
    if len(fmts) > 1:
        tabs = '<div class="tabs">' + ''.join(f'<button class="{"on" if i == 0 else ""}">{html.escape(f[0])}</button>' for i, f in enumerate(fmts)) + '</div>'
    titre = f'Validation · {a.nom}'
    sous = (f'{html.escape(m.get("nom", ""))} · ' if m.get('nom') else '') + 'Regarde la vidéo en entier, puis valide ou laisse tes retours au bon moment.'
    wa = ''.join(c for c in a.whatsapp if c.isdigit())
    p = (PAGE.replace('__TITRE__', html.escape(titre)).replace('__SOUS__', sous).replace('__COUL__', coul).replace('__ON__', on)
         .replace('__TABS__', tabs).replace('__SRC0__', html.escape(fmts[0][1])).replace('__NOM__', json.dumps(a.nom))
         .replace('__WA__', json.dumps(wa)).replace('__FMTS__', json.dumps(fmts, ensure_ascii=False)))
    open(os.path.join(out, 'index.html'), 'w').write(p)
    print(f'Page de validation : {out}/index.html ({len(fmts)} vidéo(s)) ; retours envoyés {"au +" + wa + " sur WhatsApp" if wa else "par copier-coller"}')


if __name__ == '__main__':
    main()
