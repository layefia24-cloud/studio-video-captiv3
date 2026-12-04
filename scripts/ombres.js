/* =====================================================================
   OMBRES — scène "type":"ombres" : rendu premium « papier et cartes à
   ombres douces » (look des Reels tech : interface en haut, personne en
   bas, sous-titre en pastille noire entre les deux).

   Règles de design reprises du skill d'Emil Kowalski (outils/emil-skills,
   licence MIT) : ombres en plusieurs couches très transparentes plutôt
   qu'une bordure franche, entrées en ease-out (jamais ease-in), une seule
   entrée par conteneur, décalages inégaux (le principal d'abord), sorties
   courtes et simultanées, surfaces qui « se matérialisent » (flou + échelle
   + opacité ensemble).

   Mise en page (champ "layout") :
     split : cartes dans le haut (0 → split), personne dans le bas ;
     full  : cartes en plein écran (2 s maximum, puis retour à la personne) ;
     face  : personne en plein écran, cartes éventuelles par-dessus.
   Positions des cartes : x, y en fractions de la zone des cartes ; tailles
   en px pour une largeur de 1080 (mises à l'échelle toutes seules).
   Temps des cartes (at, out) : secondes depuis t0. Réglages : references/ombres.md
   ===================================================================== */
(function(){
const TAU=Math.PI*2,SANS='Inter',MONO='JetBrains Mono';
let k=1;                                   // échelle : W/1080
const O=()=>Object.assign({blue:'#2f7bf6',ink:'#111214',mute:'#8a8f98',paper:'#efeeea',green:'#16a34a',red:'#ef4444',gold:'#f5b301'},(C.ombres&&C.ombres.colors)||{});
let P={};
const hex2=h=>{h=String(h).replace('#','');if(h.length==3)h=h.split('').map(c=>c+c).join('');return [0,2,4].map(i=>parseInt(h.slice(i,i+2),16)||0)};
const rgba=(h,a)=>`rgba(${hex2(h).join(',')},${a})`;
const out4=v=>1-Math.pow(1-cl(v),4);                       // ease-out (entrées)
const back=v=>{v=cl(v);const c=1.4;return 1+(c+1)*Math.pow(v-1,3)+c*Math.pow(v-1,2)}; // petit dépassement (pastilles, coches)
const F=(w,s,fam=SANS)=>`${w} ${s}px "${fam}"`;

/* ---------- icônes (traits simples, boîte 24×24) ---------- */
const IC={check:'M5 12.5l4.5 4.5L19 7.5',x:'M6 6l12 12M18 6L6 18',plus:'M12 5v14M5 12h14',
 heart:'M12 20s-7.5-4.6-9.3-9.2A4.9 4.9 0 0 1 12 6.4a4.9 4.9 0 0 1 9.3 4.4C19.5 15.4 12 20 12 20z',
 share:'M4 13v6a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-6M12 3.5v12M7.5 8L12 3.5 16.5 8',bookmark:'M6.5 3.5h11v17l-5.5-3.8-5.5 3.8z',
 clock:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5.2l3.4 2',store:'M3.5 9.5L5.3 4h13.4l1.8 5.5M4.5 9.5V20h15V9.5M3.5 9.5h17M9.5 20v-5h5v5',
 doc:'M6 2.5h8.5l4.5 4.5v14.5H6zM14 2.5V7h5M9 12.5h6.5M9 16.5h6.5',play:'M8 5.5v13l10.5-6.5z',spark:'M12 3l1.9 5.6L19.5 10.5l-5.6 1.9L12 18l-1.9-5.6L4.5 10.5l5.6-1.9z',
 send:'M4 11.5L20 4l-7.5 16-2.2-6.3z',user:'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.5 20.5c1.2-3.8 4-5.5 7.5-5.5s6.3 1.7 7.5 5.5',film:'M4 4.5h16v15H4zM8 4.5v15M16 4.5v15M4 9h4M4 15h4M16 9h4M16 15h4',
 bolt:'M13 2.5L5 13.5h6l-1 8 8-11h-6z',cap:'M2.5 9.5L12 5l9.5 4.5L12 14zM6.5 11.5v4.5c3.3 2.6 7.7 2.6 11 0v-4.5',msg:'M4 5h16v11H9l-5 4z',cam:'M3.5 7.5h11v9h-11zM14.5 10.5l6-3v9l-6-3z',
 chart:'M4 20V10M10 20V4M16 20v-7M21 20H3',bell:'M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15zM10 20.5a2 2 0 0 0 4 0',euro:'M17.5 6.5A7 7 0 1 0 17.5 17.5M4 10h9M4 14h9',
 arrow:'M5 12h14M13 6l6 6-6 6',down:'M12 5v14M6 13l6 6 6-6',tag:'M3.5 12.5V4h8.5l8.5 8.5-8 8zM8 8.5h.01',lock:'M6 11h12v9.5H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3',gift:'M4 11h16v9.5H4zM3 7.5h18V11H3zM12 7.5v13M12 7.5S10.5 3.5 8 3.8 7.5 7.5 12 7.5zM12 7.5s1.5-4 4-3.7.5 3.7-4 3.7z',
 mic:'M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21',cut:'M6 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM8.2 7.8L20 19M8.2 16.2L20 5',
 cc:'M3.5 5.5h17v13h-17zM10.5 10a2.5 2.5 0 1 0 0 4M17 10a2.5 2.5 0 1 0 0 4',mute:'M4 9.5h4l5-4v13l-5-4H4zM16.5 9.5l5 5M21.5 9.5l-5 5',eye:'M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z',
 sun:'M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8'};
const PATH={};
function icon(n,X,Y,s,col,o={}){if(!IC[n])return;PATH[n]=PATH[n]||new Path2D(IC[n]);x.save();x.translate(X-s/2,Y-s/2);x.scale(s/24,s/24);x.lineWidth=o.lw||2.1;x.lineCap='round';x.lineJoin='round';
 if(o.fill){x.fillStyle=col;x.fill(PATH[n])}if(o.fill!=='only'){x.strokeStyle=col;x.stroke(PATH[n])}x.restore()}

/* ---------- fond papier (texture fine + lumière douce) ---------- */
let GRAIN=null;
function grain(){if(GRAIN)return GRAIN;const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),d=g.createImageData(256,256);
 for(let i=0;i<d.data.length;i+=4){const v=Math.random();const s=v<.5?0:255;d.data[i]=d.data[i+1]=d.data[i+2]=s;d.data[i+3]=Math.floor(Math.abs(v-.5)*2*16)}g.putImageData(d,0,0);GRAIN=c;return c}
function paper(y0,y1){const h=y1-y0;x.save();x.beginPath();x.rect(0,y0,W,h);x.clip();x.fillStyle=P.paper;x.fillRect(0,y0,W,h);
 const g=x.createRadialGradient(W*.5,y0+h*.28,0,W*.5,y0+h*.45,Math.max(W,h)*.85);g.addColorStop(0,'rgba(255,255,255,.75)');g.addColorStop(.55,'rgba(255,255,255,.12)');g.addColorStop(1,'rgba(90,86,78,.16)');x.fillStyle=g;x.fillRect(0,y0,W,h);
 x.globalAlpha=.9;x.fillStyle=x.createPattern(grain(),'repeat');x.fillRect(0,y0,W,h);x.restore()}

/* ---------- surface à ombres douces ----------
   4 couches très transparentes (contact, proche, moyenne, ambiante) + filet
   intérieur clair + contour à 6 % : la carte flotte au lieu d'être « encadrée ». */
const SH=[[1,2,.07],[4,10,.06],[12,28,.065],[28,64,.08]];
function rr(X,Y,w,h,r){x.beginPath();x.roundRect(X,Y,w,h,Math.min(r,h/2,w/2))}
function card(X,Y,w,h,o={}){const r=(o.r??22)*k,lift=o.lift??1;
 x.save();rr(X,Y,w,h,r);x.fillStyle=o.fill||'#ffffff';
 for(const [oy,b,a] of SH){x.shadowColor=`rgba(17,20,28,${a*(o.dark?2.2:1)*(o.sa??1)})`;x.shadowBlur=b*k*lift;x.shadowOffsetY=oy*k*lift;x.fill()}
 x.shadowColor='transparent';x.fill();
 x.lineWidth=Math.max(1,1.2*k);x.strokeStyle=o.dark?'rgba(255,255,255,.08)':'rgba(17,20,28,.07)';x.stroke();
 if(!o.dark){x.save();x.clip();x.strokeStyle='rgba(255,255,255,.9)';x.lineWidth=2*k;x.beginPath();x.moveTo(X+r,Y+1*k);x.lineTo(X+w-r,Y+1*k);x.stroke();x.restore()}
 if(o.ring){x.lineWidth=3*k;x.strokeStyle=rgba(P.blue,.95*o.ring);x.shadowColor=rgba(P.blue,.35*o.ring);x.shadowBlur=18*k;rr(X-4*k,Y-4*k,w+8*k,h+8*k,r+4*k);x.stroke()}
 x.restore()}
function text(s,X,Y,size,o={}){x.save();x.font=F(o.w||600,size*k,o.fam||SANS);x.fillStyle=o.col||P.ink;x.textAlign=o.al||'left';x.textBaseline=o.base||'middle';x.letterSpacing=(o.ls??-size*.02)*k+'px';if(o.a!=null)x.globalAlpha*=o.a;x.fillText(s,X,Y);const w=x.measureText(s).width;x.restore();return w}
function tw(s,size,w=600,fam=SANS,ls){x.save();x.font=F(w,size*k,fam);x.letterSpacing=(ls??-size*.02)*k+'px';const v=x.measureText(s).width;x.restore();return v}
function pill(s,X,Y,o={}){const sz=o.size||26,pad=(o.pad||16)*k,ic=o.icon?sz*1.05*k:0,w=tw(s,sz,o.w||700)+pad*2+(ic?ic+8*k:0),h=sz*1.9*k;
 x.save();rr(X-w/2,Y-h/2,w,h,h/2);x.fillStyle=o.bg||P.blue;if(o.shadow!==false){x.shadowColor='rgba(17,20,28,.18)';x.shadowBlur=14*k;x.shadowOffsetY=5*k}x.fill();x.restore();
 if(ic)icon(o.icon,X-w/2+pad+ic/2,Y,ic,o.col||'#fff',{lw:2.6});text(s,X-w/2+pad+(ic?ic+8*k:0),Y+1*k,sz,{w:o.w||700,col:o.col||'#fff'});return w}

/* ---------- apparition d'une carte (se matérialise : opacité + échelle + flou + montée) ---------- */
function appear(lt,L,sc,fn){const at=L.at||0,d=L.din??.42,e=out4(rp(lt,at,at+d));if(e<=0)return;
 const end=L.out??(sc.t1-sc.t0),xo=sc.hold||L.hold?0:out4(rp(lt,end-(L.dout??.16),end));const a=e*(1-xo);if(a<=0)return;
 x.save();x.globalAlpha*=a;const bl=(1-e)*10*k;if(bl>.4)x.filter=`blur(${bl.toFixed(1)}px)`;
 const s=(L.from??.94)+(1-(L.from??.94))*e;const dy=(1-e)*(L.rise??26)*k;x.translate(L._x,L._y+dy);x.scale(s*(1-xo*.03),s*(1-xo*.03));x.translate(-L._x,-L._y);fn(e,a);x.restore()}

/* ---------- les cartes ---------- */
const KIND={};
// Titre : lignes en gras, *mot* en blanc sur une boîte bleue qui se déroule.
KIND.headline=(L,lt,sc)=>{const lines=[].concat(L.lines||L.text||[]),S=L.size||88,lh=S*1.12*k;const y0=L._y-(lines.length-1)*lh/2;
 lines.forEach((ln,i)=>{const parts=ln.split(/(\*[^*]+\*)/).filter(Boolean),ww=parts.map(p=>tw(p.replace(/\*/g,''),S,800)),tot=ww.reduce((a,b)=>a+b,0);let cx=L._x-tot/2;const Y=y0+i*lh;
  parts.forEach((p,j)=>{const hl=p.startsWith('*'),s=p.replace(/\*/g,'');if(hl){const at=(L.at||0)+(L.boxAt??.25)+i*.08,e=out4(rp(lt,at,at+.35));const pad=10*k;x.save();rr(cx-pad,Y-S*.6*k,(ww[j]+pad*2)*e,S*1.18*k,12*k);x.fillStyle=L.box||P.blue;x.fill();x.restore();text(s,cx,Y+S*.04*k,S,{w:800,col:e>.5?'#fff':P.ink})}else text(s,cx,Y+S*.04*k,S,{w:800,col:L.col||P.ink});cx+=ww[j]})})};
// Notification façon téléphone.
KIND.notif=(L,lt,sc)=>{const w=(L.w||820)*k,h=(L.h||170)*k,X=L._x-w/2,Y=L._y-h/2;card(X,Y,w,h,{r:36,ring:L.ring?out4(rp(lt,L.ring,L.ring+.3)):0});
 const is=92*k;x.save();rr(X+30*k,Y+(h-is)/2,is,is,22*k);const g=x.createLinearGradient(0,Y,0,Y+h);g.addColorStop(0,L.c1||'#3b8cff');g.addColorStop(1,L.c2||'#1f5fe0');x.fillStyle=g;x.fill();x.restore();icon(L.icon||'bell',X+30*k+is/2,Y+h/2,is*.5,'#fff',{lw:2.4});
 const tx=X+30*k+is+26*k;text(L.app||'Studio',tx,Y+h*.3,24,{w:600,col:P.mute});text(L.time||'maintenant',X+w-30*k,Y+h*.3,22,{w:500,col:P.mute,al:'right'});text(L.title||'',tx,Y+h*.55,34,{w:700});if(L.text)text(L.text,tx,Y+h*.79,27,{w:400,col:'#4b5058'})};
// Conversation : bulles qui arrivent une à une ; "..." = points qui tapent.
KIND.chat=(L,lt,sc)=>{const w=(L.w||860)*k,S=L.size||40;let Y=L._y-(L.h||300)*k/2;
 for(const mm of L.msgs||[]){const at=mm.at??0,e=out4(rp(lt,at,at+.32));if(e<=0)continue;const me=mm.from=='me',typing=mm.text=='...'||(mm.typeUntil&&lt<mm.typeUntil);
  const tt=typing?'   ':mm.text,bw=Math.min(w*.8,tw(tt,S,500)+56*k),bh=S*2.05*k,bx=me?L._x+w/2-bw:L._x-w/2;
  x.save();x.globalAlpha*=e;x.translate(0,(1-e)*16*k);if(me){x.save();rr(bx,Y,bw,bh,bh/2);x.fillStyle=P.blue;x.shadowColor=rgba(P.blue,.3);x.shadowBlur=16*k;x.shadowOffsetY=6*k;x.fill();x.restore()}else card(bx,Y,bw,bh,{r:bh/2/k});
  if(typing)for(let i=0;i<3;i++){const ph=Math.sin((lt*7)-i*.9)*.5+.5;x.beginPath();x.arc(bx+bw/2+(i-1)*20*k,Y+bh/2-ph*5*k,6.5*k,0,TAU);x.fillStyle=me?'#fff':rgba(P.ink,.35+ph*.3);x.fill()}
  else text(mm.text,bx+28*k,Y+bh/2+1*k,S,{w:500,col:me?'#fff':P.ink});x.restore();Y+=bh+18*k}};
// Étapes en lignes (numéro, titre, sous-titre, coche à "done", contour bleu à "active").
KIND.rows=(L,lt,sc)=>{const items=L.items||[],w=(L.w||760)*k,h=(L.h||124)*k,gap=(L.gap||22)*k,tot=items.length*h+(items.length-1)*gap;let Y=L._y-tot/2;
 items.forEach((it,i)=>{const at=(L.at||0)+(it.at??[0,.07,.12,.16,.19,.22][i]??i*.05),e=out4(rp(lt,at,at+.4));if(e>0){x.save();x.globalAlpha*=e;x.translate(0,(1-e)*22*k);const X=L._x-w/2;
  const act=it.active!=null?out4(rp(lt,it.active,it.active+.25))*(it.activeOut!=null?1-rp(lt,it.activeOut,it.activeOut+.2):1):0;const dim=it.dimUntil!=null&&lt<it.dimUntil?.45:1;x.globalAlpha*=dim;
  card(X,Y,w,h,{r:24,ring:act});const cx=X+58*k;x.beginPath();x.arc(cx,Y+h/2,25*k,0,TAU);x.fillStyle=it.color||P.ink;x.fill();text(String(it.n??i+1),cx,Y+h/2+1*k,26,{w:800,col:'#fff',al:'center',ls:0});
  if(it.icon)icon(it.icon,X+122*k,Y+h/2,40*k,P.ink,{lw:2.2});const tx=X+(it.icon?160:106)*k;text(it.title||'',tx,Y+h*(it.sub?.38:.5),36,{w:700});if(it.sub)text(it.sub,tx,Y+h*.68,24,{w:400,col:P.mute});
  if(it.right)text(it.right,X+w-34*k,Y+h/2,30,{w:800,col:it.rightCol||P.blue,al:'right'});
  if(it.done!=null){const d=back(rp(lt,it.done,it.done+.3));if(d>0){const R=24*k*d;x.beginPath();x.arc(X+w-52*k,Y+h/2,R,0,TAU);x.fillStyle=it.doneCol||P.ink;x.fill();icon('check',X+w-52*k,Y+h/2,30*k*d,'#fff',{lw:3})}}
  x.restore()}Y+=h+gap})};
// Jauge : étiquette, valeur qui compte, barre qui se remplit.
KIND.meter=(L,lt,sc)=>{const w=(L.w||760)*k,h=(L.h||150)*k,X=L._x-w/2,Y=L._y-h/2;card(X,Y,w,h,{r:26,ring:L.ring!=null?out4(rp(lt,L.ring,L.ring+.3)):0});
 const at=(L.fillAt??(L.at||0)+.25),e=out4(rp(lt,at,at+(L.dur||1.1))),v=(L.from||0)+((L.to??100)-(L.from||0))*e;
 text(L.label||'',X+34*k,Y+h*.34,32,{w:700});text(`${Math.round(v)}${L.unit??' %'}`,X+w-34*k,Y+h*.34,34,{w:800,col:L.col||P.blue,al:'right'});
 const bx=X+34*k,bw=w-68*k,by=Y+h*.66,bh=18*k;x.save();rr(bx,by,bw,bh,bh/2);x.fillStyle='#eceef2';x.fill();rr(bx,by,Math.max(bh,bw*(v/(L.max||100))),bh,bh/2);x.fillStyle=L.col||P.blue;x.fill();x.restore();if(L.sub)text(L.sub,X+34*k,Y+h*.88,20,{w:500,col:P.mute})};
// Offre : pastille de gamme, titre, lignes, petites vignettes vidéo.
KIND.offer=(L,lt,sc)=>{const w=(L.w||820)*k,h=(L.h||(L.tiles?520:330))*k,X=L._x-w/2,Y=L._y-h/2,ring=L.ring!=null?out4(rp(lt,L.ring,L.ring+.3)):0;card(X,Y,w,h,{r:34,ring});
 x.save();x.translate(X+40*k,Y+58*k);const pw=tw(L.tier||'',24,700)+36*k;rr(0,-22*k,pw,44*k,22*k);x.fillStyle=rgba(L.color||P.blue,.12);x.fill();text(L.tier||'',18*k,1*k,24,{w:700,col:L.color||P.blue});x.restore();
 if(L.price)text(L.price,X+w-40*k,Y+58*k,30,{w:800,al:'right'});
 text(L.title||'',X+40*k,Y+138*k,L.tsize||54,{w:800});(L.lines||[]).forEach((s,i)=>{const at=(L.at||0)+.3+i*.12,e=out4(rp(lt,at,at+.3));if(e<=0)return;x.save();x.globalAlpha*=e;const yy=Y+(208+i*52)*k;icon(L.lineIcon||'check',X+56*k,yy,30*k,L.color||P.green,{lw:2.8});text(s,X+86*k,yy+1*k,30,{w:500,col:'#3d424a'});x.restore()});
 const n=L.tiles||0;if(n){const gap=16*k,tw_=(w-80*k-gap*(n-1))/n,th=Math.min(tw_*1.6,h-(250+(L.lines||[]).length*52)*k-36*k),ty=Y+h-th-36*k;
  for(let i=0;i<n;i++){const at=(L.tilesAt??(L.at||0)+.45)+[0,.06,.1,.13,.16,.18][i%6]+Math.floor(i/6)*.2,e=back(rp(lt,at,at+.35));if(e<=0)continue;const tx=X+40*k+i*(tw_+gap);x.save();x.translate(tx+tw_/2,ty+th/2);x.scale(e,e);x.translate(-tx-tw_/2,-ty-th/2);
   rr(tx,ty,tw_,th,16*k);const g=x.createLinearGradient(tx,ty,tx+tw_,ty+th);const hue=(L.hues||[210,28,160,265,350,190,45,120,300,10])[i%10];g.addColorStop(0,`hsl(${hue} 80% 62%)`);g.addColorStop(1,`hsl(${hue+25} 75% 44%)`);x.fillStyle=g;x.shadowColor='rgba(17,20,28,.18)';x.shadowBlur=14*k;x.shadowOffsetY=6*k;x.fill();x.shadowColor='transparent';
   x.beginPath();x.arc(tx+tw_/2,ty+th/2,Math.min(tw_,th)*.18,0,TAU);x.fillStyle='rgba(255,255,255,.92)';x.fill();icon('play',tx+tw_/2+2*k,ty+th/2,Math.min(tw_,th)*.2,L.color||P.blue,{fill:'only'});x.restore()}}};
// Minuteur circulaire : la bague se remplit, puis la pastille « livrée ».
KIND.timer=(L,lt,sc)=>{const R=(L.r||120)*k,X=L._x,Y=L._y,w=R*2+80*k;card(X-w/2,Y-w/2,w,w,{r:44});const at=(L.fillAt??(L.at||0)+.2),e=out4(rp(lt,at,at+(L.dur||1.4)));
 x.save();x.lineCap='round';x.lineWidth=20*k;x.strokeStyle='#eceef2';x.beginPath();x.arc(X,Y,R,0,TAU);x.stroke();x.strokeStyle=L.col||P.blue;x.beginPath();x.arc(X,Y,R,-Math.PI/2,-Math.PI/2+TAU*e);x.stroke();x.restore();
 text(`${Math.round((L.hours||48)*e)}${L.unit??' h'}`,X,Y-6*k,64,{w:800,al:'center'});text(L.label||'livraison',X,Y+46*k,24,{w:500,col:P.mute,al:'center'});
 if(L.done!=null){const d=back(rp(lt,L.done,L.done+.35));if(d>0){x.save();x.translate(X,Y+w/2);x.scale(d,d);pill(L.doneText||'Livrée',0,0,{bg:P.green,icon:'check',size:26});x.restore()}}};
// Un script → N publicités : la feuille, une flèche, la grille qui se remplit.
KIND.fan=(L,lt,sc)=>{const n=L.n||10,X=L._x,Y=L._y,dw=230*k,dh=290*k,dy=Y-(L.h||640)*k/2;card(X-dw/2,dy,dw,dh,{r:22});icon('doc',X,dy+dh*.36,86*k,P.ink,{lw:1.8});text(L.from||'1 script',X,dy+dh*.78,30,{w:700,al:'center'});
 const ea=out4(rp(lt,(L.at||0)+.25,(L.at||0)+.5));if(ea>0){x.save();x.globalAlpha*=ea;x.strokeStyle=P.ink;x.lineWidth=5*k;x.lineCap='round';const a0=dy+dh+22*k,a1=a0+70*k*ea;x.beginPath();x.moveTo(X,a0);x.lineTo(X,a1);x.stroke();x.beginPath();x.moveTo(X-16*k,a1-16*k);x.lineTo(X,a1);x.lineTo(X+16*k,a1-16*k);x.stroke();x.restore()}
 const cols=L.cols||5,gap=16*k,gw=(L.gw||820)*k,cw=(gw-gap*(cols-1))/cols,ch=cw*1.45,gy=dy+dh+120*k;
 for(let i=0;i<n;i++){const r=Math.floor(i/cols),c=i%cols,at=(L.at||0)+.5+i*.055*(1-i*.025),e=back(rp(lt,at,at+.32));if(e<=0)continue;const tx=X-gw/2+c*(cw+gap),ty=gy+r*(ch+gap);
  x.save();x.translate(tx+cw/2,ty+ch/2);x.scale(e,e);x.translate(-tx-cw/2,-ty-ch/2);card(tx,ty,cw,ch,{r:16,lift:.6});const hue=(i*37+200)%360;x.save();rr(tx+8*k,ty+8*k,cw-16*k,ch*.62,10*k);const g=x.createLinearGradient(tx,ty,tx,ty+ch*.6);g.addColorStop(0,`hsl(${hue} 80% 64%)`);g.addColorStop(1,`hsl(${hue+20} 70% 46%)`);x.fillStyle=g;x.fill();x.restore();
  icon('play',tx+cw/2+2*k,ty+8*k+ch*.31,cw*.26,'#fff',{fill:'only'});x.fillStyle='#e7e9ee';rr(tx+12*k,ty+ch*.76,cw*.7,10*k,5*k);x.fill();rr(tx+12*k,ty+ch*.86,cw*.45,10*k,5*k);x.fill();x.restore()}
 if(L.count){const e=back(rp(lt,(L.at||0)+.5+n*.05,(L.at||0)+.85+n*.05));if(e>0){x.save();x.translate(X+gw/2-10*k,gy-10*k);x.scale(e,e);pill(`×${n}`,0,0,{bg:P.ink,size:30});x.restore()}}};
// Réglages : interrupteurs qui basculent à "at" (on: état final).
KIND.toggle=(L,lt,sc)=>{const items=L.items||[],w=(L.w||780)*k,rh=(L.rh||118)*k,h=rh*items.length,X=L._x-w/2,Y=L._y-h/2;card(X,Y,w,h,{r:30});
 items.forEach((it,i)=>{const yy=Y+rh*i+rh/2;if(i){x.fillStyle='rgba(17,20,28,.07)';x.fillRect(X+34*k,Y+rh*i,w-68*k,Math.max(1,1.2*k))}
  if(it.icon)icon(it.icon,X+60*k,yy,40*k,P.ink,{lw:2.1});text(it.label||'',X+(it.icon?104:40)*k,yy+1*k,34,{w:600});
  const e=it.flip!=null?out4(rp(lt,it.flip,it.flip+.3)):1,on=it.from===undefined?(it.on?1:0):((it.from?1:0)+((it.on?1:0)-(it.from?1:0))*e);const sw=92*k,sh=54*k,sx=X+w-40*k-sw;
  x.save();rr(sx,yy-sh/2,sw,sh,sh/2);x.fillStyle=on>.5?(it.col||P.green):'#d9dce2';x.globalAlpha*=1;x.fill();x.beginPath();x.arc(sx+sh/2+(sw-sh)*on,yy,sh/2-5*k,0,TAU);x.fillStyle='#fff';x.shadowColor='rgba(0,0,0,.25)';x.shadowBlur=6*k;x.shadowOffsetY=2*k;x.fill();x.restore()})};
// Champ de commentaire : le mot se tape, clic sur envoyer, réponse en notification.
KIND.comment=(L,lt,sc)=>{const w=(L.w||840)*k,h=(L.h||124)*k,X=L._x-w/2,Y=L._y-h/2;const typed=L.text||'',t0=L.typeAt??(L.at||0)+.25,n=Math.floor(cl((lt-t0)/((L.cps||.06)*Math.max(1,typed.length)))*typed.length);
 card(X,Y,w,h,{r:h/2/k,ring:n>0?out4(rp(lt,t0,t0+.2)):0});icon('user',X+62*k,Y+h/2,46*k,P.mute,{lw:2});
 if(n>0)text(typed.slice(0,n),X+110*k,Y+h/2+1*k,40,{w:800,col:P.ink,ls:1});else text(L.placeholder||'Ajouter un commentaire…',X+110*k,Y+h/2+1*k,32,{w:400,col:P.mute});
 if(n>0&&n<typed.length||(n==typed.length&&(lt*2%1)<.5&&lt<(L.sendAt??99)))if(n>0){const cx=X+110*k+tw(typed.slice(0,n),40,800,SANS,1)+6*k;x.fillStyle=P.blue;x.fillRect(cx,Y+h*.28,3*k,h*.44)}
 const sa=L.sendAt,se=sa!=null?rp(lt,sa,sa+.18):0,sb=sa!=null&&lt>=sa?1-.12*Math.sin(Math.PI*se):1;x.save();x.translate(X+w-62*k,Y+h/2);x.scale(sb,sb);x.beginPath();x.arc(0,0,40*k,0,TAU);x.fillStyle=n>=typed.length?P.blue:'#d9dce2';x.fill();icon('send',0,0,40*k,'#fff',{lw:2.3});x.restore();
 if(L.reply&&L.replyAt!=null){const e=out4(rp(lt,L.replyAt,L.replyAt+.4));if(e>0){x.save();x.globalAlpha*=e;x.translate(0,(1-e)*-20*k);KIND.notif({_x:L._x,_y:Y-150*k,w:L.w||840,h:150,app:L.replyApp||'Messages',title:L.reply,text:L.replySub,icon:'msg',c1:'#34d399',c2:'#059669'},lt,sc);x.restore()}}};
// Boutons d'action ronds (liker, s'abonner, partager, enregistrer) qui s'allument au bon mot.
KIND.actions=(L,lt,sc)=>{const items=L.items||[],S=(L.s||150)*k,gap=(L.gap||46)*k,tot=items.length*S+(items.length-1)*gap;
 items.forEach((it,i)=>{const X=L._x-tot/2+i*(S+gap)+S/2,Y=L._y,on=it.at!=null?rp(lt,it.at,it.at+.25):0,b=it.at!=null&&lt>=it.at?1+.14*Math.sin(Math.PI*cl((lt-it.at)/.3)):1;
  x.save();x.translate(X,Y);x.scale(b,b);x.translate(-X,-Y);card(X-S/2,Y-S/2,S,S,{r:S/2/k,fill:on>=1?(it.col||P.blue):'#ffffff',ring:it.ring!=null?out4(rp(lt,it.ring,it.ring+.3)):0});if(on>0&&on<1){x.save();x.globalAlpha*=on;rr(X-S/2,Y-S/2,S,S,S/2);x.fillStyle=it.col||P.blue;x.fill();x.restore()}
  icon(it.icon,X,Y,S*.42,on>=.5?'#fff':P.ink,{lw:2.3,fill:it.icon=='heart'&&on>=.5?true:false});x.restore();text(it.label||'',X,Y+S/2+40*k,28,{w:700,al:'center',col:on>=.5?P.ink:P.mute})})};
// Fiche formation : badge, titre, leçons qui se cochent.
KIND.course=(L,lt,sc)=>{const w=(L.w||820)*k,les=L.lessons||[],h=(L.h||(190+les.length*74))*k,X=L._x-w/2,Y=L._y-h/2;card(X,Y,w,h,{r:34,ring:L.ring!=null?out4(rp(lt,L.ring,L.ring+.3)):0});
 const is=86*k;x.save();rr(X+36*k,Y+36*k,is,is,22*k);const g=x.createLinearGradient(0,Y,0,Y+is);g.addColorStop(0,'#ffd54a');g.addColorStop(1,'#f59e0b');x.fillStyle=g;x.fill();x.restore();icon('cap',X+36*k+is/2,Y+36*k+is/2,is*.56,'#fff',{lw:2.3});
 text(L.title||'',X+150*k,Y+66*k,38,{w:800});if(L.sub)text(L.sub,X+150*k,Y+106*k,24,{w:400,col:P.mute});
 if(L.badge){const e=back(rp(lt,L.badgeAt??(L.at||0)+.35,(L.badgeAt??(L.at||0)+.35)+.3));if(e>0){x.save();x.translate(X+w-110*k,Y+66*k);x.scale(e,e);pill(L.badge,0,0,{bg:P.green,icon:'check',size:24});x.restore()}}
 les.forEach((s,i)=>{const yy=Y+(176+i*74)*k,d=L.doneAt!=null?back(rp(lt,L.doneAt+i*.16,L.doneAt+i*.16+.3)):0;x.beginPath();x.arc(X+60*k,yy,20*k,0,TAU);x.fillStyle=d>0?P.blue:'#eceef2';x.fill();if(d>0)icon('check',X+60*k,yy,24*k*d,'#fff',{lw:3});text(s,X+96*k,yy+1*k,30,{w:500,col:'#3d424a'})})};
KIND.pill=(L,lt,sc)=>{pill(L.text||'',L._x,L._y,{bg:L.bg||P.blue,col:L.col,icon:L.icon,size:L.size||30})};
// Grand chiffre qui compte, avec une légende.
KIND.big=(L,lt,sc)=>{const at=(L.countAt??(L.at||0)),e=out4(rp(lt,at,at+(L.dur||.8))),v=L.to!=null?Math.round((L.from||0)+(L.to-(L.from||0))*e):L.text;
 text((typeof v=='number'&&Math.abs(v)>=1000?v.toLocaleString('fr-FR').replace(/\u202f|\u00a0/g,' '):String(v))+(L.suffix||''),L._x,L._y,L.size||240,{w:900,al:'center',col:L.col||P.ink,ls:-(L.size||240)*.05});if(L.label)text(L.label,L._x,L._y+(L.size||240)*.62*k,L.lsize||40,{w:600,al:'center',col:L.lcol||P.mute})};
/* ---------- extraits vidéo, images, prix, bouton (pubs) ----------
   Les extraits sont des dossiers d'images 0001.jpg… écrits par scripts/clips.py (déjà coupés et accélérés).
   Le moteur dessine les cartes sans attendre : prep() charge avant le dessin l'image utile de chaque extrait. */
const META={};
async function clipMeta(src){if(META[src]!==undefined)return META[src];META[src]=null;try{const r=await fetch('/'+src.replace(/\/$/,'')+'/clip.json');if(r.ok)META[src]=await r.json()}catch(e){}return META[src]}
async function clipFrame(src,lt,o={}){const m=await clipMeta(src),n=o.n||(m&&m.n)||1;const sp=o.speed||(C.ombres&&C.ombres.clipSpeed)||1;let i=Math.floor(((o.skip||0)+Math.max(0,lt-(o.at||0))*sp)*30);
 i=o.loop===false?Math.min(i,n-1):i%n;return load(src.replace(/\/$/,'')+'/'+String(i+1).padStart(4,'0')+'.jpg')}
async function prep(L,lt){if(L.kind=='clip')L._im=await clipFrame(L.src,lt,L);
 else if(L.kind=='wall')L._ims=await Promise.all((L.srcs||[]).map((s,j)=>/\.(jpe?g|png|webp)$/i.test(s)?load(s):clipFrame(s,lt,{at:L.at,skip:(L.skip||0)+j*.37,speed:L.speed})));
 else if(L.kind=='image')L._im=await load(L.src);
 else if(L.kind=='mascot'){let src=L.src;for(const q of L.poses||[])if(lt>=q.at)src=q.src;L._im=await load(src)}}
function screen(im,X,Y,w,h,r,z=1){x.save();rr(X,Y,w,h,r);x.clip();if(im)cover(im,X,Y,w,h,.5,z);else{x.fillStyle='#222';x.fillRect(X,Y,w,h)}x.restore()}
// Extrait vidéo : dans un téléphone (vertical, par défaut), dans une fiche (horizontal) ou en plein écran (fill:true).
// Fond animé derrière des cartes : fill:true, blur:18, dim:.55 (flou + voile sombre ; titres en blanc avec col:'#fff').
KIND.clip=(L,lt,sc)=>{const im=L._im;
 if(L.fill){const Z=L._Z;x.save();if(L.blur){x.filter=`blur(${(L.blur*k).toFixed(1)}px)`;x.translate(Z.x0+Z.w/2,Z.y0+Z.h/2);x.scale(1.08,1.08);x.translate(-(Z.x0+Z.w/2),-(Z.y0+Z.h/2))}cover(im,Z.x0,Z.y0,Z.w,Z.h,L.fy??.5,L.z||1);x.restore();
  if(L.dim){x.save();const g=x.createLinearGradient(0,Z.y0,0,Z.y0+Z.h);g.addColorStop(0,`rgba(8,10,20,${L.dim*.85})`);g.addColorStop(.5,`rgba(8,10,20,${L.dim})`);g.addColorStop(1,`rgba(8,10,20,${Math.min(1,L.dim*1.15)})`);x.fillStyle=g;x.fillRect(Z.x0,Z.y0,Z.w,Z.h);x.restore()}return}
 const ar=L.ratio||(im?im.width/im.height:9/16),phone=L.phone??ar<1,w=(L.w||(phone?440:900))*k;
 x.save();if(L.tilt){x.translate(L._x,L._y);x.rotate(L.tilt*Math.PI/180);x.translate(-L._x,-L._y)}
 if(phone){const b=13*k,h=(w-2*b)/ar+2*b,X=L._x-w/2,Y=L._y-h/2;card(X,Y,w,h,{r:64,fill:'#0c0d0f',dark:true,lift:1.4});screen(im,X+b,Y+b,w-2*b,h-2*b,52*k);
  x.fillStyle='#0c0d0f';rr(L._x-w*.14,Y+b+12*k,w*.28,30*k,15*k);x.fill()}
 else{const h=w/ar,X=L._x-w/2,Y=L._y-h/2;card(X,Y,w,h,{r:30,lift:1.3});screen(im,X+8*k,Y+8*k,w-16*k,h-16*k,24*k)}
 if(L.label){pill(L.label,L._x,L._y+((phone?(w/ar):w/ar)/2+50*k),{bg:L.labelBg||P.ink,size:L.labelSize||28,icon:L.labelIcon})}
 x.restore()};
// Mosaïque d'extraits (« toutes ces vidéos ») : les vignettes arrivent l'une après l'autre.
KIND.wall=(L,lt,sc)=>{const ims=L._ims||[],n=ims.length,cols=L.cols||3,rows=Math.ceil(n/cols),gap=(L.gap||18)*k,w=(L.w||980)*k,tw_=(w-gap*(cols-1))/cols,th=tw_/(L.ratio||9/16);
 const X0=L._x-w/2,Y0=L._y-(rows*th+(rows-1)*gap)/2,at=L.at||0;
 ims.forEach((im,j)=>{const e=out4(rp(lt,at+j*(L.step??.06),at+j*(L.step??.06)+.35));if(e<=0)return;const X=X0+(j%cols)*(tw_+gap),Y=Y0+Math.floor(j/cols)*(th+gap);
  x.save();x.globalAlpha*=e;const s=.9+.1*e;x.translate(X+tw_/2,Y+th/2+(1-e)*30*k);x.scale(s,s);x.translate(-(X+tw_/2),-(Y+th/2));
  card(X,Y,tw_,th,{r:20,lift:.8});screen(im,X+5*k,Y+5*k,tw_-10*k,th-10*k,16*k,L.kb?1+L.kb*Math.max(0,lt-at):1);
  if(L.hi===j){const hk=out4(rp(lt,L.hiAt??at+1,(L.hiAt??at+1)+.3));x.lineWidth=5*k;x.strokeStyle=rgba(P.blue,hk);rr(X-3*k,Y-3*k,tw_+6*k,th+6*k,22*k);x.stroke()}x.restore()})};
// Image (visuel du produit, capture) avec ombre douce.
KIND.image=(L,lt,sc)=>{const im=L._im;if(!im)return;const w=(L.w||820)*k,h=w*im.height/im.width,X=L._x-w/2,Y=L._y-h/2+(L.float?Math.sin(lt*1.6)*6*k:0);
 if(L.card!==false)card(X,Y,w,h,{r:L.r??28,lift:1.5});screen(im,X,Y,w,h,(L.r??28)*k)};
// Prix de lancement : ancien prix barré (le trait se trace), nouveau prix qui arrive, badge de remise.
KIND.price=(L,lt,sc)=>{const w=(L.w||840)*k,h=(L.h||470)*k,X=L._x-w/2,Y=L._y-h/2,at=L.at||0;card(X,Y,w,h,{r:40,lift:1.4,ring:L.ring!=null?out4(rp(lt,L.ring,L.ring+.3)):0});
 pill(L.tag||'PRIX DE LANCEMENT',L._x,Y+70*k,{bg:P.blue,size:28,icon:'tag'});
 const oy=Y+170*k,old=L.old||'12 000 F',ow=tw(old,64,700);text(old,L._x,oy,64,{w:700,al:'center',col:P.mute});
 const se=out4(rp(lt,L.strikeAt??at+.45,(L.strikeAt??at+.45)+.35));if(se>0){x.save();x.strokeStyle=P.red;x.lineWidth=7*k;x.lineCap='round';x.beginPath();x.moveTo(L._x-ow/2-10*k,oy+14*k);x.lineTo(L._x-ow/2-10*k+(ow+20*k)*se,oy-10*k);x.stroke();x.restore()}
 const na=L.newAt??at+.8,ne=back(rp(lt,na,na+.45));if(ne>0){x.save();x.globalAlpha*=cl(ne*2);x.translate(L._x,Y+300*k);x.scale(.6+.4*ne,.6+.4*ne);text(L.now||'5 000 FCFA',0,0,L.size||132,{w:900,al:'center',col:P.ink,ls:-(L.size||132)*.04});x.restore()}
 if(L.note)text(L.note,L._x,Y+h-56*k,30,{w:600,al:'center',col:P.mute,a:cl(rp(lt,na+.2,na+.5))});
 if(L.badge){const be=back(rp(lt,na+.25,na+.6));if(be>0){const R=78*k,bx=X+w-40*k,by=Y+20*k;x.save();x.translate(bx,by);x.rotate(.18);x.scale(be,be);x.beginPath();x.arc(0,0,R,0,TAU);x.fillStyle=P.gold;x.shadowColor='rgba(17,20,28,.25)';x.shadowBlur=18*k;x.shadowOffsetY=6*k;x.fill();x.restore();
  x.save();x.translate(bx,by);x.rotate(.18);x.scale(be,be);text(L.badge,0,2*k,46,{w:900,al:'center',col:P.ink});x.restore()}}};
// Bouton d'appel à l'action : il respire, puis un doigt le touche (tapAt).
KIND.cta=(L,lt,sc)=>{const S=L.size||40,pad=48*k,txt=L.text||'Rejoins STUDIO CAPTIV',w=tw(txt,S,800)+pad*2+70*k,h=S*2.6*k,X=L._x-w/2,Y=L._y-h/2;
 const tp=L.tapAt!=null?rp(lt,L.tapAt,L.tapAt+.5):0,press=tp>0&&tp<1?1-.05*Math.sin(tp*Math.PI):1,br=1+.025*Math.sin(lt*5.5)*(tp>0?0:1),s=press*br;
 x.save();x.translate(L._x,L._y);x.scale(s,s);x.translate(-L._x,-L._y);rr(X,Y,w,h,h/2);x.fillStyle=L.bg||P.blue;x.shadowColor=rgba(L.bg||P.blue,.45);x.shadowBlur=34*k;x.shadowOffsetY=12*k;x.fill();x.shadowColor='transparent';
 text(txt,X+pad,L._y+2*k,S,{w:800,col:'#fff'});x.beginPath();x.arc(X+w-pad-22*k,L._y,26*k,0,TAU);x.fillStyle='#fff';x.fill();icon(L.icon||'arrow',X+w-pad-22*k,L._y,30*k,L.bg||P.blue,{lw:3});x.restore();
 if(tp>0&&tp<1){x.save();x.strokeStyle=rgba(L.bg||P.blue,.6*(1-tp));x.lineWidth=6*k;x.beginPath();x.arc(L._x+w*.18,L._y,(30+120*tp)*k,0,TAU);x.stroke();x.restore()}};
/* ---------- mascotte, chapitres, courbe, tampon, réseau, fond sombre ---------- */
// Mascotte (autocollant PNG détouré) : arrive avec un petit rebond, respire, change de pose (poses:[{at,src}]),
// bulle de parole facultative (say, sayAt, sayX, sayY). x, y = centre de l'image ; w = largeur.
// pop:false = pas de rebond (personnage coupé au bord de l'image source, collé au bord de l'écran) ; bob:0 = immobile.
KIND.mascot=(L,lt,sc)=>{const im=L._im;if(!im)return;const at=L.at||0,e=L.pop===false?(lt>=at?1:0):back(rp(lt,at,at+.45));if(e<=0)return;
 let sw=null;for(const q of L.poses||[])if(lt>=q.at)sw=q.at;const pp=sw!=null?back(rp(lt,sw,sw+.32)):1;
 const w=(L.w||520)*k,h=w*im.height/im.width,b=L.bob??1,bob=Math.sin((lt-at)*2.4)*7*k*b,sway=Math.sin((lt-at)*1.4)*1.4*b;
 x.save();x.translate(L._x,L._y+h/2+bob);x.rotate((sway+(1-e)*-10+(sw!=null?(1-pp)*6:0))*Math.PI/180);const s=(.55+.45*e)*(sw!=null?.9+.1*pp:1);x.scale(s*(L.flip?-1:1),s);
 x.shadowColor=L.dark?'rgba(0,0,0,.55)':'rgba(17,20,28,.26)';x.shadowBlur=34*k;x.shadowOffsetY=16*k;x.drawImage(im,-w/2,-h,w,h);x.restore();
 if(L.say){const sa=L.sayAt??at+.35,be=back(rp(lt,sa,sa+.35));if(be>0&&(L.sayOut==null||lt<L.sayOut)){const S=L.saySize||40,lines=[].concat(L.say),bw=Math.max(...lines.map(l=>tw(l,S,800)))+64*k,bh=(lines.length*S*1.2+S*.9)*k,
  bx=L._x+(L.sayX??0)*k,by=L._y-h/2+(L.sayY??-70)*k;x.save();x.translate(bx,by);x.scale(be,be);x.translate(-bx,-by);card(bx-bw/2,by-bh,bw,bh,{r:34,fill:L.sayBg||'#fff'});
  x.beginPath();const tx=bx+(L.tail??-.2)*bw;x.moveTo(tx-18*k,by-2*k);x.lineTo(tx-6*k,by+30*k);x.lineTo(tx+16*k,by-2*k);x.closePath();x.fillStyle=L.sayBg||'#fff';x.fill();
  lines.forEach((l,i)=>{const parts=l.split(/(\*[^*]+\*)/).filter(Boolean),ww=parts.map(p=>tw(p.replace(/\*/g,''),S,800)),tot=ww.reduce((a,c)=>a+c,0);let cx=bx-tot/2;
   parts.forEach((p,j)=>{text(p.replace(/\*/g,''),cx,by-bh+(S*.45+S*1.2*i+S*.6)*k+S*.05*k,S,{w:800,col:p.startsWith('*')?P.blue:P.ink});cx+=ww[j]})});x.restore()}}};
// Chapitre : gros numéro dans un cercle qui éclate, onde qui s'élargit, légende facultative.
KIND.chapter=(L,lt,sc)=>{const at=L.at||0,e=back(rp(lt,at,at+.42));if(e<=0)return;const R=(L.r||150)*k;
 const wv=rp(lt,at+.1,at+.9);if(wv>0&&wv<1){x.save();x.strokeStyle=rgba(L.col||P.blue,.5*(1-wv));x.lineWidth=8*k;x.beginPath();x.arc(L._x,L._y,R*(1+wv*.9),0,TAU);x.stroke();x.restore()}
 x.save();x.translate(L._x,L._y);x.scale(e,e);x.beginPath();x.arc(0,0,R,0,TAU);x.fillStyle=L.col||P.blue;x.shadowColor=rgba(L.col||P.blue,.45);x.shadowBlur=40*k;x.shadowOffsetY=12*k;x.fill();x.restore();
 x.save();x.translate(L._x,L._y);x.scale(e,e);text(String(L.n??1),0,R*.04,R/k*1.15,{w:900,al:'center',col:'#fff',ls:0});x.restore();
 if(L.label)text(L.label,L._x,L._y+R+70*k,L.lsize||52,{w:800,al:'center',col:L.lcol||P.ink,a:cl(rp(lt,at+.25,at+.55))})};
// Courbe de rétention : la ligne se trace (mode drop / rise / flat), puis peut se transformer (to, toAt).
const CURVE={drop:u=>.06+.86*Math.exp(-u*5.2),rise:u=>.32+.56*(1-Math.exp(-u*2.4))+.03*Math.sin(u*14),flat:u=>.5,hold:u=>.9-.18*u};
KIND.curve=(L,lt,sc)=>{const w=(L.w||820)*k,h=(L.h||440)*k,X=L._x-w/2,Y=L._y-h/2,at=L.at||0;card(X,Y,w,h,{r:34});
 text(L.title||'Spectateurs restants',X+40*k,Y+52*k,28,{w:700,col:P.mute});
 const px=X+40*k,pw=w-80*k,py=Y+100*k,ph=h-140*k,d=out4(rp(lt,L.drawAt??at+.2,(L.drawAt??at+.2)+(L.dur||1)));
 const m=L.to?out4(rp(lt,L.toAt??at+2,(L.toAt??at+2)+.7)):0,f1=CURVE[L.mode||'drop'],f2=CURVE[L.to||'rise'],f=u=>f1(u)*(1-m)+f2(u)*m;
 const c1=hex2(L.col||P.red),c2=hex2(L.col2||P.green),col=`rgb(${c1.map((v,i)=>Math.round(v+(c2[i]-v)*m)).join(',')})`;
 x.save();x.strokeStyle='rgba(17,20,28,.08)';x.lineWidth=Math.max(1,1.4*k);for(let i=0;i<=3;i++){const yy=py+ph*i/3;x.beginPath();x.moveTo(px,yy);x.lineTo(px+pw,yy);x.stroke()}
 if(d>0){const N=60,pts=[];for(let i=0;i<=N*d;i++){const u=i/N;pts.push([px+pw*u,py+ph*(1-f(u))])}
  x.beginPath();x.moveTo(pts[0][0],py+ph);pts.forEach(p=>x.lineTo(p[0],p[1]));x.lineTo(pts.at(-1)[0],py+ph);x.closePath();const g=x.createLinearGradient(0,py,0,py+ph);g.addColorStop(0,col.replace('rgb','rgba').replace(')',',.22)'));g.addColorStop(1,col.replace('rgb','rgba').replace(')',',0)'));x.fillStyle=g;x.fill();
  x.beginPath();pts.forEach((p,i)=>i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1]));x.strokeStyle=col;x.lineWidth=7*k;x.lineCap='round';x.lineJoin='round';x.stroke();
  const q=pts.at(-1);x.beginPath();x.arc(q[0],q[1],13*k,0,TAU);x.fillStyle='#fff';x.fill();x.lineWidth=6*k;x.stroke();
  // value : la somme suit le bout de la courbe et change avec sa hauteur (min en bas, max en haut)
  if(L.value){const V=L.value,st=V.step||1000,v=Math.round(((V.min||0)+((V.max??100)-(V.min||0))*f(Math.min(1,d)))/st)*st,
   s=(V.prefix||'')+v.toLocaleString('fr-FR').replace(/[\u202f\u00a0]/g,' ')+(V.suffix??' F'),fs=(V.size||40),pw_=tw(s,fs,700)+40*k,
   bx=Math.max(X+pw_/2+12*k,Math.min(X+w-pw_/2-12*k,q[0])),by=Math.max(Y+70*k,q[1]-64*k);pill(s,bx,by,{bg:col,size:fs})}}
 x.restore();if(L.mark&&d>0){const u=L.mark.u??.12,mx=px+pw*u,my=py+ph*(1-f(u)),me=back(rp(lt,L.mark.at??at+.9,(L.mark.at??at+.9)+.3));if(me>0&&(!L.to||m<.5)){x.save();x.translate(mx+90*k,my-10*k);x.scale(me,me);pill(L.mark.text||'2 s',0,0,{bg:L.col||P.red,size:28,icon:L.mark.icon||'clock'});x.restore()}}};
// Easing : une balle traverse la piste en boucle (mode linear / easeout / easeinout) et laisse une traînée de points
// régulièrement espacés dans le temps : leur écart montre la vitesse. Sous la piste, la courbe position/temps.
// Options : mode, label, col, dark, dur (s par trajet), pause, runAt, graph:false, w, h.
const EASE={linear:u=>u,easeout:u=>1-Math.pow(1-u,4),easeinout:u=>u<.5?8*u**4:1-8*Math.pow(1-u,4)};
KIND.ease=(L,lt,sc)=>{const w=(L.w||860)*k,gr=L.graph!==false,h=(L.h||(gr?600:300))*k,X=L._x-w/2,Y=L._y-h/2,at=L.at||0,dk=!!L.dark,col=L.col||P.red,f=EASE[L.mode||'linear'];
 card(X,Y,w,h,{r:34,fill:dk?'#141826':undefined,dark:dk});const ink=dk?'#fff':P.ink,mute=dk?'rgba(255,255,255,.5)':P.mute;
 const lab=L.label||{linear:'Linéaire',easeout:'Ease-out',easeinout:'Ease-in-out'}[L.mode||'linear'];pill(lab,X+40*k+(tw(lab,28,700)+32*k)/2,Y+58*k,{bg:col,size:28});
 const cyc=L.dur||1.3,pz=L.pause??.55,T=lt-(L.runAt??at+.35),u=T<0?0:Math.min(1,(T%(cyc+pz))/cyc);
 const x0=X+80*k,x1=X+w-80*k,ty=Y+(gr?190:180)*k,px=v=>x0+(x1-x0)*v;
 x.save();x.strokeStyle=dk?'rgba(255,255,255,.14)':'rgba(17,20,28,.12)';x.lineWidth=4*k;x.setLineDash([2*k,14*k]);x.lineCap='round';x.beginPath();x.moveTo(x0,ty);x.lineTo(x1,ty);x.stroke();x.setLineDash([]);
 const N=14;for(let i=0;i<=N;i++){const ui=i/N;if(ui>u+1e-6)break;x.beginPath();x.arc(px(f(ui)),ty,9*k,0,TAU);x.fillStyle=rgba(col,.38);x.fill()}
 for(let j=4;j>=1;j--){const uj=Math.max(0,u-.025*j);x.beginPath();x.arc(px(f(uj)),ty,30*k*(1-j*.08),0,TAU);x.fillStyle=rgba(col,.10*(5-j)/4);x.fill()}
 x.beginPath();x.arc(px(f(u)),ty,30*k,0,TAU);x.fillStyle=col;x.shadowColor=rgba(col,.6);x.shadowBlur=30*k;x.fill();x.restore();
 if(gr){const gx0=X+80*k,gx1=X+w-80*k,gy0=Y+290*k,gy1=Y+h-70*k;
 x.save();x.strokeStyle=dk?'rgba(255,255,255,.18)':'rgba(17,20,28,.14)';x.lineWidth=2*k;x.beginPath();x.moveTo(gx0,gy0);x.lineTo(gx0,gy1);x.lineTo(gx1,gy1);x.stroke();
 text('position',gx0+14*k,gy0+6*k,24,{w:600,col:mute});text('temps',gx1,gy1+34*k,24,{w:600,col:mute,al:'right'});
 x.beginPath();for(let i=0;i<=60;i++){const v=i/60,X2=gx0+(gx1-gx0)*v,Y2=gy1-(gy1-gy0)*f(v);i?x.lineTo(X2,Y2):x.moveTo(X2,Y2)}x.strokeStyle=rgba(col,.25);x.lineWidth=6*k;x.lineCap='round';x.stroke();
 x.beginPath();for(let i=0;i<=60*u;i++){const v=i/60,X2=gx0+(gx1-gx0)*v,Y2=gy1-(gy1-gy0)*f(v);i?x.lineTo(X2,Y2):x.moveTo(X2,Y2)}x.strokeStyle=col;x.stroke();
 x.beginPath();x.arc(gx0+(gx1-gx0)*u,gy1-(gy1-gy0)*f(u),12*k,0,TAU);x.fillStyle='#fff';x.fill();x.lineWidth=5*k;x.strokeStyle=col;x.stroke();x.restore()}
 if(L.note){const ne=back(rp(lt,L.noteAt??at+1,(L.noteAt??at+1)+.3));if(ne>0){x.save();x.translate(L._x,Y+h+50*k);x.scale(ne,ne);pill(L.note,0,0,{bg:L.noteBg||ink,col:dk?P.ink:'#fff',size:32});x.restore()}}};
// Effets posés sur une vidéo (x, y = centre de la zone, en fractions de l'écran ; w, h en px 1080) :
// swipe  : traits filés qui traversent la zone (geste trop rapide, étalage)  — n, period, col, angle
// orbit  : point lumineux qui tourne en petites boucles avec sa traînée (massage circulaire) — r, loops, r2, rev, trail, col, ring:{at,dur}
// shine  : reflet diagonal qui balaie une carte arrondie — w, h, r, period, a
// sparkle: éclats qui scintillent dans la zone — w, h, n, col, size
const rnd=s=>{const v=Math.sin(s*127.1+311.7)*43758.5453;return v-Math.floor(v)};
KIND.swipe=(L,lt,sc)=>{const w=(L.w||400)*k,h=(L.h||300)*k,X=L._x-w/2,Y=L._y-h/2,n=L.n||5,per=L.period||.42,t=lt-(L.at||0),col=L.col||'#ffffff';
 x.save();x.translate(L._x,L._y);x.rotate((L.angle||0)*Math.PI/180);x.translate(-L._x,-L._y);
 for(let i=0;i<n;i++){const ph=((t/per)+rnd(i)*.9+i/n)%1;if(ph<0)continue;const yy=Y+h*(i+.5)/n+(rnd(i+9)-.5)*h*.12,len=w*(.35+.25*rnd(i+3)),hx=X-w*.25+ph*w*1.5,a=Math.sin(Math.PI*ph);
  const g=x.createLinearGradient(hx-len,0,hx,0);g.addColorStop(0,rgba(col,0));g.addColorStop(1,rgba(col,.95*a));x.strokeStyle=g;x.lineWidth=(L.lw||9)*k*(.7+.6*rnd(i+5));x.lineCap='round';
  x.beginPath();x.moveTo(hx-len,yy);x.lineTo(hx,yy);x.stroke()}x.restore()};
KIND.orbit=(L,lt,sc)=>{const R=(L.r||110)*k,r2=(L.r2||26)*k,lo=L.loops||5,rev=L.rev||.8,col=L.col||'#ffffff',t=lt-(L.at||0),tr=L.trail||.9;if(t<0)return;
 const P_=u=>{const a=u*TAU*rev-Math.PI/2,b=a*lo;return [L._x+R*Math.cos(a)+r2*Math.cos(b),L._y+R*Math.sin(a)+r2*Math.sin(b)]};
 x.save();x.lineCap='round';x.lineJoin='round';const N=40;for(let i=0;i<N;i++){const u0=t-tr*(1-i/N),u1=t-tr*(1-(i+1)/N);if(u1<0)continue;const a=P_(Math.max(0,u0)),b=P_(u1);
  x.strokeStyle=rgba(col,.85*(i+1)/N);x.lineWidth=(L.lw||10)*k*(.35+.65*(i+1)/N);x.beginPath();x.moveTo(a[0],a[1]);x.lineTo(b[0],b[1]);x.stroke()}
 const q=P_(t);x.beginPath();x.arc(q[0],q[1],(L.dot||20)*k,0,TAU);x.fillStyle=col;x.shadowColor=rgba(L.glow||col,.9);x.shadowBlur=30*k;x.fill();x.restore();
 if(L.ring){const e=out4(rp(lt,L.ring.at??(L.at||0),(L.ring.at??(L.at||0))+(L.ring.dur||1.5))),RR=R+r2+(L.ring.gap||34)*k;x.save();x.lineCap='round';x.lineWidth=(L.ring.lw||12)*k;
  x.strokeStyle=rgba(L.ring.col||col,.25);x.beginPath();x.arc(L._x,L._y,RR,0,TAU);x.stroke();x.strokeStyle=L.ring.col||col;x.beginPath();x.arc(L._x,L._y,RR,-Math.PI/2,-Math.PI/2+TAU*e);x.stroke();x.restore()}};
KIND.shine=(L,lt,sc)=>{const w=(L.w||600)*k,h=(L.h||600)*k,X=L._x-w/2,Y=L._y-h/2,per=L.period||1.8,ph=((lt-(L.at||0))%per)/per,bw=w*.35,cx=X-bw+ph*(w+bw*2);
 x.save();rr(X,Y,w,h,(L.r||30)*k);x.clip();x.translate(cx,Y+h/2);x.rotate(.35);const g=x.createLinearGradient(-bw/2,0,bw/2,0);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,`rgba(255,255,255,${L.a??.38})`);g.addColorStop(1,'rgba(255,255,255,0)');
 x.fillStyle=g;x.globalCompositeOperation='screen';x.fillRect(-bw/2,-h*1.5,bw,h*3);x.restore()};
KIND.sparkle=(L,lt,sc)=>{const w=(L.w||700)*k,h=(L.h||700)*k,n=L.n||12,col=L.col||'#fff6d8',t=lt-(L.at||0);if(t<0)return;
 for(let i=0;i<n;i++){const per=.9+rnd(i)*1.2,ph=((t+rnd(i+7)*per)/per)%1,s=Math.sin(Math.PI*ph),X=L._x+(rnd(i+1)-.5)*w,Y=L._y+(rnd(i+2)-.5)*h,S=(L.size||22)*k*(.5+rnd(i+4))*s;if(S<.5)continue;
  x.save();x.translate(X,Y);x.rotate(t*1.5+i);x.fillStyle=col;x.shadowColor=rgba(col,.9);x.shadowBlur=14*k;x.beginPath();
  for(let j=0;j<8;j++){const a=j*Math.PI/4,rr_=j%2?S*.28:S;x.lineTo(Math.cos(a)*rr_,Math.sin(a)*rr_)}x.closePath();x.fill();x.restore()}};
// Tampon : mot dans un cadre penché qui s'écrase (FAUX, VRAI, STOP…).
KIND.stamp=(L,lt,sc)=>{const at=L.at||0,e=out4(rp(lt,at,at+.2));if(e<=0)return;const S=L.size||120,col=L.col||P.red,tw_=tw(L.text||'FAUX',S,900)+70*k,th=S*1.4*k,sh=lt-at<.45?Math.sin((lt-at)*60)*(1-(lt-at)/.45)*6*k:0;
 x.save();x.globalAlpha*=e;x.translate(L._x+sh,L._y);x.rotate((L.rot??-8)*Math.PI/180);const s=1.9-.9*e;x.scale(s,s);x.lineWidth=10*k;x.strokeStyle=col;rr(-tw_/2,-th/2,tw_,th,18*k);if(L.fill){x.fillStyle=col;x.fill()}x.stroke();
 text(L.text||'FAUX',0,S*.04*k,S,{w:900,al:'center',col:L.fill?'#fff':col,ls:S*.02});x.restore()};
// Réseau : un nœud central (la marque) relié à des nœuds qui s'allument un par un (items:[{label,icon,at,on,col}]).
KIND.network=(L,lt,sc)=>{const items=L.items||[],n=items.length,R=(L.r||340)*k,cx=L._x,cy=L._y,cr=(L.cr||130)*k,nr=(L.nr||78)*k,a0=(L.a0??-90)*Math.PI/180;
 const pos=items.map((it,i)=>{const a=a0+i*TAU/n;return[cx+Math.cos(a)*R*(L.rx||1),cy+Math.sin(a)*R]});
 items.forEach((it,i)=>{const at=it.at??(L.at||0)+.3+i*.25,e=out4(rp(lt,at,at+.45));if(e<=0)return;const [px,py]=pos[i],col=it.col||P.blue;
  x.save();x.strokeStyle=rgba(col,.55);x.lineWidth=4*k;x.setLineDash([10*k,10*k]);x.lineDashOffset=-lt*40*k;x.shadowColor=col;x.shadowBlur=14*k;x.beginPath();x.moveTo(cx,cy);x.lineTo(cx+(px-cx)*e,cy+(py-cy)*e);x.stroke();x.restore();
  if(e>=1){const u=((lt*.7+i*.37)%1);x.beginPath();x.arc(cx+(px-cx)*u,cy+(py-cy)*u,6*k,0,TAU);x.fillStyle=col;x.shadowColor=col;x.fill()}});
 const pulse=1+.04*Math.sin(lt*4);x.save();const g=x.createRadialGradient(cx,cy,0,cx,cy,cr*2.4);g.addColorStop(0,rgba(P.blue,.55));g.addColorStop(1,rgba(P.blue,0));x.fillStyle=g;x.fillRect(cx-cr*2.4,cy-cr*2.4,cr*4.8,cr*4.8);
 x.beginPath();x.arc(cx,cy,cr*pulse,0,TAU);const g2=x.createLinearGradient(cx,cy-cr,cx,cy+cr);g2.addColorStop(0,'#ff5a4f');g2.addColorStop(1,P.blue);x.fillStyle=g2;x.shadowColor=rgba(P.blue,.8);x.shadowBlur=50*k;x.fill();x.restore();
 icon('play',cx+4*k,cy-34*k,48*k,'#fff',{fill:'only'});const B_=C.ombres&&C.ombres.brand,cl_=[].concat(L.center||(B_?[B_.a,B_.b].filter(Boolean):['STUDIO','CAPTIV']));cl_.forEach((s,i)=>text(s,cx,cy+(16+i*34)*k,30,{w:900,al:'center',col:'#fff',ls:1}));
 items.forEach((it,i)=>{const at=(it.at??(L.at||0)+.3+i*.25)+.3,e=back(rp(lt,at,at+.4));if(e<=0)return;const [px,py]=pos[i],col=it.col||P.blue,on=it.on!=null?out4(rp(lt,it.on,it.on+.3))*(it.off!=null?1-out4(rp(lt,it.off,it.off+.3)):1):0;
  x.save();x.translate(px,py);x.scale(e*(1+.14*on),e*(1+.14*on));if(on>0){const g=x.createRadialGradient(0,0,0,0,0,nr*2.6);g.addColorStop(0,rgba(col,.6*on));g.addColorStop(1,rgba(col,0));x.fillStyle=g;x.fillRect(-nr*2.6,-nr*2.6,nr*5.2,nr*5.2)}
  x.beginPath();x.arc(0,0,nr,0,TAU);x.fillStyle=on>.5?col:'#141829';x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=20*k;x.fill();x.shadowColor='transparent';x.lineWidth=4*k;x.strokeStyle=rgba(col,.9);x.stroke();
  icon(it.icon||'spark',0,0,nr*.9,'#fff',{lw:2.2});text(it.label||'',0,nr+40*k,L.lsize||34,{w:800,al:'center',col:'#fff',ls:0});x.restore()})};
// Fond sombre « néon » (scène "bg":"dark") : nuit bleutée, halos de couleur qui dérivent lentement, trame de points.
function night(sc,t){const c=sc.glow||[P.blue,'#7c3aed','#0ea5e9'];x.save();x.fillStyle=sc.bgCol||'#070910';x.fillRect(0,0,W,H);
 const spots=[[.5,.42,.75],[.12,.15,.55],[.9,.85,.6]];spots.forEach((s,i)=>{const X=W*(s[0]+.04*Math.sin(t*.4+i*2)),Y=H*(s[1]+.03*Math.cos(t*.33+i)),Rr=W*s[2];const g=x.createRadialGradient(X,Y,0,X,Y,Rr);g.addColorStop(0,rgba(c[i%c.length],i?.22:.3));g.addColorStop(1,rgba(c[i%c.length],0));x.fillStyle=g;x.fillRect(0,0,W,H)});
 x.fillStyle='rgba(255,255,255,.07)';const st=36*k;for(let yy=st/2;yy<H;yy+=st)for(let xx=st/2;xx<W;xx+=st){x.fillRect(xx,yy,2.2*k,2.2*k)}x.restore()}
// Marque en haut de l'écran (réglage "ombres":{"brand":{"a":"STUDIO","b":"CAPTIV"}}).
function brand(sc,dark){const B=C.ombres&&C.ombres.brand;if(!B||sc.brand===false)return;const S=B.size||34,Y=H*(B.y??.045),a=B.a||'',b=B.b||'',gp=S*.32*k,wa=tw(a,S,800,SANS,0)+gp,wb=tw(b,S,800,SANS,0),ic=S*1.1*k,tot=ic+10*k+wa+wb,X=W/2-tot/2;
 x.save();if(dark){x.shadowColor='rgba(0,0,0,.45)';x.shadowBlur=12*k}icon('play',X+ic/2,Y,ic,P.blue,{lw:2.6});text(a,X+ic+10*k,Y,S,{w:800,col:dark?'#fff':P.ink,ls:0});text(b,X+ic+10*k+wa,Y,S,{w:800,col:P.blue,ls:0});x.restore()}
// Curseur de souris : path = [[t, x, y, clic?], …] en fractions de la zone.
function cursor(sc,lt,Z){const p=sc.cursor;if(!p||!p.length)return;let i=0;while(i<p.length-1&&lt>=p[i+1][0])i++;const a=p[i],b=p[Math.min(i+1,p.length-1)],e=out4(rp(lt,a[0],b[0]>a[0]?b[0]:a[0]+1));
 const X=Z.x0+(a[1]+(b[1]-a[1])*e)*Z.w,Y=Z.y0+(a[2]+(b[2]-a[2])*e)*Z.h;if(lt<p[0][0])return;const clk=p.find(q=>q[3]&&lt>=q[0]&&lt<q[0]+.35);
 if(clk){const r=rp(lt,clk[0],clk[0]+.35);x.beginPath();x.arc(X,Y,(12+38*r)*k,0,TAU);x.fillStyle=rgba(P.blue,.25*(1-r));x.fill()}
 x.save();x.translate(X,Y);const s=(clk?.9:1)*1.15*k;x.scale(s,s);x.beginPath();x.moveTo(0,0);x.lineTo(0,34);x.lineTo(9,26);x.lineTo(15,40);x.lineTo(21,37);x.lineTo(15,24);x.lineTo(27,24);x.closePath();x.fillStyle='#111';x.strokeStyle='#fff';x.lineWidth=2.5;x.shadowColor='rgba(0,0,0,.3)';x.shadowBlur=6;x.shadowOffsetY=2;x.fill();x.shadowColor='transparent';x.stroke();x.restore()}

/* ---------- sous-titre : pastille noire, police mono, mots clés en bleu ---------- */
let GR=null;
function groups(){if(GR)return GR;GR=[];const mx=(C.ombres&&C.ombres.maxWords)||3;let cur=[];
 for(let i=0;i<WORDS.length;i++){cur.push(i);const w=WORDS[i][0],end=/[.?!…:,]$/.test(w),gap=i+1<WORDS.length?WORDS[i+1][1]-WORDS[i][2]:1;if(cur.length>=mx||end||gap>.3){GR.push(cur);cur=[]}}if(cur.length)GR.push(cur);return GR}
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9']/g,'');
function subtitle(t,sc,Y){if(sc.sub===false||!WORDS.length)return;const g=groups().find(g=>t>=WORDS[g[0]][1]-.05&&t<WORDS[g.at(-1)][2]+.25);if(!g)return;
 const hl=new Set([...((C.ombres&&C.ombres.hl)||[]),...(sc.hl||[])].map(norm)),S=(sc.subSize||(C.ombres&&C.ombres.subSize)||40);
 const ws=g.map(i=>({s:WORDS[i][0].replace(/[,.…:;!?]+$/,'').toUpperCase(),on:t>=WORDS[i][1]-.04,b:hl.has(norm(WORDS[i][0]))})).filter(w=>w.s&&w.on);if(!ws.length)return;
 const sp=S*.55*k,wd=ws.map(w=>tw(w.s,S,800,MONO,0)),tot=wd.reduce((a,b)=>a+b,0)+sp*(ws.length-1),padX=S*.42*k,h=S*1.32*k;
 x.save();rr(W/2-tot/2-padX,Y-h/2,tot+padX*2,h,8*k);x.fillStyle='rgba(10,10,12,.94)';x.shadowColor='rgba(0,0,0,.25)';x.shadowBlur=12*k;x.shadowOffsetY=4*k;x.fill();x.restore();
 let cx=W/2-tot/2;ws.forEach((w,i)=>{if(w.on)text(w.s,cx,Y+2*k,S,{w:800,fam:MONO,ls:0,col:w.b?(C.ombres&&C.ombres.subHl||'#4b9bff'):'#ffffff'});cx+=wd[i]+sp})}

/* ---------- la personne ---------- */
async function person(t,sc,y0,y1,slide,plein){const s=C.source;if(!s||!s.frames)return;const {f}=await faceAt(t,sc);const h=y1-y0,dy=slide*h;
 // plein écran : réglages "face" (z, cy) ; si la source a des sous-titres incrustés en bas, un zoom ancré en haut
 // les sort du cadre : {"z":1.35,"cy":0} garde 0 → 74 % de la hauteur de la source.
 const A=plein?Object.assign({fy:.4,z:1,cy:.4,push:.05},(C.ombres&&C.ombres.face)||{},sc.face||{}):Object.assign({fy:.2,z:1,push:.03},(C.ombres&&C.ombres.person)||{},sc.person||{});const z=(A.z||1)*(1+(A.push||0)*cl((t-sc.t0)/Math.max(.1,sc.t1-sc.t0)));
 x.save();x.beginPath();x.rect(0,y0+dy,W,h);x.clip();if(f){x.translate(W/2,y0+dy+h*(A.cy??.4));x.scale(z,z);x.translate(-W/2,-(y0+dy+h*(A.cy??.4)));cover(f,0,y0+dy,W,h,A.fy,1)}else{x.fillStyle='#777';x.fillRect(0,y0+dy,W,h)}x.restore()}

async function sceneOmbres(t,lt,sc){k=W/1080;P=O();let lay=sc.layout||'split';const split=sc.split??(C.ombres&&C.ombres.split)??.6;
 const i=C.scenes.indexOf(sc);let prev=i>0?C.scenes[i-1]:null;
 // Règle du kit : une vidéo face caméra commence TOUJOURS sur le visage. Si la première scène n'est pas "face",
 // ses faceFirst premières secondes (1,5 s par défaut ; 0 pour couper) montrent la personne en plein écran,
 // puis la scène démarre (les temps de ses cartes partent de la fin de ce plan).
 const ff=i==0&&lay!='face'&&C.source&&C.source.frames?((C.ombres&&C.ombres.faceFirst)??1.5):0;
 if(ff>0){if(lt<ff){lay='face';sc={...sc,cards:[],cursor:null}}else{lt-=ff;prev={type:'ombres',layout:'face'}}}
 const Z=lay=='split'?{x0:0,y0:0,w:W,h:H*split}:{x0:0,y0:0,w:W,h:H};
 if(lay=='face'){await person(t,sc,0,H,0,true)}else if(sc.bg=='dark')night(sc,t);else paper(0,lay=='split'?H*split:H);
 if(lay=='split'){const sl=prev&&prev.type=='ombres'&&(prev.layout||'split')!='split'?1-out4(rp(lt,0,sc.slide??.3)):0;if(sl>0)paper(H*split,H);await person(t,sc,H*split,H,sl)}
 // caméra douce sur la zone des cartes (poussée lente), et zoom propre au plein écran
 const zz=(sc.zoom||(lay=='full'?1.18:lay=='split'?((C.ombres&&C.ombres.zoom)||1.15):1))*(1+(sc.push??.025)*cl(lt/Math.max(.1,sc.t1-sc.t0)));const cx=Z.x0+Z.w/2,cy=Z.y0+Z.h*(sc.cy??.5);
 x.save();if(lay!='face'){x.beginPath();x.rect(Z.x0,Z.y0,Z.w,Z.h);x.clip()}x.translate(cx,cy);x.scale(zz,zz);x.translate(-cx,-cy);
 for(const L of sc.cards||[])if(L.kind=='clip'||L.kind=='wall'||L.kind=='image'||L.kind=='mascot')await prep(L,lt);
 for(const L of sc.cards||[]){const fn=KIND[L.kind];if(!fn)continue;L._x=Z.x0+(L.x??.5)*Z.w;L._y=Z.y0+(L.y??.5)*Z.h;L._Z=Z;appear(lt,L,sc,()=>fn(L,lt,sc))}
 cursor(sc,lt,Z);x.restore();brand(sc,lay=='face'||sc.bg=='dark'||(sc.cards||[]).some(L=>L.fill));
 const sy=sc.subY!=null?H*sc.subY:lay=='split'?H*split:lay=='full'?H*.82:H*.7;subtitle(t,sc,sy)}

RUN.ombres=sceneOmbres;
window.OMBRES={KIND:Object.keys(KIND),ICONS:Object.keys(IC)};
})();
