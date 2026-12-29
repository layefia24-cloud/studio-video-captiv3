import {charger,THREE} from './moteur.js';
const MAISONS=window.MAISONS||[['A','Maison 3 chambres'],['B','Villa 4 chambres'],['C','Maison avec garage'],['D','Villa à étage'],['E','Villa moderne']];
const $=i=>document.getElementById(i), YEUX=1.6, vue=$('vue');
const calme=matchMedia('(prefers-reduced-motion:reduce)').matches;
const R=new THREE.WebGLRenderer({canvas:vue,antialias:true,powerPreference:'high-performance'});
R.toneMapping=THREE.AgXToneMapping; R.toneMappingExposure=1.18;
let qual=Math.min(devicePixelRatio||1,2);
const cam=new THREE.PerspectiveCamera(70,1,.05,400); cam.up.set(0,0,1);
let M=null,N=null,G=[],niv=0,x=0,y=0,cap=0,haut=0,maquette=false,voyage=null,cible=null,code='';
const orb={az:-1.05,el:.95,r:24}, touches={}, man={x:0,y:0};

const libre=(a,b,k=niv)=>{const i=Math.floor((a-N.x0)/N.c),j=Math.floor((b-N.y0)/N.c);if(i<0||j<0||i>=N.nx||j>=N.ny)return false;const q=j*N.nx+i;return !(G[k][q>>3]>>(7-(q&7))&1)};
const sol=(a,b)=>{let z=0;if(!niv)for(const [p,q,r,s,l] of N.zones){ // montée douce au bord des niveaux surélevés
  const d=Math.min(a-p,r-a,b-q,s-b); z=Math.max(z,l*Math.min(1,Math.max(0,1+d/.8)))} return z+niv*N.etage};
let zs=0;

function taille(){const w=innerWidth,h=innerHeight;R.setPixelRatio(qual);R.setSize(w,h,false);cam.aspect=w/h;cam.fov=w<h?74:58;cam.updateProjectionMatrix();if(M)plan()}
addEventListener('resize',taille);

function viserVers(o){const d=[o[0]-x,o[1]-y,o[2]-(sol(x,y)+YEUX)];return [Math.atan2(d[1],d[0]),Math.atan2(d[2],Math.hypot(d[0],d[1]))]}
function aller(l,direct){
  if(maquette)basculer(false); cible=null; const de=[x,y,zs,cap,haut], n0=niv; niv=l.n; x=l.p[0]; y=l.p[1]; const [c,h]=viserVers(l.o), z=sol(x,y);
  if(direct||calme||n0!==l.n){cap=c;haut=h;zs=z;voyage=null;return}
  let dc=(c-de[3])%(2*Math.PI); if(dc>Math.PI)dc-=2*Math.PI; if(dc<-Math.PI)dc+=2*Math.PI;
  voyage={t:0,d:Math.min(1.6,.7+Math.hypot(x-de[0],y-de[1])*.08),de,a:[x,y,z,de[3]+dc,h]};
}
function basculer(v){maquette=v;document.body.classList.toggle('maquette',v);for(const k in M.obj){const o=M.obj[k];o.visible=!(v&&(k.startsWith('toit')||k.startsWith('plafond')))}
  boutons(); plan(); if(v)dire('Tourne la maquette avec le doigt, pince pour zoomer')}
let minuteur; function dire(t){const a=$('aide');a.hidden=false;a.style.opacity=1;a.firstChild.textContent=t;clearTimeout(minuteur);minuteur=setTimeout(()=>{a.style.opacity=0},4200)}

const pieceIci=()=>M.S.pieces.findIndex(r=>r.niv===niv&&x>=r.b[0]&&x<=r.b[3]&&y>=r.b[1]&&y<=r.b[4]);
let affiche='';
function boutons(){const b=$('bas');b.replaceChildren();const q=(t,f,on)=>{const e=document.createElement('button');e.textContent=t;e.onclick=f;if(on!==undefined)e.setAttribute('aria-pressed',on);b.append(e);return e};
  q(maquette?'Entrer':'Maquette',()=>maquette?aller(M.S.lieux[0],true):basculer(true),maquette);
  for(const l of M.S.lieux){const e=q(l.nom,()=>aller(l));e.dataset.nom=l.nom}}
function nommer(){let m=null,d=1e9;const i=pieceIci();for(const l of M.S.lieux){if(l.n!==niv||l.nom==='Couloir'&&0)continue;const same=i>=0&&M.S.pieces[i]===salle(l);const e=Math.hypot(l.p[0]-x,l.p[1]-y)+(same?0:4);if(e<d){d=e;m=l.nom}}
  if(m===affiche)return;affiche=m;$('piece').textContent=m;for(const e of $('bas').children){if(!e.dataset.nom)continue;const on=e.dataset.nom===m;e.setAttribute('aria-current',on);if(on&&!maquette){const b=$('bas');b.scrollTo({left:e.offsetLeft-b.clientWidth/2+e.clientWidth/2,behavior:calme?'auto':'smooth'})}}}
const salle=l=>M.S.pieces.find(r=>r.niv===l.n&&l.p[0]>=r.b[0]&&l.p[0]<=r.b[3]&&l.p[1]>=r.b[1]&&l.p[1]<=r.b[4]);

const P=$('plan'),pc=P.getContext('2d');let fond=null,ech=1,bx=0,by=0,nfond=-1;
function plan(){const r=M.S.pieces.filter(q=>q.niv===niv),a=Math.min(...r.map(q=>q.b[0])),b=Math.min(...r.map(q=>q.b[1])),c=Math.max(...r.map(q=>q.b[3])),d=Math.max(...r.map(q=>q.b[4])),m=innerWidth<500?118:170;
  ech=Math.min(m/(c-a),(m*1.35)/(d-b));bx=a;by=d;nfond=niv;const w=(c-a)*ech+20,h=(d-b)*ech+20,k=Math.min(3,devicePixelRatio||1);P.width=w*k;P.height=h*k;P.style.width=w+'px';P.style.height=h+'px';
  fond=document.createElement('canvas');fond.width=P.width;fond.height=P.height;const g=fond.getContext('2d');g.scale(k,k);g.translate(10,10);
  for(const q of r){g.fillStyle=q.dehors?'#cfe0c4':'#efe7d8';g.strokeStyle='#24473a';g.lineWidth=2;const X=(q.b[0]-bx)*ech,Y=(by-q.b[4])*ech,W=(q.b[3]-q.b[0])*ech,H=(q.b[4]-q.b[1])*ech;g.fillRect(X,Y,W,H);g.strokeRect(X,Y,W,H)}
  P._k=k}
function point(){if(nfond!==niv)plan();const k=P._k;pc.setTransform(1,0,0,1,0,0);pc.clearRect(0,0,P.width,P.height);pc.drawImage(fond,0,0);if(maquette)return;pc.scale(k,k);pc.translate(10+(x-bx)*ech,10+(by-y)*ech);pc.rotate(-cap);pc.fillStyle='#f0b04a90';pc.beginPath();pc.moveTo(0,0);pc.arc(0,0,26,-.5,.5);pc.fill();pc.fillStyle='#d9480f';pc.strokeStyle='#fff';pc.lineWidth=2;pc.beginPath();pc.arc(0,0,5.5,0,7);pc.fill();pc.stroke()}
P.onclick=e=>{const b=P.getBoundingClientRect(),a=(e.clientX-b.left-10)/ech+bx,c=by-(e.clientY-b.top-10)/ech;let m=null,d=1e9;for(const l of M.S.lieux){if(l.n!==niv)continue;const r=salle(l),s=r&&a>=r.b[0]&&a<=r.b[3]&&c>=r.b[1]&&c<=r.b[4],q=Math.hypot(l.p[0]-a,l.p[1]-c)+(s?0:5);if(q<d){d=q;m=l}}if(m)aller(m)};

// --- gestes : glisser pour regarder, toucher le sol pour y marcher, pincer dans la maquette
const pts=new Map();let depart=null,ecart=0;const rc=new THREE.Raycaster();
vue.addEventListener('pointerdown',e=>{vue.setPointerCapture(e.pointerId);pts.set(e.pointerId,[e.clientX,e.clientY]);depart=pts.size===1?[e.clientX,e.clientY,performance.now()]:null;ecart=0;$('liste').hidden=true;$('maison').setAttribute('aria-expanded',false)});
vue.addEventListener('pointermove',e=>{const p=pts.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];
  if(maquette&&pts.size===2){const [a,b]=[...pts.values()],av=Math.hypot(a[0]-b[0],a[1]-b[1]);p[0]=e.clientX;p[1]=e.clientY;const ap=Math.hypot(a[0]-b[0],a[1]-b[1]);orb.r=Math.min(45,Math.max(8,orb.r*av/Math.max(ap,1)));return}
  p[0]=e.clientX;p[1]=e.clientY;
  if(maquette){orb.az-=dx*.007;orb.el=Math.min(1.5,Math.max(.25,orb.el+dy*.006))}else{const s=cam.fov*Math.PI/180/innerHeight*1.25;cap+=dx*s;haut=Math.min(1.1,Math.max(-1.1,haut+dy*s));voyage=voyage&&Math.hypot(dx,dy)>1?finir():voyage}});
const finir=()=>{zs=sol(x,y);return null};
const lache=e=>{if(!pts.delete(e.pointerId))return;if(e.type==='pointerup'&&depart&&!maquette&&performance.now()-depart[2]<300&&Math.hypot(e.clientX-depart[0],e.clientY-depart[1])<9){
  rc.setFromCamera(new THREE.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),cam);const o=rc.ray.origin,d=rc.ray.direction;if(d.z<-.02){const t=(zs-o.z)/d.z,l=Math.min(t,7/Math.hypot(d.x,d.y));cible={x:o.x+d.x*l,y:o.y+d.y*l,bloc:0}}}depart=null};
vue.addEventListener('pointerup',lache);vue.addEventListener('pointercancel',lache);
vue.addEventListener('wheel',e=>{e.preventDefault();if(maquette)orb.r=Math.min(45,Math.max(8,orb.r*(1+e.deltaY*.001)));else marcher(0,-Math.sign(e.deltaY)*.25)},{passive:false});
const J=$('manche'),j=J.firstElementChild;let jid=null;
const jm=e=>{if(e.pointerId!==jid)return;const b=J.getBoundingClientRect();let a=(e.clientX-b.left-b.width/2)/44,c=(e.clientY-b.top-b.height/2)/44;const l=Math.max(1,Math.hypot(a,c));man.x=a/l;man.y=-c/l;j.style.transform=`translate(${man.x*36}px,${-man.y*36}px)`};
J.addEventListener('pointerdown',e=>{jid=e.pointerId;J.setPointerCapture(jid);cible=null;if(voyage)voyage=finir();jm(e)});J.addEventListener('pointermove',jm);
for(const t of ['pointerup','pointercancel'])J.addEventListener(t,e=>{if(e.pointerId===jid){jid=null;man.x=man.y=0;j.style.transform=''}});
const CLE={ArrowUp:'h',KeyW:'h',ArrowDown:'b',KeyS:'b',ArrowLeft:'g',ArrowRight:'d',KeyA:'pg',KeyD:'pd'};
addEventListener('keydown',e=>{if(e.key==='Escape')$('liste').hidden=true;if(CLE[e.code]&&!(e.target.closest&&e.target.closest('button,nav')&&e.code.startsWith('Arrow'))){touches[CLE[e.code]]=1;e.preventDefault()}});
addEventListener('keyup',e=>{if(CLE[e.code])touches[CLE[e.code]]=0});addEventListener('blur',()=>{for(const k in touches)touches[k]=0});

function marcher(cote,avant){const c=Math.cos(cap),s=Math.sin(cap),dx=c*avant+s*cote,dy=s*avant-c*cote;return glisser(dx,dy)}
function glisser(dx,dy){const n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.04)),x0=x,y0=y;for(let i=0;i<n;i++){const a=x+dx/n,b=y+dy/n,coince=!libre(x,y);if(coince||libre(a,b)){x=a;y=b}else if(libre(a,y))x=a;else if(libre(x,b))y=b;else break}return Math.hypot(x-x0,y-y0)}

let av=0,lent=0,nb=0;
function image(t){requestAnimationFrame(image);const dt=Math.min(.05,(t-av)/1000);const brut=t-av;av=t;if(!M||document.hidden)return;
  if(brut<400&&++nb>30){lent=lent*.95+brut*.05;if(nb>90&&lent>38&&qual>.8){qual=Math.max(.8,qual*.8);nb=0;lent=20;taille()}}
  if(maquette){const r=orb.r*(innerWidth<innerHeight?1.15:.8);cam.position.set(Math.cos(orb.el)*Math.cos(orb.az)*r,Math.cos(orb.el)*Math.sin(orb.az)*r,Math.sin(orb.el)*r);cam.lookAt(0,0,N.g.length>1?2:0);if(!pts.size&&!calme)orb.az+=dt*.06}
  else{
    let px=x,py=y,pz=zs,pc_=cap,ph=haut;
    if(voyage){const v=voyage;v.t+=dt;const u=Math.min(1,v.t/v.d),k=u*u*(3-2*u),m=(i)=>v.de[i]+(v.a[i]-v.de[i])*k;px=m(0);py=m(1);pz=m(2);cap=pc_=m(3);haut=ph=m(4);if(u>=1){voyage=null;zs=v.a[2]}}
    else{const vit=1.9*dt;cap+=((touches.g||0)-(touches.d||0))*1.9*dt;let cx=man.x+(touches.pd||0)-(touches.pg||0),ay=man.y+(touches.h||0)-(touches.b||0);
      if(cx||ay){cible=null;marcher(cx*vit*.8,ay*vit)}
      else if(cible){const dx=cible.x-x,dy=cible.y-y,l=Math.hypot(dx,dy);if(l<.08)cible=null;else{const f=glisser(dx/l*Math.min(l,vit),dy/l*Math.min(l,vit));cible.bloc=f<vit*.3?cible.bloc+dt:0;if(cible.bloc>.25)cible=null}}
      zs+=(sol(x,y)-zs)*Math.min(1,dt*9);px=x;py=y;pz=zs;pc_=cap;ph=haut}
    cam.position.set(px,py,pz+YEUX);cam.lookAt(px+Math.cos(pc_)*Math.cos(ph),py+Math.sin(pc_)*Math.cos(ph),pz+YEUX+Math.sin(ph));
    if(!voyage)nommer()}
  M.dome.position.copy(cam.position);R.render(M.scene,cam);point()}

async function ouvrir(c){
  code=c;const nom=MAISONS.find(m=>m[0]===c)[1],b=document.querySelector('#attente b');$('attente').classList.remove('fini');$('etat').textContent='Ouverture : '+nom+'…';b.style.width='3%';$('maison').firstElementChild.textContent=nom;
  for(const e of $('liste').children)e.setAttribute('aria-current',e.dataset.c===c);
  if(M){M.scene.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material){for(const u of Object.values(o.material.uniforms||{}))if(u.value&&u.value.isTexture)u.value.dispose();o.material.dispose()}});M=null}
  try{const m=await charger('./'+c+'/','./tex/',{ext:'webp',aniso:4,progres:u=>{if(code===c)b.style.width=5+u*88+'%'}});if(code!==c)return;
    $('etat').textContent='Lumière et reflets…';await new Promise(r=>setTimeout(r,30));N=m.S.nav;G=N.g.map(s=>Uint8Array.from(atob(s),q=>q.charCodeAt(0)));M=m;M.refleter(R,128);R.setRenderTarget(null);
    affiche='';maquette=false;document.body.classList.remove('maquette');for(const k in M.obj)M.obj[k].visible=true;const d=M.S.pieces;orb.r=1.55*Math.hypot(Math.max(...d.map(q=>q.b[3]))-Math.min(...d.map(q=>q.b[0])),Math.max(...d.map(q=>q.b[4]))-Math.min(...d.map(q=>q.b[1])));
    nfond=-1;niv=0;taille();boutons();aller(M.S.lieux[0],true);b.style.width='100%';$('attente').classList.add('fini');
    dire(matchMedia('(pointer:coarse)').matches?'Glisse le doigt pour regarder, touche le sol pour y marcher':'Glisse pour regarder, clique le sol pour y marcher, ou utilise les flèches');if(location.hash!=='#maison-'+c.toLowerCase())history.replaceState(null,'','#maison-'+c.toLowerCase());
  }catch(e){console.error(e);$('etat').textContent='La maison ne s’est pas ouverte. Vérifie ta connexion puis recharge la page.'}}
for(const [c,n] of MAISONS){const e=document.createElement('button');e.textContent=n;e.dataset.c=c;e.onclick=()=>{$('liste').hidden=true;$('maison').setAttribute('aria-expanded',false);if(c!==code)ouvrir(c)};$('liste').append(e)}
$('maison').onclick=()=>{const l=$('liste');l.hidden=!l.hidden;$('maison').setAttribute('aria-expanded',!l.hidden)};
const depuis=()=>{const c=(location.hash.match(/^#maison-([a-e])$/)||[])[1];return c&&MAISONS.some(m=>m[0]===c.toUpperCase())?c.toUpperCase():null};
addEventListener('hashchange',()=>{const c=depuis();if(c&&c!==code)ouvrir(c)});
window.visite={aller:n=>aller(M.S.lieux.find(l=>l.nom===n),true),basculer,etat:()=>({x,y,zs,niv,cap,maquette,affiche,cible}),marcher,pret:()=>!!M&&$('attente').classList.contains('fini')};
taille();requestAnimationFrame(image);ouvrir(depuis()||MAISONS[0][0]);
