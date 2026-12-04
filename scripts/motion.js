/* =====================================================================
   MOTION — scène "type":"motion" : motion design explicatif à calques,
   en 9:16, 16:9, 4:5 ou carré (positions en fractions, tailles en m =
   1 % du petit côté). Tiré de l'analyse image par image d'un montage
   « dossier sombre + accent rouge » et d'un montage « toile blanche »
   (voir references/motion.md et references/lecons-motion.md).

   Une scène = fond + (A-roll) + caméra + calques minutés + sous-titre.
   Les temps des calques (at, out) sont en secondes depuis t0.
   ===================================================================== */
(function(){
const TAU=Math.PI*2;
const SANS='Inter',SERIF='Instrument Serif';
const inout=v=>{v=cl(v);return v<.5?4*v*v*v:1-Math.pow(-2*v+2,3)/2};
const hex2=h=>{h=String(h).replace('#','');if(h.length==3)h=h.split('').map(c=>c+c).join('');return [0,2,4].map(i=>parseInt(h.slice(i,i+2),16)||0)};
const mix=(a,b,k)=>{const A=hex2(a),B=hex2(b);return '#'+A.map((v,i)=>Math.round(v+(B[i]-v)*k).toString(16).padStart(2,'0')).join('')};
const rgba=(h,a)=>`rgba(${hex2(h).join(',')},${a})`;
const hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
let m=1;            // 1 % du petit côté
let P={},DARK=true; // palette de la scène, fond sombre ou clair
const SC={};        // scène en cours (pour les calques qui ont besoin du temps absolu)

/* ---------- palette ----------
   sc.colors = {accent (le seul objet où l'œil doit aller), ink, paper, dark, blue, green} */
function palette(sc,forceDark){P=Object.assign({accent:'#e3262d',ink:'#121214',paper:'#efefed',dark:'#0c0c0e',blue:'#2f6bff',green:'#1fd17a',mute:'#8b8f98'},(C.motion&&C.motion.colors)||{},sc.colors||{});
 const bg=sc.bg||(C.motion&&C.motion.bg)||'dark';DARK=forceDark||!(bg=='light'||bg=='canvas'||bg=='paper'||(bg[0]=='#'&&hex2(bg).reduce((a,b)=>a+b)>380));P.fg=DARK?'#ffffff':P.ink;P.sub=DARK?'rgba(255,255,255,.62)':'rgba(18,18,20,.55)';P.tile=DARK?'#17181b':'#ffffff';P.line=DARK?'rgba(255,255,255,.55)':'rgba(30,30,36,.45)'}

/* ---------- entrée / sortie d'un calque ---------- */
function life(lt,L){const a=L.at||0,o=L.out??1e9;if(lt<a-.0001||lt>=o)return null;const din=L.din??.32,dout=L.dout??.22;
 return {t:lt-a,kin:rp(lt,a,a+din),kout:L.out!=null?rp(lt,o-dout,o):0}}
/* applique l'entrée (L.in) et la sortie autour du point (X,Y) */
function fx(L,v,X,Y,draw,def='pop'){const e=eo(v.kin),b=back(v.kin),o=v.kout;const mode=L.in||def;let s=1,dx=0,dy=0,bl=0,a=1;
 if(mode=='pop'){s=.35+.65*b;bl=(1-e)*m*1.2;a=cl(v.kin*3)}
 else if(mode=='grow'){s=.04+.96*b;a=cl(v.kin*4)}
 else if(mode=='rise'){dy=(1-e)*m*6;bl=(1-e)*m*1.2;a=e}
 else if(mode=='drop'){dy=-(1-e)*m*8;bl=(1-e)*m*1.5;a=e}
 else if(mode=='left'){dx=-(1-e)*m*14;bl=(1-e)*m*1.5;a=e}
 else if(mode=='right'){dx=(1-e)*m*14;bl=(1-e)*m*1.5;a=e}
 else if(mode=='blur'){s=1.18-.18*e;bl=(1-e)*m*2;a=e}
 else if(mode=='fade'){a=e}
 else if(mode=='none'){}
 if(o>0){a*=1-o;bl+=o*m*1.4;s*=1-.06*o}
 if(a<=.003)return;x.save();x.globalAlpha*=a;x.translate(X+dx,Y+dy);if(s!=1)x.scale(s,s);x.translate(-X,-Y);if(bl>.3)x.filter=`blur(${bl.toFixed(1)}px)`;draw();x.restore()}
const fnt=(w,size,fam=SANS,it=false)=>`${it?'italic ':''}${w} ${size}px "${fam}", ${C.brand.font}, sans-serif`;
function txt(s,X,Y,size,o={}){x.save();x.font=fnt(o.w||700,size,o.fam||SANS,o.it);x.textAlign=o.al||'center';x.textBaseline=o.base||'middle';x.fillStyle=o.col||P.fg;x.letterSpacing=(o.ls??-size*.02)+'px';if(o.a!=null)x.globalAlpha*=o.a;if(o.sh){x.shadowColor='rgba(0,0,0,.55)';x.shadowBlur=size*.35;x.shadowOffsetY=size*.06}x.fillText(s,X,Y);x.restore()}
function shadow(b=3,a=.35){x.shadowColor=`rgba(0,0,0,${DARK?a+.2:a})`;x.shadowBlur=m*b;x.shadowOffsetY=m*b*.3}

/* ---------- icônes au trait (dessinées ici, aucune image) ---------- */
const ICON={
 layers:()=>{x.beginPath();x.moveTo(0,-.42);x.lineTo(.46,-.18);x.lineTo(0,.06);x.lineTo(-.46,-.18);x.closePath();x.stroke();x.beginPath();x.moveTo(-.46,.04);x.lineTo(0,.28);x.lineTo(.46,.04);x.stroke();x.beginPath();x.moveTo(-.46,.24);x.lineTo(0,.46);x.lineTo(.46,.24);x.stroke()},
 image:()=>{x.beginPath();x.roundRect(-.42,-.36,.84,.72,.1);x.stroke();x.beginPath();x.arc(.16,-.12,.08,0,TAU);x.stroke();x.beginPath();x.moveTo(-.42,.24);x.lineTo(-.12,-.04);x.lineTo(.12,.18);x.lineTo(.24,.08);x.lineTo(.42,.24);x.stroke()},
 export:()=>{x.beginPath();x.moveTo(0,.12);x.lineTo(0,-.44);x.moveTo(-.2,-.25);x.lineTo(0,-.45);x.lineTo(.2,-.25);x.stroke();x.beginPath();x.moveTo(-.3,-.05);x.lineTo(-.4,-.05);x.lineTo(-.4,.42);x.lineTo(.4,.42);x.lineTo(.4,-.05);x.lineTo(.3,-.05);x.stroke()},
 tag:()=>{x.beginPath();x.moveTo(-.42,-.42);x.lineTo(.02,-.42);x.lineTo(.44,0);x.lineTo(0,.44);x.lineTo(-.42,.02);x.closePath();x.stroke();x.beginPath();x.arc(-.18,-.18,.07,0,TAU);x.stroke()},
 grid:()=>{[[-.4,-.4],[.06,-.4],[-.4,.06],[.06,.06]].forEach(([a,b])=>{x.beginPath();x.roundRect(a,b,.34,.34,.06);x.stroke()})},
 back:()=>{x.beginPath();x.moveTo(.15,-.35);x.lineTo(-.2,0);x.lineTo(.15,.35);x.stroke()},
 shadowic:()=>{x.beginPath();x.arc(-.06,-.06,.3,0,TAU);x.stroke();x.beginPath();x.ellipse(.1,.36,.36,.08,0,0,TAU);x.stroke()},
 text:()=>{x.beginPath();x.moveTo(-.36,-.36);x.lineTo(.36,-.36);x.moveTo(0,-.36);x.lineTo(0,.4);x.stroke()},
 resize:()=>{x.beginPath();x.roundRect(-.4,-.4,.8,.8,.08);x.stroke();x.beginPath();x.moveTo(-.12,.2);x.lineTo(.2,-.12);x.moveTo(.02,-.12);x.lineTo(.2,-.12);x.lineTo(.2,.06);x.stroke()},
 user:()=>{x.beginPath();x.arc(0,-.28,.22,0,TAU);x.stroke();x.beginPath();x.moveTo(-.4,.42);x.bezierCurveTo(-.4,.02,.4,.02,.4,.42);x.stroke()},
 users:()=>{x.beginPath();x.arc(-.12,-.25,.19,0,TAU);x.stroke();x.beginPath();x.moveTo(-.46,.4);x.bezierCurveTo(-.46,.03,.22,.03,.22,.4);x.stroke();x.beginPath();x.arc(.22,-.32,.15,-1.9,1.6);x.stroke();x.beginPath();x.moveTo(.32,.02);x.bezierCurveTo(.5,.08,.5,.25,.5,.36);x.stroke()},
 cart:()=>{x.beginPath();x.moveTo(-.45,-.35);x.lineTo(-.3,-.35);x.lineTo(-.18,.18);x.lineTo(.32,.18);x.lineTo(.42,-.18);x.lineTo(-.24,-.18);x.stroke();[-.1,.26].forEach(c=>{x.beginPath();x.arc(c,.34,.05,0,TAU);x.stroke()})},
 hourglass:()=>{x.beginPath();x.moveTo(-.3,-.42);x.lineTo(.3,-.42);x.moveTo(-.3,.42);x.lineTo(.3,.42);x.moveTo(-.24,-.42);x.bezierCurveTo(-.24,-.1,.24,-.06,.24,.42);x.moveTo(.24,-.42);x.bezierCurveTo(.24,-.1,-.24,-.06,-.24,.42);x.stroke()},
 recycle:()=>{for(let i=0;i<3;i++){x.save();x.rotate(i*TAU/3);x.beginPath();x.arc(0,0,.36,-1.35,-.05);x.stroke();x.beginPath();x.moveTo(.36,-.02);x.lineTo(.46,-.16);x.moveTo(.36,-.02);x.lineTo(.22,-.12);x.stroke();x.restore()}},
 mail:()=>{x.beginPath();x.roundRect(-.42,-.3,.84,.6,.08);x.stroke();x.beginPath();x.moveTo(-.4,-.26);x.lineTo(0,.06);x.lineTo(.4,-.26);x.stroke()},
 play:()=>{x.beginPath();x.moveTo(-.18,-.3);x.lineTo(.32,0);x.lineTo(-.18,.3);x.closePath();x.stroke()},
 check:()=>{x.beginPath();x.moveTo(-.32,0);x.lineTo(-.08,.24);x.lineTo(.36,-.24);x.stroke()},
 cross:()=>{x.beginPath();x.moveTo(-.28,-.28);x.lineTo(.28,.28);x.moveTo(.28,-.28);x.lineTo(-.28,.28);x.stroke()},
 money:()=>{x.beginPath();x.moveTo(0,-.45);x.lineTo(0,.45);x.moveTo(.26,-.24);x.bezierCurveTo(.2,-.36,-.3,-.38,-.28,-.12);x.bezierCurveTo(-.26,.06,.3,.0,.3,.2);x.bezierCurveTo(.3,.4,-.2,.4,-.28,.24);x.stroke()},
 bulb:()=>{x.beginPath();x.arc(0,-.1,.28,2.4,.74+TAU);x.stroke();x.beginPath();x.moveTo(-.14,.18);x.lineTo(-.14,.3);x.lineTo(.14,.3);x.lineTo(.14,.18);x.moveTo(-.1,.42);x.lineTo(.1,.42);x.stroke()},
 lock:()=>{x.beginPath();x.roundRect(-.32,-.04,.64,.46,.08);x.stroke();x.beginPath();x.arc(0,-.06,.2,Math.PI,0);x.lineTo(.2,-.04);x.moveTo(-.2,-.04);x.lineTo(-.2,-.06);x.stroke()},
 star:()=>{x.beginPath();for(let i=0;i<10;i++){const r=i%2?.18:.44,a=-Math.PI/2+i*Math.PI/5;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}x.closePath();x.stroke()},
 chart:()=>{x.beginPath();x.moveTo(-.4,-.4);x.lineTo(-.4,.4);x.lineTo(.42,.4);x.moveTo(-.28,.18);x.lineTo(-.06,-.04);x.lineTo(.08,.08);x.lineTo(.36,-.26);x.stroke()},
 heart:()=>{x.beginPath();x.moveTo(0,.36);x.bezierCurveTo(-.6,-.04,-.28,-.56,0,-.2);x.bezierCurveTo(.28,-.56,.6,-.04,0,.36);x.stroke()},
 phone:()=>{x.beginPath();x.roundRect(-.22,-.42,.44,.84,.09);x.stroke();x.beginPath();x.moveTo(-.06,.3);x.lineTo(.06,.3);x.stroke()},
 doc:()=>{x.beginPath();x.moveTo(-.3,-.42);x.lineTo(.12,-.42);x.lineTo(.3,-.24);x.lineTo(.3,.42);x.lineTo(-.3,.42);x.closePath();x.stroke();x.beginPath();[-.12,.04,.2].forEach(y=>{x.moveTo(-.16,y);x.lineTo(.16,y)});x.stroke()},
 clock:()=>{x.beginPath();x.arc(0,0,.4,0,TAU);x.stroke();x.beginPath();x.moveTo(0,-.24);x.lineTo(0,0);x.lineTo(.16,.1);x.stroke()},
 bolt:()=>{x.beginPath();x.moveTo(.08,-.46);x.lineTo(-.26,.06);x.lineTo(0,.06);x.lineTo(-.08,.46);x.lineTo(.26,-.06);x.lineTo(0,-.06);x.closePath();x.stroke()},
 target:()=>{[.4,.25,.1].forEach(r=>{x.beginPath();x.arc(0,0,r,0,TAU);x.stroke()})},
 gift:()=>{x.beginPath();x.rect(-.36,-.1,.72,.5);x.rect(-.42,-.24,.84,.14);x.moveTo(0,-.24);x.lineTo(0,.4);x.stroke();x.beginPath();x.moveTo(0,-.24);x.bezierCurveTo(-.3,-.5,-.36,-.24,0,-.24);x.bezierCurveTo(.3,-.5,.36,-.24,0,-.24);x.stroke()},
 chat:()=>{x.beginPath();x.roundRect(-.42,-.34,.84,.56,.14);x.stroke();x.beginPath();x.moveTo(-.18,.22);x.lineTo(-.26,.4);x.lineTo(.02,.22);x.stroke()},
 search:()=>{x.beginPath();x.arc(-.06,-.06,.28,0,TAU);x.stroke();x.beginPath();x.moveTo(.14,.14);x.lineTo(.4,.4);x.stroke()},
 gear:()=>{x.beginPath();for(let i=0;i<16;i++){const r=i%2?.3:.42,a=i*TAU/16;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}x.closePath();x.stroke();x.beginPath();x.arc(0,0,.12,0,TAU);x.stroke()},
 camera:()=>{x.beginPath();x.roundRect(-.42,-.22,.84,.56,.08);x.stroke();x.beginPath();x.arc(0,.06,.16,0,TAU);x.moveTo(-.14,-.22);x.lineTo(-.08,-.34);x.lineTo(.08,-.34);x.lineTo(.14,-.22);x.stroke()},
 home:()=>{x.beginPath();x.moveTo(-.4,-.02);x.lineTo(0,-.4);x.lineTo(.4,-.02);x.moveTo(-.3,-.1);x.lineTo(-.3,.38);x.lineTo(.3,.38);x.lineTo(.3,-.1);x.stroke()},
 eye:()=>{x.beginPath();x.moveTo(-.46,0);x.quadraticCurveTo(0,-.46,.46,0);x.quadraticCurveTo(0,.46,-.46,0);x.stroke();x.beginPath();x.arc(0,0,.13,0,TAU);x.stroke()},
 fire:()=>{x.beginPath();x.moveTo(0,.42);x.bezierCurveTo(-.4,.42,-.42,0,-.18,-.2);x.bezierCurveTo(-.16,-.02,-.04,0,0,-.42);x.bezierCurveTo(.2,-.2,.42,0,.34,.2);x.bezierCurveTo(.3,.36,.18,.42,0,.42);x.stroke()},
 bell:()=>{x.beginPath();x.moveTo(-.34,.22);x.bezierCurveTo(-.24,.1,-.3,-.34,0,-.34);x.bezierCurveTo(.3,-.34,.24,.1,.34,.22);x.closePath();x.stroke();x.beginPath();x.arc(0,.32,.08,0,Math.PI);x.stroke()},
 calendar:()=>{x.beginPath();x.roundRect(-.4,-.32,.8,.72,.08);x.moveTo(-.4,-.1);x.lineTo(.4,-.1);x.moveTo(-.18,-.44);x.lineTo(-.18,-.24);x.moveTo(.18,-.44);x.lineTo(.18,-.24);x.stroke()},
 mic:()=>{x.beginPath();x.roundRect(-.13,-.42,.26,.5,.13);x.stroke();x.beginPath();x.arc(0,-.04,.28,0,Math.PI);x.moveTo(0,.24);x.lineTo(0,.42);x.stroke()},
 rocket:()=>{x.beginPath();x.moveTo(0,-.46);x.bezierCurveTo(.26,-.24,.22,.1,.14,.24);x.lineTo(-.14,.24);x.bezierCurveTo(-.22,.1,-.26,-.24,0,-.46);x.stroke();x.beginPath();x.arc(0,-.12,.07,0,TAU);x.moveTo(-.14,.1);x.lineTo(-.3,.3);x.moveTo(.14,.1);x.lineTo(.3,.3);x.moveTo(0,.3);x.lineTo(0,.44);x.stroke()},
 sparkle:()=>{for(let i=0;i<8;i++){const a=i*TAU/8;x.beginPath();x.moveTo(Math.cos(a)*.1,Math.sin(a)*.1);x.lineTo(Math.cos(a)*.42,Math.sin(a)*.42);x.stroke()}},
 link:()=>{x.beginPath();x.roundRect(-.44,-.14,.5,.28,.14);x.roundRect(-.06,-.14,.5,.28,.14);x.stroke()},
 question:()=>{x.beginPath();x.arc(0,-.16,.2,Math.PI*1.05,Math.PI*.45);x.lineTo(0,.12);x.stroke();x.beginPath();x.arc(0,.32,.03,0,TAU);x.stroke()}
};
/* icône de taille S centrée en (X,Y) ; tile : square | circle | none | glow */
function icon(name,X,Y,S,o={}){x.save();x.translate(X,Y);const tile=o.tile||'square';
 if(tile=='square'||tile=='circle'){const T=S*1.0;shadow(2.4,.3);x.beginPath();if(tile=='circle')x.arc(0,0,T*.5,0,TAU);else x.roundRect(-T/2,-T/2,T,T,T*.26);
  const g=x.createLinearGradient(0,-T/2,0,T/2);const base=o.bg||(o.accent?P.accent:(DARK?'#f4f4f5':'#ffffff'));g.addColorStop(0,mix(base,'#ffffff',.18));g.addColorStop(1,mix(base,'#000000',o.accent?.18:.06));x.fillStyle=g;x.fill();x.shadowColor='transparent';
  x.lineWidth=Math.max(1,m*.15);x.strokeStyle=o.accent?mix(P.accent,'#ffffff',.35):(DARK?'rgba(255,255,255,.9)':'rgba(0,0,0,.08)');x.stroke()}
 if(tile=='glow'){const g=x.createRadialGradient(0,0,0,0,0,S*.9);g.addColorStop(0,rgba(o.col||P.accent,.55));g.addColorStop(1,rgba(o.col||P.accent,0));x.fillStyle=g;x.beginPath();x.arc(0,0,S*.9,0,TAU);x.fill()}
 const ink=o.col||((tile=='square'||tile=='circle')?(o.accent?'#ffffff':'#151518'):P.fg);const s=S*(tile=='none'||tile=='glow'?1:.56);x.scale(s,s);x.lineWidth=(o.lw||.075);x.lineCap='round';x.lineJoin='round';x.strokeStyle=ink;(ICON[name]||ICON.user)();x.restore()}

/* petite silhouette de personne pleine (foules) */
function person(X,Y,S,col){x.fillStyle=col;x.beginPath();x.arc(X,Y-S*.3,S*.22,0,TAU);x.fill();x.beginPath();x.moveTo(X-S*.38,Y+S*.42);x.bezierCurveTo(X-S*.38,Y-S*.02,X+S*.38,Y-S*.02,X+S*.38,Y+S*.42);x.closePath();x.fill()}

/* ---------- fonds ---------- */
function drawBg(sc,cam){const bg=sc.bg||(C.motion&&C.motion.bg)||'dark';
 const base=bg=='dark'?P.dark:bg=='black'?'#000':bg=='light'?P.paper:bg=='canvas'?'#ececea':bg=='paper'?'#f3efe6':bg;x.fillStyle=base;x.fillRect(0,0,W,H);
 if(bg=='black')return;
 x.save();cam();const step=m*(bg=='canvas'?4.6:2.2),R=Math.max(W,H)*1.4;
 if(bg=='dark'){x.fillStyle='rgba(255,255,255,.075)';for(let yy=-R;yy<H+R;yy+=step)for(let xx=-R;xx<W+R;xx+=step){if(xx<-W*.6||xx>W*1.6||yy<-H*.6||yy>H*1.6)continue;x.fillRect(xx,yy,m*.16,m*.16)}}
 if(bg=='canvas'||bg=='light'){x.strokeStyle=bg=='canvas'?'rgba(0,0,0,.055)':'rgba(0,0,0,.05)';x.lineWidth=Math.max(1,m*.08);x.beginPath();for(let xx=-W*.6;xx<W*1.6;xx+=step){x.moveTo(xx,-H*.6);x.lineTo(xx,H*1.6)}for(let yy=-H*.6;yy<H*1.6;yy+=step){x.moveTo(-W*.6,yy);x.lineTo(W*1.6,yy)}x.stroke()}
 x.restore();
 if(bg=='light'){const g=x.createRadialGradient(W/2,H*.42,0,W/2,H*.42,Math.min(W,H)*.55);g.addColorStop(0,P.paper);g.addColorStop(1,rgba(P.paper,0));x.fillStyle=g;x.fillRect(0,0,W,H);
  x.fillStyle='rgba(0,0,0,.035)';for(let yy=0;yy<H;yy+=m*1.1)for(let xx=(yy/m/1.1)%2?m*.55:0;xx<W;xx+=m*1.1){const d=Math.hypot(xx-W/2,yy-H*.42)/Math.max(W,H);if(d>.32)x.fillRect(xx,yy,m*.18,m*.18)}}
 if(bg=='dark'||bg[0]=='#'){const g=x.createRadialGradient(W/2,H*.45,Math.min(W,H)*.2,W/2,H*.45,Math.max(W,H)*.75);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${DARK?.72:.1})`);x.fillStyle=g;x.fillRect(0,0,W,H)}}

/* ---------- A-roll (la personne) ---------- */
/* image d'un clip vidéo (dossier d'images 0001.jpg… à 30 i/s) : "clip":"clips/demo1" ou {dir,n,speed,from,loop} */
const clipImg=(c,lt)=>{if(!c)return null;const d=c.dir||c,n=c.n||99999,i=Math.max(0,Math.floor(((c.from||0)+lt)*30*(c.speed||1)));return load(`${d}/${pad((c.loop===false?Math.min(i,n-1):i%n)+1)}.jpg`)};
async function frame(t,sc){if(!C.source||!C.source.frames)return null;const {f}=await faceAt(t,sc);return f}
function placeholder(X,Y,w,h){const g=x.createLinearGradient(0,Y,0,Y+h);g.addColorStop(0,'#2b2a2e');g.addColorStop(1,'#151418');x.fillStyle=g;x.fillRect(X,Y,w,h);const S=Math.min(w,h)*.7;person(X+w/2,Y+h-S*.4,S,'rgba(255,255,255,.07)');txt('A-ROLL',X+w/2,Y+h*.5,Math.min(w,h)*.07,{w:700,col:'rgba(255,255,255,.22)',ls:Math.min(w,h)*.01})}
// Règle du kit : une vidéo face caméra commence TOUJOURS sur le visage. Pendant les faceFirst premières secondes
// de la première scène (1,5 s par défaut, "motion":{"faceFirst":0} pour couper), la personne est en plein écran.
function faceFirst(sc,lt){if(!C.source||!C.source.frames||C.scenes.indexOf(sc)!==0)return false;const ff=(C.motion&&C.motion.faceFirst)??1.5;const m0=typeof sc.aroll=='string'?sc.aroll:(sc.aroll&&sc.aroll.mode)||'';return lt<ff&&m0!='full'&&m0!='right'&&m0!='none'}
async function aroll(t,sc){const A=Object.assign({mode:(H>W&&C.source&&C.source.frames)?'bottom':'none'},typeof sc.aroll=='string'?{mode:sc.aroll}:(sc.aroll||{}));if(faceFirst(sc,t-sc.t0))A.mode='full';if(A.mode=='none')return;
 const f=await frame(t,sc);
 if(A.mode=='bottom'){const y0=H*(A.y??.7),h=H-y0;x.save();x.beginPath();x.rect(0,y0,W,h);x.clip();if(f)cover(f,0,y0,W,h,A.fy??.25,A.z||1);else placeholder(0,y0,W,h);x.restore();
  const g=x.createLinearGradient(0,y0-1,0,y0+m*(A.fade??7));const bc=(sc.bg||'dark')=='black'?'#000':DARK?P.dark:P.paper;g.addColorStop(0,bc);g.addColorStop(1,rgba(bc,0));x.fillStyle=g;x.fillRect(0,y0-1,W,m*(A.fade??7)+1);return}
 if(A.mode=='full'||A.mode=='right'){x.save();const z=punchZ(t-sc.t0,sc.t1-sc.t0,A.z);if(A.mode=='right')x.translate(W*(A.shift??.17),0);x.translate(W/2,H*.4);x.scale(z,z);x.translate(-W/2,-H*.4);if(f)cover(f,0,0,W,H,A.fy??.4);else placeholder(0,0,W,H);x.restore();
  if(A.mode=='right'){const g=x.createLinearGradient(0,0,W*.62,0);g.addColorStop(0,'rgba(4,4,6,.97)');g.addColorStop(.6,'rgba(4,4,6,.75)');g.addColorStop(1,'rgba(4,4,6,0)');x.fillStyle=g;x.fillRect(0,0,W*.65,H)}
  if(A.dim){x.fillStyle=`rgba(0,0,0,${A.dim})`;x.fillRect(0,0,W,H)}
  if(A.blur){/* fond flou derrière une carte */}
  if(A.grade!==false){const g=x.createLinearGradient(0,H*.55,0,H);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.55)');x.fillStyle=g;x.fillRect(0,H*.55,W,H*.45)}}}

/* ---------- 1. titre cinématique (haut du cadre) ----------
   {kind:"title", top:"Chaque business se résume à", main:"3 choses *simples*", y, size, underline} */
function title(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??(H>W?.115:.13)),ts=m*(L.size||(H>W?6.2:5.4))*(L.ts||.5);let S=m*(L.size||(H>W?6.2:5.4));
 const segs=String(L.main||'').split(/(\*[^*]+\*)/).filter(Boolean).flatMap(p=>p.startsWith('*')?[{s:p.slice(1,-1),it:1}]:p.split(/(\s+)/).filter(Boolean).map(s=>({s,it:0})));
 let tw=0;const meas=()=>{x.save();tw=0;segs.forEach(g=>{x.font=g.it?fnt(400,S*1.16,SERIF,true):fnt(800,S);g.w=x.measureText(g.s).width;tw+=g.w});x.restore()};meas();if(tw>W*(L.maxw||.9)){S*=W*(L.maxw||.9)/tw;meas()}
 const al=L.al||'center',x0=al=='left'?X:al=='right'?X-tw:X-tw/2;const k=v.kout,a=1-k;
 if(L.top){const e=eo(rp(v.t,0,.3));txt(L.top,al=='left'?X:al=='right'?X:X,Y-S*.95,ts,{w:600,col:P.sub,al,a:e*a,ls:0})}
 let cx=x0,wi=0;segs.forEach(g=>{if(!g.s.trim()){cx+=g.w;return}const st=.08+wi*.07;wi++;const e=eo(rp(v.t,st,st+.3));if(e<=0){cx+=g.w;return}
  x.save();x.globalAlpha*=e*a;const bl=(1-e)*m*1.2+k*m*1.4;if(bl>.3)x.filter=`blur(${bl.toFixed(1)}px)`;x.font=g.it?fnt(400,S*1.16,SERIF,true):fnt(800,S);x.textBaseline='middle';x.textAlign='left';x.fillStyle=g.it&&L.itCol?L.itCol:P.fg;x.letterSpacing=(g.it?0:-S*.035)+'px';if(DARK){x.shadowColor='rgba(0,0,0,.6)';x.shadowBlur=S*.3}x.fillText(g.s,cx,Y+(1-e)*S*.35+(g.it?S*.04:0));x.restore();cx+=g.w});
 if(L.underline!==false){const st=.12+wi*.07,e=inout(rp(v.t,st,st+.4));if(e>0){x.save();x.globalAlpha*=a;x.fillStyle=L.lineCol||P.accent;const uw=tw*(L.uw||1.04);rr(X-(al=='center'?uw/2:al=='right'?uw:0)+(al=='center'?0:0),Y+S*.66,uw*e,S*.085,S*.04);x.shadowColor=rgba(P.accent,.8);x.shadowBlur=m*1.2;x.fill();x.restore()}}}

/* ---------- 2. phrase qui s'écrit mot à mot (toile blanche / sous-titre 16:9) ----------
   {kind:"typeline", text:"Rend le spectateur [accro] jusqu'à la fin", x, y, size, maxw, al, wps, times} */
function typeline(L,lt){const v=life(lt,L);if(!v)return;const S=m*(L.size||3.4),maxw=W*(L.maxw||.42),al=L.al||'left',X=W*(L.x??.5),Y=H*(L.y??.5);
 const words=String(L.text||'').split(/\s+/).filter(Boolean).map(s=>{const h=/^\[.*\]$/.test(s)||/^\[/.test(s);return {s:s.replace(/[\[\]]/g,''),h:/\[/.test(s)||/\]/.test(s)}});
 // les crochets peuvent couvrir plusieurs mots : [mot un deux]
 let open=false;words.forEach((w,i,arr)=>{const raw=String(L.text).split(/\s+/).filter(Boolean)[i];if(raw.startsWith('['))open=true;w.h=open;if(raw.endsWith(']'))open=false});
 const wps=L.wps||3.2,times=L.times||words.map((_,i)=>.05+i/wps);
 x.save();x.font=fnt(L.w||600,S);const sp=x.measureText(' ').width;const lines=[[]];let lw=0;words.forEach(w=>{w.w=x.measureText(w.s).width+(w.h?S*.36:0);if(lw+w.w>maxw&&lines.at(-1).length){lines.push([]);lw=0}lines.at(-1).push(w);lw+=w.w+sp});x.restore();
 const lh=S*1.38,ytop=Y-(lines.length-1)*lh/2;const a=1-v.kout;
 lines.forEach((ln,li)=>{const tot=ln.reduce((s,w)=>s+w.w,0)+sp*(ln.length-1);let cx=al=='left'?X:al=='right'?X-tot:X-tot/2;const yy=ytop+li*lh;
  ln.forEach(w=>{const i=words.indexOf(w),ti=times[i]??0,age=v.t-ti;if(age<0){cx+=w.w+sp;return}const e=eo(rp(age,0,.22)),fresh=1-rp(age,.15,.5);
   x.save();x.globalAlpha*=a*e;const bl=(1-e)*m*.9;if(bl>.3)x.filter=`blur(${bl.toFixed(1)}px)`;
   if(w.h){const bx=eo(rp(age,.05,.3));x.fillStyle=L.hlCol||P.blue;rr(cx,yy-S*.62,w.w*bx,S*1.24,S*.14);x.fill();x.font=fnt(700,S);x.fillStyle='#fff';x.textAlign='left';x.textBaseline='middle';x.fillText(w.s,cx+S*.18,yy+S*.02)}
   else{x.font=fnt(L.w||600,S);x.textAlign='left';x.textBaseline='middle';x.fillStyle=fresh>0?mix(DARK?'#ffffff':P.ink,L.freshCol||'#7aa2ff',fresh*.85):(L.col||P.fg);if(DARK&&L.sh!==false){x.shadowColor='rgba(0,0,0,.6)';x.shadowBlur=S*.3}x.fillText(w.s,cx,yy)}
   x.restore();cx+=w.w+sp})})}

/* ---------- 3. badges numérotés (listes, chapitres) ----------
   {kind:"badges", items:["1","2","3","4","5"], x, y, s, lines:true, labels:[...]} */
const BADGE=['#1d5cf5','#13a6e6','#5b3df0','#17b897','#22307e','#e3262d','#f59e0b'];
function badges(L,lt){const v=life(lt,L);if(!v)return;const it=L.items||Array.from({length:L.n||5},(_,i)=>String(i+1)),S=m*(L.s||6),gap=S*(L.gap||1.45),n=it.length,X=W*(L.x??.5),Y=H*(L.y??.5),x0=X-(n-1)*gap/2,st=L.stagger??.12,cols=L.colors||BADGE;
 const a=1-v.kout;
 if(L.lines){x.save();x.globalAlpha*=a*.7;x.lineWidth=Math.max(1,m*.18);it.forEach((_,i)=>{const bx=x0+i*gap,e=inout(rp(v.t,i*st*.5,.5+i*st*.5));if(e<=0)return;x.strokeStyle=cols[i%cols.length];x.beginPath();const sx=bx+(i-(n-1)/2)*gap*.5,sy=Y-H*.55;x.moveTo(sx,sy);x.bezierCurveTo(sx,Y-H*.2,bx,Y-H*.25,bx,lerp(sy,Y-S*.55,e));x.stroke()});x.restore()}
 it.forEach((s,i)=>{const bx=x0+i*gap,kk=rp(v.t,.1+i*st,.1+i*st+.32);if(kk<=0)return;const b=back(kk),e=eo(kk);x.save();x.globalAlpha*=a*cl(kk*3);x.translate(bx,Y);x.scale(.5+.5*b,.5+.5*b);if((1-e)>.05)x.filter=`blur(${((1-e)*m*1.2).toFixed(1)}px)`;
  shadow(2,.25);const c=cols[i%cols.length];const g=x.createLinearGradient(0,-S/2,0,S/2);g.addColorStop(0,mix(c,'#ffffff',.18));g.addColorStop(1,mix(c,'#000000',.12));x.fillStyle=g;rr(-S/2,-S/2,S,S,S*.24);x.fill();x.shadowColor='transparent';x.lineWidth=Math.max(1,m*.12);x.strokeStyle=rgba('#ffffff',.35);x.stroke();
  x.font=fnt(800,S*.48);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.fillText(s,0,S*.03);x.restore();
  if(L.labels&&L.labels[i]){txt(L.labels[i],bx,Y+S*1.05,S*.34,{w:600,col:P.sub,a:a*e})}})}

/* ---------- 4. anneau de pourcentage ----------
   {kind:"donut", segments:[[28,"A-roll"],[72,"Plein écran"]], x, y, r} */
function donut(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.45),R=m*(L.r||11),th=R*(L.th||.2),a=1-v.kout,segs=L.segments||[[28,''],[72,'']],cols=L.colors||[mix(P.blue,'#ffffff',.45),P.blue,P.accent,P.green];
 const tr=inout(rp(v.t,0,.45));x.save();x.globalAlpha*=a;x.lineCap='butt';x.lineWidth=th;x.strokeStyle=DARK?'rgba(255,255,255,.13)':'rgba(0,0,0,.1)';x.beginPath();x.arc(X,Y,R,-Math.PI/2,-Math.PI/2+TAU*tr);x.stroke();
 let acc=0,t0=.45;const dur=L.dur||.9;segs.forEach(([val,lab,col],i)=>{const k=inout(rp(v.t,t0,t0+dur));t0+=dur+(L.pause??.35);if(k<=0){acc+=val;return}const a0=-Math.PI/2+TAU*acc/100,a1=a0+TAU*val/100*k;
  x.strokeStyle=col||cols[i%cols.length];x.lineWidth=th;x.beginPath();x.arc(X,Y,R,a0,a1);x.stroke();
  const mid=(a0+a0+TAU*val/100)/2,lx=X+Math.cos(i==0?-2.35:mid)*(R+th*1.6+m*3.5),ly=Y+Math.sin(i==0?-2.35:mid)*(R+th*1.6+m*2.5);
  x.save();x.font=fnt(800,m*3.2);x.fillStyle=P.fg;x.textAlign='center';x.textBaseline='middle';x.fillText(Math.round(val*k)+'%',lx,ly);if(lab){x.font=fnt(500,m*1.8);x.fillStyle=P.sub;x.fillText(lab,lx,ly+m*2.8)}x.restore();acc+=val});x.restore()}

/* ---------- 5. entonnoir en disques 3D (chapitres, étapes) ----------
   {kind:"funnel", items:["Trafic","Tunnel","Offre"], x, y, w, gap, stagger} */
function funnel(L,lt){const v=life(lt,L);if(!v)return;const it=L.items||['Trafic','Tunnel','Offre'],n=it.length,X=W*(L.x??.5),Y=H*(L.y??.36),w0=m*(L.w||(H>W?66:40)),gap=m*(L.gap||(H>W?11:8.5)),st=L.stagger??.35,a=1-v.kout,y0=Y-(n-1)*gap/2,c=P.accent;
 x.save();x.globalAlpha*=a;const gl=x.createRadialGradient(X,Y,0,X,Y,w0*.8);gl.addColorStop(0,rgba(c,.35*eo(rp(v.t,0,.6))));gl.addColorStop(1,rgba(c,0));x.fillStyle=gl;x.fillRect(X-w0,Y-w0,w0*2,w0*2);x.restore();
 for(let i=n-1;i>=0;i--){const kk=rp(v.t,i*st,i*st+.4);if(kk<=0)continue;const e=eo(kk),ww=w0*(1-i*(L.taper??.16)),hh=m*(L.h||3.4),ey=ww*.09,yy=y0+i*gap-(1-e)*m*9;
  x.save();x.globalAlpha*=a*cl(kk*2.5);if(e<.95)x.filter=`blur(${((1-e)*m*1.6).toFixed(1)}px)`;
  const sg=x.createLinearGradient(X-ww/2,0,X+ww/2,0);sg.addColorStop(0,mix(c,'#2a0004',.55));sg.addColorStop(.5,mix(c,'#ffffff',.08));sg.addColorStop(1,mix(c,'#2a0004',.55));x.fillStyle=sg;
  x.beginPath();x.ellipse(X,yy+hh,ww/2*(1-.08),ey,0,0,Math.PI);x.lineTo(X-ww/2,yy);x.ellipse(X,yy,ww/2,ey,0,Math.PI,0,true);x.closePath();x.shadowColor=rgba(c,.7);x.shadowBlur=m*3;x.fill();x.shadowColor='transparent';
  const tg=x.createLinearGradient(0,yy-ey,0,yy+ey);tg.addColorStop(0,mix(c,'#ffffff',.35));tg.addColorStop(1,mix(c,'#000000',.15));x.fillStyle=tg;x.beginPath();x.ellipse(X,yy,ww/2,ey,0,0,TAU);x.fill();
  x.strokeStyle=rgba('#ffffff',.45);x.lineWidth=Math.max(1,m*.12);x.stroke();
  x.font=fnt(700,m*(L.ts||(H>W?3.4:2.6)));x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.shadowColor='rgba(80,0,0,.6)';x.shadowBlur=m*.6;x.fillText(it[i],X,yy+m*.15);x.restore()}}

/* ---------- 6. foule d'icônes (audience, marché, inconnus) ----------
   {kind:"crowd", mode:"ring"|"grid", n:120, red:.35, center:"user", label:"Influenceur", q:2.1} */
function crowd(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.42),a=1-v.kout,S=m*(L.s||2.4),red=L.red??.3,n=L.n||(L.mode=='grid'?96:140),dim=L.q!=null?.25+.75*(1-eo(rp(v.t,L.q,L.q+.3))):1;
 const base=DARK?'#ffffff':'#3a3d44';x.save();x.globalAlpha*=a;
 if((L.mode||'ring')=='ring'){const R=m*(L.r||24),rings=L.rings||6;let k=0;for(let r=0;r<rings;r++){const rr0=R*(.32+.68*r/(rings-1)),cnt=Math.round(n*(rr0/R)/(rings*.62));for(let j=0;j<cnt;j++){k++;const ang=j/cnt*TAU+r*.37+v.t*(L.spin??.06)*(r%2?1:-1),d=r/(rings-1),kk=eo(rp(v.t,d*.45,d*.45+.3));if(kk<=0)continue;const px=X+Math.cos(ang)*rr0,py=Y+Math.sin(ang)*rr0,isR=hash(k)<red;
   x.globalAlpha=a*kk*dim*(isR?1:.42+.4*(1-d));person(px,py,S*(.82+.18*(1-d)),isR?P.accent:base)}}}
 else{const cols=L.cols||10,rows=Math.ceil(n/cols),gx=L.gx?m*L.gx:S*1.85,gy=L.gy?m*L.gy:S*2.25,x0=X-(cols-1)*gx/2,y0=Y-(rows-1)*gy/2;for(let i=0;i<n;i++){const c=i%cols,r=Math.floor(i/cols),d=(c+r)/(cols+rows),kk=eo(rp(v.t,d*.6,d*.6+.25));if(kk<=0)continue;const isR=hash(i+9)<red;x.globalAlpha=a*kk*dim*(isR?1:.85-.45*(c/cols));person(x0+c*gx,y0+r*gy,S,isR?P.accent:base)}}
 x.restore();
 if(L.center){const kk=rp(v.t,.15,.5);if(kk>0){const b=back(kk),C2=m*(L.cs||9);x.save();x.globalAlpha*=a;x.translate(X,Y);x.scale(b,b);x.translate(-X,-Y);
  const g=x.createRadialGradient(X,Y,0,X,Y,C2*1.3);g.addColorStop(0,DARK?'rgba(0,0,0,.95)':'rgba(239,239,237,.95)');g.addColorStop(1,DARK?'rgba(0,0,0,0)':'rgba(239,239,237,0)');x.fillStyle=g;x.beginPath();x.arc(X,Y,C2*1.3,0,TAU);x.fill();
  icon(L.center,X,Y,C2,{tile:'circle',accent:L.centerAccent!==false});x.restore();
  if(L.label)pill({text:L.label,x:L.x??.5,y:(Y+C2*.72)/H,at:0,size:2},v.t+.0)}}
 if(L.q!=null){const kk=rp(v.t,L.q,L.q+.35);if(kk>0)txt('?',X,Y,m*(L.qs||16)*(.6+.4*back(kk)),{w:800,col:P.fg,a:a*cl(kk*3),sh:DARK})}}

/* ---------- 7. pipeline de nœuds reliés (automatisation, système, parcours) ----------
   {kind:"flow", nodes:[{icon:"hourglass",x:.3,y:.3,label:"Ton temps"},{icon:"cart",x:.5,y:.4},…], links:[[0,1],[1,2]], step:.45} */
async function flow(L,lt){const v=life(lt,L);if(!v)return;const N=L.nodes||[];const IM=await Promise.all(N.map(nd=>nd.img?load(nd.img):null)),S=m*(L.s||8),step=L.step??.5,a=1-v.kout;
 const ka=i=>N[i].at??i*step;
 x.save();x.globalAlpha*=a;x.lineWidth=Math.max(1.2,m*.28);x.strokeStyle=L.lineCol||P.line;x.lineCap='round';
 (L.links||N.slice(1).map((_,i)=>[i,i+1])).forEach(([p,q,lat])=>{const A=N[p],B=N[q];const st=lat??(ka(q)-.15);const e=inout(rp(v.t,st,st+.4));if(e<=0)return;const ax=W*A.x,ay=H*A.y,bx=W*B.x,by=H*B.y,horiz=Math.abs(bx-ax)>Math.abs(by-ay);
  const c1=horiz?[ (ax+bx)/2,ay]:[ax,(ay+by)/2],c2=horiz?[(ax+bx)/2,by]:[bx,(ay+by)/2];x.beginPath();const seg=40;for(let s=0;s<=seg*e;s++){const u2=s/seg,iu=1-u2;const px=iu*iu*iu*ax+3*iu*iu*u2*c1[0]+3*iu*u2*u2*c2[0]+u2*u2*u2*bx,py=iu*iu*iu*ay+3*iu*iu*u2*c1[1]+3*iu*u2*u2*c2[1]+u2*u2*u2*by;s?x.lineTo(px,py):x.moveTo(px,py)}x.stroke()});
 x.restore();
 N.forEach((nd,i)=>{const im=IM[i];const kk=rp(v.t,ka(i),ka(i)+.35);if(kk<=0)return;const X=W*nd.x,Y=H*nd.y,b=back(kk);x.save();x.globalAlpha*=a*cl(kk*3);x.translate(X,Y);x.scale(b,b);x.translate(-X,-Y);
  if(im){const R=S*.55;shadow();x.beginPath();x.arc(X,Y,R,0,TAU);x.fillStyle='#222';x.fill();x.shadowColor='transparent';x.save();x.clip();cover(im,X-R,Y-R,R*2,R*2,.3);x.restore();if(nd.accent){x.lineWidth=m*.5;x.strokeStyle=P.accent;x.stroke()}}
  else icon(nd.icon||'user',X,Y,S*(nd.s||1),{tile:nd.tile||(L.tile||'square'),accent:nd.accent});
  if(nd.label)txt(nd.label,X,Y+S*.82,m*(L.ls||(H>W?2.8:2.1)),{w:600,col:P.fg,a:.92,ls:0});if(nd.dashed){x.setLineDash([m*.6,m*.5]);x.strokeStyle=P.line;x.lineWidth=m*.2;x.beginPath();x.arc(X,Y,S*.68,0,TAU);x.stroke();x.setLineDash([])}x.restore()})}

/* ---------- 8. carte / téléphone / vidéo arrondie ----------
   {kind:"card", src:"img/doc.jpg" | aroll:true, x, y, w:.42, ratio:1.78, phone:false, push:.06, tilt:0} */
async function card(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.42),w=W*(L.w||(H>W?.5:.2)),h=w*(L.ratio||1.78),r=m*(L.r??2);
 const im=L.clip?await clipImg(L.clip,v.t):L.src?await load(L.src):L.aroll?await frame(SC.t,SC.sc):null;const push=1+(L.push||0)*rp(v.t,0,(L.out??(L.at||0)+3)-(L.at||0));
 fx(L,v,X,Y,()=>{x.translate(X,Y);if(L.tilt)x.rotate(L.tilt*Math.PI/180);x.scale(push,push);
  if(L.phone){shadow(4,.4);rr(-w/2-m*.9,-h/2-m*.9,w+m*1.8,h+m*1.8,r+m*.9);x.fillStyle='#0a0a0b';x.fill();x.shadowColor='transparent';x.lineWidth=m*.18;x.strokeStyle='#3a3a40';x.stroke()}else shadow(3.5,.35);
  rr(-w/2,-h/2,w,h,r);x.fillStyle=L.fill||(DARK?'#1c1d21':'#ffffff');x.fill();x.shadowColor='transparent';x.save();rr(-w/2,-h/2,w,h,r);x.clip();
  if(im)cover(im,-w/2,-h/2,w,h,L.fy??.35);else{x.fillStyle=L.fill||(DARK?'#26272c':'#e6e6e3');x.fillRect(-w/2,-h/2,w,h);if(L.aroll)placeholder(-w/2,-h/2,w,h)}
  if(L.caption){const g=x.createLinearGradient(0,h*.1,0,h/2);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.75)');x.fillStyle=g;x.fillRect(-w/2,0,w,h/2);x.font=fnt(800,w*.11);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.fillText(L.caption,0,h*.36)}
  x.restore();if(L.stroke!==false){x.lineWidth=Math.max(1,m*.14);x.strokeStyle=DARK?'rgba(255,255,255,.18)':'rgba(0,0,0,.1)';rr(-w/2,-h/2,w,h,r);x.stroke()}
  if(L.phone){x.fillStyle='#0a0a0b';rr(-w*.16,-h/2+m*.5,w*.32,m*1.5,m*.75);x.fill()}},L.in?undefined:'grow')}

/* ---------- 9. mur de cartes (références, portfolio, « toutes ses vidéos ») ----------
   {kind:"grid", imgs:[…], n:18, cols:9, w:.9, ratio:1.78, sweep:1.2} */
async function grid(L,lt){const v=life(lt,L);if(!v)return;const imgs=L.clips?await Promise.all(L.clips.map(c=>clipImg(c,v.t))):await Promise.all((L.imgs||[]).map(load)),n=L.n||imgs.length||18,cols=L.cols||Math.min(n,H>W?4:9),rows=Math.ceil(n/cols),X=W*(L.x??.5),Y=H*(L.y??.45),tw=W*(L.w||.9),gap=tw*.012,cw=(tw-gap*(cols-1))/cols,ch=cw*(L.ratio||1.78),th=rows*ch+(rows-1)*gap,a=1-v.kout,st=L.stagger??.025;
 for(let i=0;i<n;i++){const c=i%cols,r=Math.floor(i/cols),kk=rp(v.t,i*st,i*st+.3);if(kk<=0)continue;const b=back(kk),cx=X-tw/2+c*(cw+gap)+cw/2,cy=Y-th/2+r*(ch+gap)+ch/2;
  x.save();x.globalAlpha*=a*cl(kk*3);x.translate(cx,cy);x.scale(.6+.4*b,.6+.4*b);shadow(1.4,.3);rr(-cw/2,-ch/2,cw,ch,m*.8);x.fillStyle='#141416';x.fill();x.shadowColor='transparent';x.save();x.clip();
  const im=imgs.length?imgs[i%imgs.length]:null;if(im)cover(im,-cw/2,-ch/2,cw,ch,.35);else{const g=x.createLinearGradient(0,-ch/2,0,ch/2);g.addColorStop(0,'#1d1d21');g.addColorStop(1,'#0d0d0f');x.fillStyle=g;x.fillRect(-cw/2,-ch/2,cw,ch);x.fillStyle=hash(i)<.4?P.accent:'#3a3a42';rr(-cw*.3,-ch*.2,cw*.6,ch*.22,m*.4);x.fill();x.fillStyle='#2b2b31';x.fillRect(-cw/2,ch*.22,cw,ch*.28)}
  if(L.sweep!=null){const sw=rp(v.t,L.sweep+c*.04,L.sweep+c*.04+.35)*(1-rp(v.t,L.sweep+.6+c*.04,L.sweep+.9+c*.04));if(sw>0){x.fillStyle=rgba(P.blue,.35*sw);x.fillRect(-cw/2,-ch/2,cw,ch)}}
  x.restore();x.restore()}}

/* ---------- 10. annotation avec trait courbe ----------
   {kind:"callout", text:"Une seule police", x:.2, y:.2, to:[.38,.3]} */
function callout(L,lt){const v=life(lt,L);if(!v)return;const X=W*L.x,Y=H*L.y,[tx,ty]=(L.to||[L.x+.1,L.y+.1]).map((q,i)=>i?H*q:W*q),a=1-v.kout,right=tx>X,S=m*(L.size||2.2);
 x.save();x.font=fnt(500,S);const tw=x.measureText(L.text||'').width;x.restore();
 const sx=right?X+tw+m*1.2:X-m*1.2,e=inout(rp(v.t,.1,.5));x.save();x.globalAlpha*=a;x.strokeStyle=L.lineCol||P.line;x.lineWidth=Math.max(1,m*.16);x.beginPath();const seg=30;for(let s=0;s<=seg*e;s++){const k=s/seg,cx1=sx+(tx-sx)*.6,cy1=Y,px=(1-k)*(1-k)*sx+2*(1-k)*k*cx1+k*k*tx,py=(1-k)*(1-k)*Y+2*(1-k)*k*cy1+k*k*ty;s?x.lineTo(px,py):x.moveTo(px,py)}x.stroke();
 if(e>.98){x.fillStyle=P.line;x.beginPath();x.arc(tx,ty,m*.45,0,TAU);x.fill()}x.restore();
 const n=Math.round((L.text||'').length*eo(rp(v.t,0,.45)));txt((L.text||'').slice(0,n),right?X:X,Y,S,{w:500,al:right?'left':'right',col:P.fg,a,ls:0})}

/* ---------- 11. compteur (abonnés, chiffre d'affaires, vues) ----------
   {kind:"counter", from:0, to:270000, prefix:"", suffix:" abonnés", label:"en 9 mois", x, y, size, dur} */
const fmt=(n,L)=>{const s=Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g,L.sep??'\u202f');return (L.prefix||'')+s+(L.suffix||'')};
function counter(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.42),S=m*(L.size||12),k=(L.ease=='lin'?rp:(t,a,b)=>eo(rp(t,a,b)))(v.t,.1,.1+(L.dur||1.6));
 fx(L,v,X,Y,()=>{txt(fmt((L.from||0)+((L.to??100)-(L.from||0))*k,L),X,Y,S,{w:800,col:L.accent?P.accent:P.fg,sh:DARK,ls:-S*.04});if(L.label)txt(L.label,X,Y+S*.78,S*.24,{w:600,col:P.sub,ls:0})},'rise')}

/* ---------- 12. courbe de croissance ----------
   {kind:"chart", points:[.1,.15,.12,.3,.45,.42,.7,.95], value:"2 500 000 €", x, y, w, h, panel:true} */
function chart(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.42),w=W*(L.w||(H>W?.72:.36)),h=w*(L.ratio||.62),pts=L.points||[.08,.14,.12,.26,.22,.42,.55,.5,.78,.95],col=L.col||P.green,a=1-v.kout;
 fx(L,v,X,Y,()=>{if(L.panel!==false){shadow(3,.35);rr(X-w/2-m*2.5,Y-h/2-m*6,w+m*5,h+m*9,m*2);x.fillStyle=DARK?'#141518':'#ffffff';x.fill();x.shadowColor='transparent';x.strokeStyle=DARK?'rgba(255,255,255,.1)':'rgba(0,0,0,.08)';x.lineWidth=Math.max(1,m*.12);x.stroke()}
  x.strokeStyle=DARK?'rgba(255,255,255,.07)':'rgba(0,0,0,.06)';x.lineWidth=1;for(let i=0;i<=4;i++){const yy=Y-h/2+h*i/4;x.beginPath();x.moveTo(X-w/2,yy);x.lineTo(X+w/2,yy);x.stroke()}
  const e=inout(rp(v.t,.25,.25+(L.dur||1.3))),n=pts.length-1,P2=pts.map((p,i)=>[X-w/2+w*i/n,Y+h/2-h*p]);const upto=e*n,i0=Math.floor(upto),fr=upto-i0;const path=P2.slice(0,i0+1);if(i0<n)path.push([lerp(P2[i0][0],P2[i0+1][0],fr),lerp(P2[i0][1],P2[i0+1][1],fr)]);
  if(path.length>1){const g=x.createLinearGradient(0,Y-h/2,0,Y+h/2);g.addColorStop(0,rgba(col,.35));g.addColorStop(1,rgba(col,0));x.fillStyle=g;x.beginPath();x.moveTo(path[0][0],Y+h/2);path.forEach(p=>x.lineTo(p[0],p[1]));x.lineTo(path.at(-1)[0],Y+h/2);x.closePath();x.fill();
   x.strokeStyle=col;x.lineWidth=m*.55;x.lineJoin='round';x.lineCap='round';x.shadowColor=col;x.shadowBlur=m*2;x.beginPath();path.forEach((p,i)=>i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1]));x.stroke();x.shadowBlur=0;const lp=path.at(-1);x.fillStyle='#fff';x.beginPath();x.arc(lp[0],lp[1],m*.8,0,TAU);x.fill()}
  if(L.label)txt(L.label,X-w/2,Y-h/2-m*3.4,m*2,{w:600,al:'left',col:P.sub,ls:0});
  if(L.value!=null){const num=parseFloat(String(L.value).replace(/[^\d.]/g,''));const pre=String(L.value).match(/^[^\d]*/)[0],suf=String(L.value).match(/[^\d.\s\u202f]*$/)[0];txt(isNaN(num)?L.value:pre+fmt(num*e,{sep:L.sep})+suf,X+w/2,Y-h/2-m*3.4,m*3.6,{w:800,al:'right',col:P.fg})}},'pop')}

/* ---------- 13. icône seule (objet focal) ----------
   {kind:"icon", name:"cart", x, y, s:12, tile:"square"|"circle"|"glow"|"none", accent:true, float:true} */
function iconL(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.42),S=m*(L.s||12),fl=L.float?Math.sin(v.t*2.2)*m*.6:0;fx(L,v,X,Y,()=>icon(L.name||'user',X,Y+fl,S,{tile:L.tile||'square',accent:L.accent,col:L.col,bg:L.bg}),'pop')}

/* ---------- 14. image détourée (objet réel, cerveau, machine à sous, logo…) ----------
   {kind:"image", src:"img/objet.png", x, y, w:.4, glow:true, float:true, spin:0} */
async function image(L,lt){const v=life(lt,L);if(!v)return;const im=await load(L.src);if(!im)return;const X=W*(L.x??.5),Y=H*(L.y??.42),w=W*(L.w||.4),h=w*im.height/im.width,fl=L.float?Math.sin(v.t*2)*m*.7:0;
 fx(L,v,X,Y,()=>{if(L.glow){const g=x.createRadialGradient(X,Y,0,X,Y,w*.75);g.addColorStop(0,rgba(L.glowCol||'#ffffff',.28));g.addColorStop(1,rgba(L.glowCol||'#ffffff',0));x.fillStyle=g;x.fillRect(X-w,Y-w,w*2,w*2)}x.translate(X,Y+fl);if(L.spin)x.rotate(v.t*L.spin);if(L.round){x.beginPath();x.roundRect(-w/2,-h/2,w,h,m*(L.round===true?2:L.round));x.clip()}x.drawImage(im,-w/2,-h/2,w,h)},'pop')}

/* ---------- 15. boîte de prompt IA qui s'écrit ----------
   {kind:"prompt", text:"Monte cette vidéo dans mon style…", x, y, w:.8, cps:28, title:"Assistant IA"} */
function prompt(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.42),w=W*(L.w||(H>W?.86:.46)),S=m*(L.size||(H>W?3.3:2.5)),h=S*(L.lines||4)*1.5+m*7;
 fx(L,v,X,Y,()=>{shadow(3,.25);rr(X-w/2,Y-h/2,w,h,m*2);x.fillStyle=L.fill||'#ffffff';x.fill();x.shadowColor='transparent';x.lineWidth=Math.max(1,m*.15);x.strokeStyle='rgba(0,0,0,.12)';x.stroke();
  if(L.title){icon('sparkle',X-w/2+m*3.2,Y-h/2+m*3,m*2.4,{tile:'none',col:P.accent,lw:.12});txt(L.title,X-w/2+m*5.2,Y-h/2+m*3,S*.85,{w:600,al:'left',col:'#5b5e66',ls:0})}
  const n=Math.floor(Math.max(0,v.t-.3)*(L.cps||28)),s=String(L.text||'').slice(0,n);x.save();x.font=fnt(500,S);x.fillStyle='#1a1b1f';x.textAlign='left';x.textBaseline='top';const maxw=w-m*6;const words=s.split(' ');let line='',yy=Y-h/2+m*(L.title?6:3),last=[X-w/2+m*3,yy];
  words.forEach((wd,i)=>{const test=line?line+' '+wd:wd;if(x.measureText(test).width>maxw&&line){x.fillText(line,X-w/2+m*3,yy);yy+=S*1.45;line=wd}else line=test});x.fillText(line,X-w/2+m*3,yy);last=[X-w/2+m*3+x.measureText(line).width,yy];x.restore();
  if(Math.floor(v.t*2.2)%2==0||n<(L.text||'').length){x.fillStyle=P.blue;x.fillRect(last[0]+m*.3,last[1],m*.3,S*1.1)}
  const bx=X+w/2-m*3.4,by=Y+h/2-m*3.4;x.fillStyle=P.accent;rr(bx-m*1.8,by-m*1.8,m*3.6,m*3.6,m*1);x.fill();x.strokeStyle='#fff';x.lineWidth=m*.35;x.lineCap='round';x.beginPath();x.moveTo(bx,by+m*.9);x.lineTo(bx,by-m*.9);x.moveTo(bx-m*.8,by-.1*m);x.lineTo(bx,by-m*.9);x.lineTo(bx+m*.8,by-.1*m);x.stroke()},'rise')}

/* ---------- 16. avatars en orbite autour d'un objet (créateurs, plusieurs vidéos) ----------
   {kind:"orbit", imgs:[…], n:8, center:"BIG IDEAS" | centerImg, r:20, speed:.25} */
async function orbit(L,lt){const v=life(lt,L);if(!v)return;const imgs=await Promise.all((L.imgs||[]).map(load)),n=L.n||Math.max(imgs.length,8),X=W*(L.x??.5),Y=H*(L.y??.42),R=m*(L.r||20),S=m*(L.s||7),a=1-v.kout;
 x.save();x.globalAlpha*=a*.5*eo(rp(v.t,0,.5));x.strokeStyle=P.line;x.lineWidth=Math.max(1,m*.14);x.beginPath();x.arc(X,Y,R,0,TAU);x.stroke();x.restore();
 const cimg=L.centerImg?await load(L.centerImg):null;fx({in:'pop'},{kin:rp(v.t,0,.35),kout:v.kout},X,Y,()=>{shadow(3,.3);x.beginPath();x.arc(X,Y,R*.5,0,TAU);x.fillStyle='#fff';x.fill();x.shadowColor='transparent';if(cimg){x.save();x.clip();cover(cimg,X-R*.5,Y-R*.5,R,R,.35);x.restore()}else if(L.center)txt(L.center,X,Y,R*.15,{w:800,col:'#111'})});
 for(let i=0;i<n;i++){const kk=rp(v.t,.15+i*.06,.45+i*.06);if(kk<=0)continue;const ang=i/n*TAU+v.t*(L.speed??.25),px=X+Math.cos(ang)*R,py=Y+Math.sin(ang)*R,b=back(kk);x.save();x.globalAlpha*=a*cl(kk*3);x.translate(px,py);x.scale(b,b);shadow(1.6,.3);x.beginPath();x.arc(0,0,S/2,0,TAU);x.fillStyle=['#e3262d','#2f6bff','#f59e0b','#17b897','#7c3aed','#ec4899'][i%6];x.fill();x.shadowColor='transparent';
  const im=imgs.length?imgs[i%imgs.length]:null;if(im){x.save();x.clip();cover(im,-S/2,-S/2,S,S,.3);x.restore()}else{x.fillStyle='rgba(255,255,255,.9)';person(0,S*.06,S*.62,'rgba(255,255,255,.92)')}x.lineWidth=m*.3;x.strokeStyle='#fff';x.beginPath();x.arc(0,0,S/2,0,TAU);x.stroke();x.restore()}}

/* ---------- 17. pilule d'emphase ----------
   {kind:"pill", text:"Influenceur", x, y, size, col} */
function pill(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.5),S=m*(L.size||2.6);x.save();x.font=fnt(700,S);const tw=x.measureText(L.text||'').width;x.restore();
 fx(L,v,X,Y,()=>{const pw=tw+S*1.3,ph=S*1.65;shadow(1.6,.3);rr(X-pw/2,Y-ph/2,pw,ph,ph/2);x.fillStyle=L.col||P.accent;x.fill();x.shadowColor='transparent';txt(L.text,X,Y+S*.04,S,{w:700,col:L.ink||'#fff',ls:0})},'pop')}

/* ---------- 18. boîte de script (storytelling, contenu écrit) ----------
   {kind:"script", title:"Script du hook", lines:["Ligne *forte*", …] | bars:6, x, y, w} */
function script(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.42),w=W*(L.w||(H>W?.84:.42)),S=m*(L.size||(H>W?3.2:2.4)),rows=L.lines||Array.from({length:L.bars||6}),lh=S*2,h=rows.length*lh+m*(L.title?9:5);
 fx(L,v,X,Y,()=>{shadow(3.5,.35);rr(X-w/2,Y-h/2,w,h,m*2);x.fillStyle=DARK?'#141518':'#ffffff';x.fill();x.shadowColor='transparent';x.lineWidth=Math.max(1,m*.14);x.strokeStyle=DARK?'rgba(255,255,255,.14)':'rgba(0,0,0,.1)';x.stroke();
  let y0=Y-h/2+m*3;if(L.title){txt(L.title,X-w/2+m*3,y0+S*.3,S*1.05,{w:700,al:'left',col:P.fg,ls:0});x.fillStyle=P.accent;rr(X-w/2+m*3,y0+S*1.25,m*6,m*.35,m*.2);x.fill();y0+=m*6}
  rows.forEach((row,i)=>{const kk=rp(v.t,.25+i*(L.step??.22),.25+i*(L.step??.22)+.35);if(kk<=0)return;const e=eo(kk),yy=y0+i*lh+S*.5;
   if(typeof row=='string'){let cx=X-w/2+m*3;x.save();x.globalAlpha*=e;row.split(/(\*[^*]+\*)/).filter(Boolean).forEach(p=>{const hl=p.startsWith('*'),s=hl?p.slice(1,-1):p;x.font=fnt(hl?700:500,S);const tw=x.measureText(s).width;if(hl){x.fillStyle=rgba(P.accent,.22);rr(cx-m*.4,yy-S*.7,tw+m*.8,S*1.4,m*.5);x.fill()}x.fillStyle=hl?(DARK?mix(P.accent,'#ffffff',.35):P.accent):(DARK?'rgba(255,255,255,.82)':'#2a2b30');x.textBaseline='middle';x.textAlign='left';x.fillText(s,cx,yy);cx+=tw});x.restore()}
   else{const bw=(w-m*6)*(.45+.5*hash(i+3))*e;x.fillStyle=i==(L.hl??2)?P.accent:(DARK?'rgba(255,255,255,.16)':'rgba(0,0,0,.1)');rr(X-w/2+m*3,yy-S*.35,bw,S*.7,S*.35);x.fill()}})},'rise')}

/* ---------- 19. chronomètre ----------
   {kind:"clock", label:"15 minutes", x, y, r, dur} */
function clock(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.42),R=m*(L.r||8),k=inout(rp(v.t,.2,.2+(L.dur||1.4)));
 fx(L,v,X,Y,()=>{x.lineWidth=m*.7;x.strokeStyle=DARK?'rgba(255,255,255,.85)':'#1a1b1f';x.fillStyle=DARK?'#141518':'#ffffff';shadow(2,.25);x.beginPath();x.arc(X,Y,R,0,TAU);x.fill();x.shadowColor='transparent';x.stroke();
  x.beginPath();x.moveTo(X,Y-R);x.lineTo(X,Y-R-m*1.6);x.moveTo(X-m*1.4,Y-R-m*1.8);x.lineTo(X+m*1.4,Y-R-m*1.8);x.stroke();
  x.strokeStyle=L.col||P.blue;x.lineWidth=m*.9;x.beginPath();x.arc(X,Y,R*.78,-Math.PI/2,-Math.PI/2+TAU*k);x.stroke();
  const ang=-Math.PI/2+TAU*k;x.strokeStyle=DARK?'#fff':'#1a1b1f';x.lineWidth=m*.5;x.lineCap='round';x.beginPath();x.moveTo(X,Y);x.lineTo(X+Math.cos(ang)*R*.62,Y+Math.sin(ang)*R*.62);x.stroke();
  if(L.label)txt(L.label,X,Y+R+m*4,m*3.2,{w:600,col:P.fg,a:eo(rp(v.t,.3,.6))})},'pop')}

/* ---------- 20. grand mot plein écran sur l'A-roll ----------
   {kind:"word", text:"OFFRES", small:"comment tu présentes", y:.78, size:9} */
function wordL(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.8),S=m*(L.size||9);fx(L,v,X,Y,()=>{txt(L.text||'',X,Y,S,{w:900,col:L.accent?P.accent:'#fff',sh:true,ls:-S*.03});if(L.small)txt(L.small,X,Y+S*.72,S*.3,{w:600,col:'rgba(255,255,255,.9)',sh:true,ls:0})},'blur')}

/* ---------- sous-titre minimal (1 à 2 mots, entre l'animation et la personne) ---------- */
function sub(t,sc){const s=sc.sub??(C.motion&&C.motion.sub);if(s===false||!WORDS.length)return;const o=Object.assign({max:2,y:H>W?.655:.86,size:H>W?4.2:3},typeof s=='object'?s:{});
 const ws=WORDS.filter(w=>w[1]<sc.t1&&w[2]>sc.t0-.05);let cur=-1;for(let i=0;i<ws.length;i++)if(t>=ws[i][1]-.04)cur=i;if(cur<0)return;
 const g0=Math.floor(cur/o.max)*o.max,grp=ws.slice(g0,Math.min(ws.length,g0+o.max)).filter(w=>t>=w[1]-.04);if(!grp.length)return;const last=grp.at(-1);if(t>last[2]+.5&&cur==ws.length-1)return;
 const s2=grp.map(w=>w[0]).join(' '),S=m*o.size,X=W/2,Y=H*o.y,age=t-(grp[0][1]-.04),k=eo(cl(age/.12));
 const onA=(sc.aroll&&(sc.aroll=='full'||sc.aroll.mode=='full'))||!DARK&&o.pill!==false;
 x.save();x.globalAlpha*=k;x.font=fnt(800,S);const tw=x.measureText(s2).width;if(!DARK&&o.pill!==false){x.fillStyle='rgba(40,40,46,.55)';rr(X-tw/2-S*.3,Y-S*.62,tw+S*.6,S*1.24,S*.25);x.fill()}x.restore();
 txt(s2,X,Y+(1-k)*S*.2,S,{w:800,col:'#fff',sh:DARK||onA,a:k,ls:-S*.03})}


/* ---------- prix : ancien prix barré + prix de lancement ----------
   {kind:"price", label:"Prix de lancement", old:"12 000 F", now:"5 000", cur:"FCFA", x:.5, y:.62, size:1, at} */
function price(L,lt){const v=life(lt,L);if(!v)return;const X=W*(L.x??.5),Y=H*(L.y??.62),S=m*(L.size||1),t=v.t;
 fx(L,v,X,Y,()=>{
  if(L.label){const k=back(rp(t,0,.3));if(k>0){const s=S*2.5;x.save();x.font=fnt(800,s);const tw=x.measureText(L.label.toUpperCase()).width;x.restore();const pw=tw+s*1.4,ph=s*1.75,yy=Y-S*15.5;
   x.save();x.globalAlpha*=cl(k);x.translate(X,yy);x.scale(.7+.3*k,.7+.3*k);rr(-pw/2,-ph/2,pw,ph,ph/2);x.fillStyle=L.labelCol||P.accent;x.fill();txt(L.label.toUpperCase(),0,s*.05,s,{w:800,col:'#fff',ls:s*.08});x.restore()}}
  if(L.old){const k=eo(rp(t,.15,.45)),S2=S*5.4;x.save();x.globalAlpha*=cl(k)*(1-.35*rp(t,1.1,1.5));x.translate(X,Y-S*8.2+(1-k)*S*3);x.font=fnt(700,S2);const tw=x.measureText(L.old).width;
   txt(L.old,0,0,S2,{w:700,col:P.sub,ls:0});const st=eo(rp(t,.55,.85));if(st>0){x.strokeStyle=L.strike||P.accent;x.lineWidth=S*.75;x.lineCap='round';x.beginPath();x.moveTo(-tw/2-S*.8,S*.9);x.lineTo(-tw/2-S*.8+(tw+S*1.6)*st,-S*.9);x.stroke()}x.restore()}
  const k=back(rp(t,.95,1.35));if(k>0){const S3=S*(L.big||13),cs=S3*.36;x.save();x.font=fnt(800,S3);const nw=x.measureText(L.now).width;x.font=fnt(800,cs);const cw=x.measureText(L.cur||'').width;x.restore();const tot=nw+(L.cur?cw+S*1.6:0);
   x.save();x.translate(X,Y+S*3);x.scale(k,k);const g=x.createRadialGradient(0,0,0,0,0,tot*.8);g.addColorStop(0,rgba(L.glow||P.accent,.35));g.addColorStop(1,rgba(L.glow||P.accent,0));x.fillStyle=g;x.beginPath();x.arc(0,0,tot*.8,0,7);x.fill();
   txt(L.now,-tot/2+nw/2,0,S3,{w:800,col:L.col||P.fg,ls:-S3*.03});if(L.cur)txt(L.cur,tot/2-cw/2,S3*.22,cs,{w:800,col:L.curCol||P.accent,ls:0});x.restore()}
  if(L.note){const k=eo(rp(t,1.5,1.8));if(k>0){x.save();x.globalAlpha*=k;txt(L.note,X,Y+S*13,S*2.4,{w:600,col:P.sub,ls:0});x.restore()}}
 },'none')}


/* ---------- carrousel : N vidéos qui défilent, 3 visibles (celle du centre en grand) ----------
   {kind:"carousel", clips:["clips/a",…], step:.9, w:.46, gap:.36, y:.46, tilt:6} */
async function carousel(L,lt){const v=life(lt,L);if(!v)return;const cs=L.clips||[],n=cs.length;if(!n)return;
 const st=L.step||.9,tr=Math.min(L.tr||.38,st*.6),k=Math.floor(v.t/st),f=eo(cl((v.t-k*st-(st-tr))/tr)),ph=k+f;
 const X=W*(L.x??.5),Y=H*(L.y??.46),w=W*(L.w||.46),h=w*(L.ratio||1.78),gap=W*(L.gap||.36),r=m*2.4,a=1-v.kout,kin=eo(rp(v.t,0,.35));
 const its=[];for(let j=Math.floor(ph)-2;j<=Math.floor(ph)+2;j++){const d=j-ph;if(Math.abs(d)<1.6)its.push([j,d])}
 its.sort((p,q)=>Math.abs(q[1])-Math.abs(p[1]));
 for(const [j,d] of its){const i=((j%n)+n)%n,ad=Math.abs(d),im=await clipImg(cs[i],v.t),s=(1-.22*Math.min(1,ad))*(.86+.14*kin);
  x.save();x.globalAlpha*=a*kin*cl(1.6-ad);x.translate(X+d*gap,Y);x.rotate(d*(L.tilt??6)*Math.PI/180);x.scale(s,s);
  shadow(4,.45);rr(-w/2-m*.9,-h/2-m*.9,w+m*1.8,h+m*1.8,r+m*.9);x.fillStyle='#0a0a0b';x.fill();x.shadowColor='transparent';x.lineWidth=m*.18;x.strokeStyle='#3a3a40';x.stroke();
  x.save();rr(-w/2,-h/2,w,h,r);x.clip();if(im)cover(im,-w/2,-h/2,w,h,.35);if(ad>.25){x.fillStyle=`rgba(0,0,0,${.5*Math.min(1,ad)})`;x.fillRect(-w/2,-h/2,w,h)}x.restore();x.restore()}}

/* ---------- maquette d'appli : téléphone, écrans recréés, doigt qui montre où appuyer ----------
   {kind:"appli", x:.5, y:.5, w:.62, ratio:2.1, dp:360 (largeur de référence des écrans),
    ecrans:[{at:0, tr:"slide"|"up"|"fade"|"none", fond:"#fff", scroll:[[t,dy],…], els:[…]}, …],
    depuis: décalage (s) pour continuer la même maquette dans la scène suivante (avec in:"none"), avance: 1.1 (s d'anneau avant le tap),
    taps:[[t, x, y, "Appuie ici", "droite"|"gauche" (bulle à côté du doigt au lieu du dessus)]]  (x, y en dp sur l'écran ; anneau qui pulse avant, doigt + onde au moment t)}
   Éléments (coordonnées en dp, temps relatifs au début de l'écran, "at"/"anim":"fade"|"pop"|"rise") :
    rect {x,y,w,h,r,col,bord}, text {x,y,txt,s,w,col,al}, img {src,x,y,w,h,r}, icon {n,x,y,s,col},
    btn {x,y,w,h,txt,col,ink,s}, damier {x,y,w,h}, scan {photo,cut,x,y,w,h,a,b,col},
    fond {cut,x,y,w,h,seq:[[t,"img.jpg"|"#hex"],…]}, toast {txt,y,col} */
async function appli(L,lt){const v=life(lt,L);if(!v)return;const t=v.t+(L.depuis||0),AV=L.avance||1.1,X=W*(L.x??.5),Y=H*(L.y??.5),pw=W*(L.w||.62),ph=pw*(L.ratio||2.1),dp=L.dp||360,k=pw/dp,DPH=ph/k;
 const E=L.ecrans||[];let ci=0;for(let i=0;i<E.length;i++)if(t>=(E[i].at||0))ci=i;
 const imgs={};const need=[];E.forEach(e=>(e.els||[]).forEach(el=>{for(const f of ['src','photo','cut'])if(el[f])need.push(el[f]);(el.seq||[]).forEach(q=>{if(q[1][0]!='#')need.push(q[1])})}));
 await Promise.all([...new Set(need)].map(async s=>{imgs[s]=await load(s)}));
 const X0=X-pw/2,Y0=Y-ph/2,R=pw*.12;
 const drawScreen=(e,te)=>{x.fillStyle=e.fond||'#ffffff';x.fillRect(0,0,dp,DPH);
  let sy=0;const sc=e.scroll||[];for(let i=0;i<sc.length;i++){const a=sc[i],b=sc[i+1];if(te>=a[0]){sy=b&&te<b[0]?a[1]+(b[1]-a[1])*inout((te-a[0])/(b[0]-a[0])):a[1]}}
  for(const el of (e.els||[])){const at=el.at||0;if(te<at)continue;if(el.out!=null&&te>=el.out)continue;const ka=eo(cl((te-at)/.3));const an=el.anim||(at>0?'fade':'none');
   x.save();if(!el.fixe)x.translate(0,-sy);let a=1;if(an=='fade')a=ka;else if(an=='pop'){const b=back(cl((te-at)/.35)),cx=el.x+(el.w||0)/2,cy=el.y+(el.h||0)/2;x.translate(cx,cy);x.scale(.6+.4*b,.6+.4*b);x.translate(-cx,-cy);a=ka}else if(an=='rise'){x.translate(0,(1-ka)*DPH*.6)}
   x.globalAlpha*=a;const T=el.t;
   if(T=='rect'){x.beginPath();x.roundRect(el.x,el.y,el.w,el.h,el.r||0);if(el.ombre){x.shadowColor='rgba(0,0,0,.18)';x.shadowBlur=14;x.shadowOffsetY=-2}x.fillStyle=el.col||'#f2f2f4';x.fill();x.shadowColor='transparent';if(el.bord){x.lineWidth=1;x.strokeStyle=el.bord;x.stroke()}}
   else if(T=='text'){x.font=fnt(el.w||500,el.s||14);x.textAlign=el.al||'left';x.textBaseline='middle';x.fillStyle=el.col||'#111';x.letterSpacing='0px';(el.txt||'').split('\n').forEach((ln,i)=>x.fillText(ln,el.x,el.y+i*(el.s||14)*1.25))}
   else if(T=='img'){const im=imgs[el.src];x.save();x.beginPath();x.roundRect(el.x,el.y,el.w,el.h,el.r||0);x.clip();if(im)cover(im,el.x,el.y,el.w,el.h,el.fy??.5);else{x.fillStyle='#eee';x.fill()}x.restore()}
   else if(T=='icon'){icon(el.n,el.x,el.y,el.s||20,{tile:'none',col:el.col||'#111',lw:el.lw||.09})}
   else if(T=='btn'){x.beginPath();x.roundRect(el.x,el.y,el.w,el.h,el.r??el.h/2);x.shadowColor='rgba(60,40,200,.3)';x.shadowBlur=10;x.shadowOffsetY=3;x.fillStyle=el.col||'#4f32fb';x.fill();x.shadowColor='transparent';x.font=fnt(el.fw||500,el.s||15);x.textAlign='center';x.textBaseline='middle';x.fillStyle=el.ink||'#fff';x.letterSpacing='0px';x.fillText(el.txt||'',el.x+el.w/2,el.y+el.h/2+.5)}
   else if(T=='damier'){x.save();x.beginPath();x.roundRect(el.x,el.y,el.w,el.h,el.r||0);x.clip();const q=el.q||10;for(let yy=0;yy<el.h/q;yy++)for(let xx=0;xx<el.w/q;xx++){x.fillStyle=(xx+yy)%2?'#e6e6ea':'#ffffff';x.fillRect(el.x+xx*q,el.y+yy*q,q+.5,q+.5)}x.restore()}
   else if(T=='scan'){const p=inout(cl((te-(el.a??.3))/((el.b??1.2)-(el.a??.3)))),ly=el.y+el.h*p;x.save();x.beginPath();x.rect(el.x,el.y,el.w,el.h);x.clip();
    if(imgs[el.cut]){x.save();x.shadowColor='rgba(0,0,0,.22)';x.shadowBlur=8;x.shadowOffsetY=3;cover(imgs[el.cut],el.x,el.y,el.w,el.h,.5);x.restore()}
    if(p<1&&imgs[el.photo]){x.save();x.beginPath();x.rect(el.x,ly,el.w,el.h);x.clip();cover(imgs[el.photo],el.x,el.y,el.w,el.h,.5);x.restore()}
    if(p>0&&p<1){x.shadowColor=el.col||'#4f32fb';x.shadowBlur=10;x.fillStyle=el.col||'#4f32fb';x.fillRect(el.x,ly-1.5,el.w,3)}x.restore()}
   else if(T=='fond'){const F=(el.seq||[]).filter(q=>te>=q[0]),cu=F.at(-1),pv=F.at(-2),kk=cu?eo(cl((te-cu[0])/.38)):0;
    const paint=q=>{if(!q)return;if(q[1][0]=='#'){x.fillStyle=q[1];x.fillRect(el.x,el.y,el.w,el.h)}else if(imgs[q[1]])cover(imgs[q[1]],el.x,el.y,el.w,el.h,.5)};
    x.save();x.beginPath();x.rect(el.x,el.y,el.w,el.h);x.clip();paint(pv);if(cu){x.save();x.beginPath();x.arc(el.x+el.w/2,el.y+el.h/2,Math.hypot(el.w,el.h)*.55*kk,0,TAU);x.clip();paint(cu);x.restore()}
    if(imgs[el.cut]){const b=cu?1+.04*Math.sin(Math.PI*kk):1,cx=el.x+el.w/2,cy=el.y+el.h/2;x.translate(cx,cy);x.scale(b,b);x.translate(-cx,-cy);x.shadowColor='rgba(0,0,0,.25)';x.shadowBlur=8;x.shadowOffsetY=3;cover(imgs[el.cut],el.x,el.y,el.w,el.h,.5)}x.restore()}
   else if(T=='toast'){const S=el.s||14;x.font=fnt(600,S);const tw=x.measureText(el.txt||'').width+S*2.6,th=S*2.6,ty=el.y||DPH*.8;x.beginPath();x.roundRect(dp/2-tw/2,ty-th/2,tw,th,th/2);x.fillStyle=el.col||'#16a34a';x.shadowColor='rgba(0,0,0,.25)';x.shadowBlur=10;x.fill();x.shadowColor='transparent';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#fff';x.fillText(el.txt||'',dp/2,ty+.5)}
   x.restore()}
  // barre d'état
  x.save();x.font=fnt(600,13);x.textAlign='left';x.textBaseline='middle';x.fillStyle=e.barre||'#111';x.fillText('9:41',22,16);x.fillRect(dp-48,12,18,9);x.fillRect(dp-26,11,4,11);x.fillRect(dp-20,9,4,13);x.restore()};
 // téléphone
 fx(L,v,X,Y,()=>{
  x.save();shadow(6,.35);x.beginPath();x.roundRect(X0-pw*.035,Y0-pw*.035,pw*1.07,ph+pw*.07,R+pw*.035);x.fillStyle='#0b0b0d';x.fill();x.shadowColor='transparent';x.lineWidth=m*.2;x.strokeStyle='#3a3a40';x.stroke();
  x.beginPath();x.roundRect(X0,Y0,pw,ph,R);x.clip();x.translate(X0,Y0);x.scale(k,k);
  const cur=E[ci],te=t-(cur.at||0),tr=cur.tr||'slide',dur=.38,pe=ci>0&&tr!='none'?eo(cl(te/dur)):1;
  if(pe<1){const pr=E[ci-1],tp=t-(pr.at||0);x.save();if(tr=='slide')x.translate(-dp*.3*pe,0);x.globalAlpha*=tr=='fade'?1-pe:1;drawScreen(pr,tp);if(tr!='fade'){x.fillStyle=`rgba(0,0,0,${.25*pe})`;x.fillRect(0,0,dp,DPH)}x.restore()}
  x.save();if(tr=='slide')x.translate(dp*(1-pe),0);else if(tr=='up')x.translate(0,DPH*(1-pe));if(tr=='fade')x.globalAlpha*=pe;if(pe<1&&tr!='fade'){x.shadowColor='rgba(0,0,0,.3)';x.shadowBlur=20}drawScreen(cur,te);x.restore();
  // doigt : anneau qui pulse avant le tap, appui, onde
  for(const tp of (L.taps||[])){const [tt,tx,ty,lab]=tp,d=t-tt;if(d<-AV||d>.55)continue;x.save();
   if(d<0){const a=eo(cl((d+AV)/.25));for(let r=0;r<2;r++){const ph_=((t*1.6+r*.5)%1);x.beginPath();x.arc(tx,ty,14+ph_*22,0,TAU);x.lineWidth=3;x.strokeStyle=rgba('#4f32fb',a*(1-ph_)*.9);x.stroke()}
    x.beginPath();x.arc(tx,ty,13,0,TAU);x.fillStyle=rgba('#ffffff',.55*a);x.fill();x.lineWidth=2.5;x.strokeStyle=rgba('#4f32fb',a);x.stroke()}
   else{const pr=eo(cl(d/.45));x.beginPath();x.arc(tx,ty,13*(1-.25*Math.sin(Math.PI*cl(d/.2))),0,TAU);x.fillStyle=rgba('#4f32fb',.55*(1-pr));x.fill();x.beginPath();x.arc(tx,ty,13+pr*34,0,TAU);x.lineWidth=3;x.strokeStyle=rgba('#4f32fb',.8*(1-pr));x.stroke()}
   if(lab&&d<.3){const a=eo(cl((d+AV)/.3))*(1-cl((d-.1)/.2));x.font=fnt(800,16);const tw=x.measureText(lab).width+24,cote=tp[4],bx=cote=='droite'?tx+30:cote=='gauche'?tx-30-tw:Math.min(dp-tw-6,Math.max(6,tx-tw/2)),by=cote?ty:ty<90?ty+52:ty-52;x.globalAlpha*=a;x.beginPath();x.roundRect(bx,by-16,tw,32,16);x.fillStyle='#111114';x.fill();x.textAlign='center';x.textBaseline='middle';x.fillStyle='#fff';x.fillText(lab,bx+tw/2,by+.5)}
   x.restore()}
  x.restore()},'rise')}

/* ---------- détourage : photo -> fond retiré (damier) -> nouveaux fonds (démo d'appli photo, e-commerce) ----------
   {kind:"detour", photo:"img/photo.jpg", cut:"img/cut.png" (même cadrage, fond transparent : rembg / perso.py),
    x:.5, y:.45, w:.8, ratio:1, scan:[.6,1.6] (le trait qui retire le fond, en s depuis at),
    fonds:[[2.2,"img/blanc.jpg","Blanc"],[3,"#fde2e8","Pastel"],…], avant:"Avant", apres:"Après", col:"#4f32fb"} */
async function detour(L,lt){const v=life(lt,L);if(!v)return;const t=v.t,X=W*(L.x??.5),Y=H*(L.y??.45),w=W*(L.w||.8),h=w*(L.ratio||1),X0=X-w/2,Y0=Y-h/2,r=m*(L.r??3),col=L.col||P.accent;
 const [ph,cu]=await Promise.all([load(L.photo),load(L.cut)]);const sc0=(L.scan||[.6,1.6])[0],sc1=(L.scan||[.6,1.6])[1],p=cl((t-sc0)/(sc1-sc0)),pe=inout(p);
 const F=(L.fonds||[]).filter(f=>t>=f[0]);const cur=F.at(-1),prv=F.at(-2),k=cur?eo(cl((t-cur[0])/.38)):0;
 const imgs=await Promise.all([cur,prv].map(f=>f&&f[1][0]!='#'?load(f[1]):null));
 const fond=(f,im)=>{if(!f){const q=m*2.6;for(let yy=0;yy<h/q;yy++)for(let xx=0;xx<w/q;xx++){x.fillStyle=(xx+yy)%2?'#e9e9ec':'#ffffff';x.fillRect(X0+xx*q,Y0+yy*q,q+1,q+1)}return}
  if(f[1][0]=='#'){x.fillStyle=f[1];x.fillRect(X0,Y0,w,h)}else if(im)cover(im,X0,Y0,w,h,.5)};
 fx(L,v,X,Y,()=>{
  x.save();shadow(5,.28);rr(X0,Y0,w,h,r);x.fillStyle='#fff';x.fill();x.shadowColor='transparent';rr(X0,Y0,w,h,r);x.clip();
  // fond : précédent puis nouveau qui s'ouvre en cercle depuis le centre
  fond(prv||(cur?null:null),imgs[1]);if(cur){x.save();x.beginPath();x.arc(X,Y,Math.hypot(w,h)*.55*k,0,TAU);x.clip();fond(cur,imgs[0]);x.restore()}
  // produit détouré (petit rebond à chaque nouveau fond)
  if(cu){const b=cur?1+.05*Math.sin(Math.PI*k):1;x.save();x.translate(X,Y);x.scale(b,b);x.shadowColor='rgba(0,0,0,.28)';x.shadowBlur=m*3;x.shadowOffsetY=m*1.2;cover(cu,-w/2,-h/2,w,h,.5);x.restore()}
  // photo d'origine sous le trait (le trait descend et retire le fond)
  if(p<1&&ph){const ly=Y0+h*pe;x.save();x.beginPath();x.rect(X0,ly,w,h);x.clip();cover(ph,X0,Y0,w,h,.5);x.restore();
   if(p>0){x.save();x.shadowColor=col;x.shadowBlur=m*3;x.fillStyle=col;x.fillRect(X0,ly-m*.35,w,m*.7);x.restore();
    for(let i=0;i<14;i++){const hx=hash(i+Math.floor(t*12)*7),hy=hash(i*3+1);x.beginPath();x.arc(X0+hx*w,ly-m*(.5+hy*2.5),m*(.25+hy*.35),0,TAU);x.fillStyle=rgba('#ffffff',.9);x.fill()}}}
  x.restore();
  // étiquettes Avant / Après, puis nom du fond
  const tag=(s,a,c,ink)=>{if(!s||a<=0)return;const S=m*3;x.save();x.globalAlpha*=a;x.font=fnt(800,S);const tw=x.measureText(s).width;rr(X0+m*2.4,Y0+m*2.4,tw+S*1.2,S*1.9,S*.95);x.fillStyle=c;x.fill();x.restore();txt(s,X0+m*2.4+(tw+S*1.2)/2,Y0+m*2.4+S*.95,S,{w:800,col:ink,a})};
  if(p<=0)tag(L.avant===undefined?'Avant':L.avant,1,'rgba(20,20,24,.78)','#fff');else if(!cur)tag(L.apres===undefined?'Après':L.apres,eo(cl((t-sc1)/.25)),col,'#fff');
  if(cur&&cur[2]){const S=m*3.4,a=k*(1-cl((t-cur[0]-1.6)/.3));if(a>0){x.save();x.globalAlpha*=a;x.font=fnt(800,S);const tw=x.measureText(cur[2]).width,pw=tw+S*1.4,py=Y0+h-m*3-S;rr(X-pw/2,py-S*.95+(1-k)*m*2,pw,S*1.9,S*.95);x.fillStyle='rgba(255,255,255,.92)';x.fill();x.restore();txt(cur[2],X,py+(1-k)*m*2,S,{w:800,col:'#141416',a})}}
 },'pop')}

/* ---------- personnage détouré qui bouge (images de scripts/perso.py) ----------
   {kind:"perso", clip:"perso/montre", x:.5, y:1.02, h:.6, in:"rise",
    poses:[[t,"perso/assise",{x,y,h}],…],          // change de pose (petit rebond à chaque changement)
    gestes:[[t,"saut"],[t,"punch",.08],[t,"penche",-1],[t,"tremble"],[t,"zoom",1.18],[t,"glisse",.3],[t,"flip"]],
    vivant:true (respiration + balancement), ombre:true, disque:{col:"#ffffff",r:.36} (cercle derrière le buste)}
   y = bas du personnage (1 = bas de l'écran ; >1 le coupe sous le cadre), h = sa hauteur en fraction de l'écran. */
const PMETA={};
async function pmeta(d){if(PMETA[d]!==undefined)return PMETA[d];PMETA[d]=null;try{const r=await fetch('/'+d.replace(/\/$/,'')+'/clip.json');if(r.ok)PMETA[d]=await r.json()}catch(e){}return PMETA[d]}
const GD={saut:.42,punch:.3,penche:.6,tremble:.4,flip:.32,zoom:.4,glisse:.45};
async function perso(L,lt){const v=life(lt,L);if(!v)return;const t=v.t;
 let cur={clip:L.clip,x:L.x??.5,y:L.y??1.02,h:L.h||.6,t0:0},prev=null;
 for(const p of (L.poses||[])){if(t>=p[0]){prev=cur;cur=Object.assign({},cur,{clip:p[1],t0:p[0]},p[2]||{})}}
 const meta=await pmeta(cur.clip)||{n:1,w:1,h:2};const n=meta.n||1,tl=t-cur.t0;
 let i=Math.floor(tl*30*(L.speed||1));if(n>1){const per=2*n-2;i%=per;if(i>=n)i=per-i}
 const im=await load(`${cur.clip.replace(/\/$/,'')}/${pad(i+1)}.${meta.ext||'webp'}`);if(!im)return;
 // position de base (avec glisse), zoom et sens persistants
 let X=W*cur.x,zoom=1,flip=L.flip?-1:1,dx=0,dy=0,rot=0,sx=1,sy=1;
 for(const g of (L.gestes||[])){const ts=g[0],ty=g[1],d=GD[ty]||.4,p=cl((t-ts)/d);if(t<ts)continue;
  if(ty=='glisse'){const nx=W*g[2];X=X+(nx-X)*eo(p);if(p<1)rot+=Math.sin(p*Math.PI)*(nx>X?3:-3)*Math.PI/180;continue}
  if(ty=='zoom'){zoom=zoom+((g[2]||1.15)-zoom)*eo(p);continue}
  if(ty=='flip'){const was=flip;flip=-flip;if(p<1)sx*=Math.abs(Math.cos(p*Math.PI))*(p<.5?was/flip:1)+.02;continue}
  if(p>=1)continue;const sn=Math.sin(p*Math.PI);
  if(ty=='saut'){dy-=sn*m*(g[2]||5);const q=Math.sin(p*Math.PI*2)*.06;sy*=1+q;sx*=1-q*.6}
  else if(ty=='punch'){const k=1+sn*(g[2]||.07);sx*=k;sy*=k}
  else if(ty=='penche'){rot+=(g[2]||1)*5*sn*Math.PI/180}
  else if(ty=='tremble'){const w=Math.sin(p*Math.PI*10)*(1-p);dx+=w*m*1.6;rot+=w*1.6*Math.PI/180}}
 // changement de pose : rebond
 if(cur.t0>0&&tl<.32){const p=tl/.32;const s=.84+.16*back(p);sx*=s;sy*=s}
 // vivant : respiration + léger balancement
 if(L.vivant!==false){sy*=1+.011*Math.sin(t*2.4);rot+=.7*Math.sin(t*1.25)*Math.PI/180}
 // entrée / sortie
 const e=eo(v.kin),b=back(v.kin),md=L.in||'rise';let a=1-v.kout;
 if(md=='rise')dy+=(1-e)*H*.3;else if(md=='pop'){const s=.2+.8*b;sx*=s;sy*=s}else if(md=='left')dx-=(1-e)*W*.7;else if(md=='right')dx+=(1-e)*W*.7;
 else if(md=='drop'){dy-=(1-e)*H*.45;if(v.kin>=1&&t-(L.din??.32)<.25){const q=Math.sin(cl((t-(L.din??.32))/.25)*Math.PI)*.07;sy*=1-q;sx*=1+q*.7}}
 else if(md=='fade')a*=e;
 if(v.kout>0){const s=1-.5*eo(v.kout);sx*=s;sy*=s}
 const Y=H*cur.y,hh=H*cur.h*zoom,ww=hh*(meta.w||1)/(meta.h||2);
 x.save();x.globalAlpha*=a;
 if(L.disque){const D=L.disque,R=W*(D.r||.36)*zoom*(.3+.7*b),cy=Y-hh*(D.y??.62);x.beginPath();x.arc(X+dx*.5,cy+dy*.3,R,0,TAU);x.fillStyle=D.col||'#ffffff';x.shadowColor='rgba(0,0,0,.08)';x.shadowBlur=m*4;x.fill();x.shadowColor='transparent'}
 if(L.ombre!==false&&meta.pieds){const g=x.createRadialGradient(X,Y,0,X,Y,ww*.42);g.addColorStop(0,'rgba(0,0,0,.22)');g.addColorStop(1,'rgba(0,0,0,0)');x.save();x.translate(X,Y);x.scale(1,.12);x.translate(-X,-Y);x.fillStyle=g;x.fillRect(X-ww,Y-ww,ww*2,ww*2);x.restore()}
 x.translate(X+dx,Y+dy);x.rotate(rot);x.scale(sx*flip,sy);
 if(L.ombre!==false){x.shadowColor=DARK?'rgba(0,0,0,.55)':'rgba(40,30,20,.28)';x.shadowBlur=m*3;x.shadowOffsetY=m*1}
 x.drawImage(im,-ww/2,-hh,ww,hh);x.restore()}

const KIND={price,carousel,perso,detour,appli,title,typeline,badges,donut,funnel,crowd,flow,card,grid,callout,counter,chart,icon:iconL,image,prompt,orbit,pill,script,clock,word:wordL};

/* ---------- caméra : [[t, zoom, cx, cy], …] (cx, cy = point mis au centre) ---------- */
function camAt(sc,lt){const K=sc.cam;if(!K||!K.length){const p=sc.push??(DYN()?.03:0);return [1+p*inout(rp(lt,0,sc.t1-sc.t0)),.5,.5]}if(lt<=K[0][0])return [K[0][1],K[0][2]??.5,K[0][3]??.5];for(let i=0;i<K.length-1;i++){const [a,za,xa=.5,ya=.5]=K[i],[b,zb,xb=.5,yb=.5]=K[i+1];if(lt<b){const k=inout(rp(lt,a,b));return [lerp(za,zb,k),lerp(xa,xb,k),lerp(ya,yb,k)]}}const L2=K.at(-1);return [L2[1],L2[2]??.5,L2[3]??.5]}

async function drawScene(t,lt,sc){const A=typeof sc.aroll=='string'?{mode:sc.aroll}:(sc.aroll||{});const full=A.mode=='full'||A.mode=='right'||faceFirst(sc,lt);palette(sc,full);SC.t=t;SC.sc=sc;const [z,cx,cy]=camAt(sc,lt);const cam=()=>{x.translate(W/2,H/2);x.scale(z,z);x.translate(-W*cx,-H*cy)};
 if(full)await aroll(t,sc);else drawBg(sc,cam);
 x.save();cam();
 if(sc.title)await title(Object.assign({at:0},typeof sc.title=='string'?{main:sc.title}:sc.title),lt);
 for(const L of (sc.layers||[]))await (KIND[L.kind]||(()=>{}))(L,lt);
 x.restore();
 if(!full)await aroll(t,sc);
 sub(t,sc)}

/* ---------- transitions : tin (entrée) en recouvrant la scène précédente ----------
   zoomblur | whip | wipeup | slideup | dip | pop | flash | cut */
let OFF=null;
async function offscreen(fn){if(!OFF){OFF=document.createElement('canvas');OFF.width=W;OFF.height=H}const main=x,q=OFF.getContext('2d');q.setTransform(1,0,0,1,0,0);q.filter='none';q.globalAlpha=1;q.clearRect(0,0,W,H);x=q;try{await fn()}finally{x=main}return OFF}
/* rythme par défaut : chaque scène entre par une transition et la caméra n'est jamais figée */
const DYN=()=>C.dynamique!==false;
const PUNCH=.95;const punchZ=(lt,dur,z)=>DYN()&&dur>=1.15&&!z?(Math.floor(lt/PUNCH)%2?1.08:1):(z||1);
function autoTin(sc){if(sc.tin)return sc.tin;if(!DYN())return null;const i=C.scenes.indexOf(sc);if(i<=0)return null;const p=C.scenes[i-1];
 const A=a=>typeof a=='string'?a:(a&&a.mode)||'';const pf=A(p.aroll)=='full'||A(p.aroll)=='right'||p.type=='face',cf=A(sc.aroll)=='full'||A(sc.aroll)=='right'||sc.type=='face';
 if(pf&&!cf)return 'zoomblur';if(!pf&&cf)return 'dip';return ['zoomblur','slideup','pop','whip'][i%4]}
/* dessine la scène sc avec sa transition d'entrée (tin) par-dessus la scène précédente */
async function withTransition(t,lt,sc,tin,draw){const D=sc.tinD||(tin=='wipeup'?.5:tin=='dip'?.3:.3),k=tin&&tin!='cut'?rp(lt,0,D):1;
 if(k>=1){await draw();return}
 const idx=C.scenes.indexOf(sc),prev=C.scenes[idx-1],e=inout(k);
 const cur=await offscreen(draw);let pcv=null;
 if(prev&&['zoomblur','whip','wipeup','slideup','pop','fade'].includes(tin)){if(!withTransition.P){withTransition.P=document.createElement('canvas');withTransition.P.width=W;withTransition.P.height=H}
  const main=x;x=withTransition.P.getContext('2d');x.setTransform(1,0,0,1,0,0);x.filter='none';x.globalAlpha=1;x.clearRect(0,0,W,H);const plt=t-prev.t0;try{if(prev.type=='motion')await sceneMotion(t,plt,prev,true);else await (RUN[prev.type]||(typeof sceneFace=='function'?sceneFace:async()=>{}))(t,plt,prev)}finally{x=main}pcv=withTransition.P}
 x.fillStyle='#000';x.fillRect(0,0,W,H);
 const put=(cv,s,dx,dy,bl,a)=>{if(!cv||a<=0)return;x.save();x.globalAlpha=a;x.translate(W/2+dx,H/2+dy);x.scale(s,s);x.translate(-W/2,-H/2);if(bl>.3)x.filter=`blur(${bl.toFixed(1)}px)`;x.drawImage(cv,0,0);x.restore()};
 if(tin=='zoomblur'){put(pcv,1+.3*e,0,0,e*m*2.4,1);put(cur,1.25-.25*e,0,0,(1-e)*m*2.4,cl(k*2.2))}
 else if(tin=='whip'){put(pcv,1,-W*e,0,e*m*3,1);put(cur,1,W*(1-e),0,(1-e)*m*3,1)}
 else if(tin=='slideup'){put(pcv,1,0,-H*.25*e,e*m*2,1-e);put(cur,1,0,H*.35*(1-e),(1-e)*m*2.4,cl(k*1.8))}
 else if(tin=='wipeup'){put(pcv,1-.04*e,0,-H*.06*e,e*m*.8,1);const top=H*(1-eo(k));x.save();x.beginPath();x.rect(0,top,W,H-top);x.clip();x.drawImage(cur,0,0);x.restore();x.save();const g=x.createLinearGradient(0,top-m*4,0,top);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.25)');x.fillStyle=g;x.fillRect(0,top-m*4,W,m*4);x.restore()}
 else if(tin=='pop'||tin=='fade'){put(pcv,1,0,0,0,1);put(cur,tin=='pop'?.94+.06*back(k):1,0,0,(1-e)*m*(tin=='pop'?1.2:0),eo(k))}
 else if(tin=='dip'){put(cur,1,0,0,0,eo(k))}
 else if(tin=='flash'){put(cur,1,0,0,0,1);x.fillStyle=`rgba(255,255,255,${1-eo(k)})`;x.fillRect(0,0,W,H)}
 else put(cur,1,0,0,0,1)}
async function sceneMotion(t,lt,sc,inner){m=Math.min(W,H)/100;const tin=inner?null:autoTin(sc);
 await withTransition(t,lt,sc,tin,()=>drawScene(t,lt,sc));
 const D2=sc.toutD||.25,o=(!inner&&sc.tout)?rp(lt,sc.t1-sc.t0-D2,sc.t1-sc.t0):0;if(o>0){if(sc.tout=='dip'){x.fillStyle=`rgba(0,0,0,${eo(o)})`;x.fillRect(0,0,W,H)}if(sc.tout=='flash'){x.fillStyle=`rgba(255,255,255,${o})`;x.fillRect(0,0,W,H)}}}
/* pour les autres scènes du moteur (face, short, premium…) : transition + léger zoom continu */
async function dynamic(t,lt,sc,run){m=Math.min(W,H)/100;const tin=autoTin(sc),dur=sc.t1-sc.t0,push=sc.push??(DYN()?.035:0);
 const draw=async()=>{x.save();if(push){const z=(1+push*inout(rp(lt,0,dur)))*(sc.punch!==false&&!sc.z?punchZ(lt,dur):1);x.translate(W/2,H*.42);x.scale(z,z);x.translate(-W/2,-H*.42)}await run();x.restore()};
 await withTransition(t,lt,sc,tin,draw)}
RUN.motion=sceneMotion;
window.MOTION={KIND,ICON:Object.keys(ICON),dynamic};
})();
