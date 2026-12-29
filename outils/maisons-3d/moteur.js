// Moteur temps réel : couleur x lumière déjà calculée + reflets (une sonde par pièce, corrigée aux dimensions de la pièce)
import * as THREE from 'three';
const lin=h=>new THREE.Color('#'+h);
async function octets(u,total,f){const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);if(!f||!r.body)return r.arrayBuffer();const L=[],R=r.body.getReader();let n=0;for(;;){const {done,value}=await R.read();if(done)break;L.push(value);n+=value.length;f(Math.min(1,n/total))}const o=new Uint8Array(n);n=0;for(const x of L){o.set(x,n);n+=x.length}return o.buffer}
async function deplier(b){const s=atob(JSON.parse(new TextDecoder().decode(b))[0]),o=new Uint8Array(s.length);for(let i=0;i<s.length;i++)o[i]=s.charCodeAt(i);return new Response(new Blob([o]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}
export async function charger(base,tex,opt={}){
  const S=await (await fetch(base+'scene.json')).json(), buf=S.compact?await deplier(await octets(base+'geo.json',S.taille,opt.progres)):await octets(base+'geo.bin',S.taille,opt.progres), TL=new THREE.TextureLoader(), aniso=opt.aniso||8;
  const img=(u,srgb)=>new Promise((r,x)=>TL.load(u,t=>{t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;r(t)},0,x));
  const T={}; const ext=opt.ext||'png';
  await Promise.all([...new Set(S.groupes.map(g=>S.mat[g.m].t).filter(Boolean))].map(async k=>{const t=await img(tex+k+'.'+ext,true);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=aniso;T[k]=t}));
  const LM={}; await Promise.all(['A','B'].map(async a=>{const t=await img(base+'lm'+a+'.'+ext,false);t.flipY=true;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;LM[a]=t}));
  const ciel=await img(tex+'ciel.jpg',true); const scene=new THREE.Scene();
  const dome=new THREE.Mesh(new THREE.SphereGeometry(150,48,24),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{t:{value:ciel}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform sampler2D t;varying vec3 d;void main(){vec3 n=normalize(d);float a=atan(n.y,n.x)/6.2831853;a=a<0.?a+1.:a;gl_FragColor=vec4(textureLod(t,vec2(a,.5+asin(n.z)/3.14159265),0.).rgb*1.15,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'})); dome.renderOrder=-10; dome.frustumCulled=false; scene.add(dome);
  const VS=`varying vec2 vT,vL;varying vec3 vP,vN,vC;attribute vec2 lm;attribute vec3 col;void main(){vT=uv;vL=lm;vC=col;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
  const FS=`uniform vec3 c;uniform float lmax,rug,spec;varying vec2 vT,vL;varying vec3 vP,vN,vC;
#ifdef TEX
uniform sampler2D map;uniform float ech;
#endif
#ifdef LMAP
uniform sampler2D lmap;uniform float jour;
#endif
#ifdef REFL
uniform samplerCube env;uniform vec3 b0,b1,pc;uniform float parallaxe,niv;
vec3 ref(vec3 r,float lod){vec3 d=r;if(parallaxe>.5){vec3 p=clamp(vP,b0+.02,b1-.02);vec3 t=max((b1-p)/r,(b0-p)/r);float m=min(min(t.x,t.y),t.z);d=p+r*m-pc;}return textureLod(env,d,lod).rgb;}
#endif
void main(){vec3 a=c;
#ifdef TEX
a*=texture2D(map,vT/ech).rgb;
#endif
vec3 L=vec3(1.);
#ifdef LMAP
L=texture2D(lmap,vL).rgb;L*=L*lmax;L=mix(L,max(L,vec3(.62,.6,.56)),jour);
#endif
#ifdef VEG
L=vC*2.;
#endif
vec3 o=a*L;float al=1.;
#ifdef LUM
o=a*3.;
#endif
#ifdef LAMPE
o*=1.9;
#endif
#ifdef REFL
vec3 V=normalize(vP-cameraPosition),n=normalize(vN);if(dot(n,V)>0.)n=-n;vec3 r=reflect(V,n);float f=.034+.966*pow(1.-clamp(dot(-V,n),0.,1.),5.);float lod=niv*sqrt(rug)*.62;
#ifdef METAL
o=a*ref(r,rug<.05?0.:lod);
#elif defined(VERRE)
o=ref(r,0.);al=min(1.,f*1.5+.012);
#else
f=mix(f,.034,rug*.6)*spec;o=mix(o,ref(r,lod),clamp(f,0.,1.));
#endif
#endif
gl_FragColor=vec4(o,al);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
  const jour={value:0}, blanc=new THREE.CubeTexture(), obj={}, mats={}, attente=[];
  for(const g of S.groupes){
    const d=S.mat[g.m], k=g.m+g.at+g.p, geo=new THREE.BufferGeometry(), A=(C,o,n,s,z)=>new THREE.BufferAttribute(new C(buf,o,n*s),s,z);
    const deq=(o,q,n)=>{const e=new Uint16Array(buf,o,g.nv*n),f=new Float32Array(g.nv*n);for(let i=0;i<f.length;i++)f[i]=q[i%n]+e[i]/65535*q[n+i%n];return new THREE.BufferAttribute(f,n)};
    geo.setAttribute('position',S.compact?deq(g.pos,g.posq,3):A(Float32Array,g.pos,g.nv,3)); geo.setAttribute('normal',new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Int8Array(buf,g.nor,g.nv*4),4),3,0,true)); geo.setAttribute('uv',S.compact?deq(g.uv,g.uvq,2):A(Float32Array,g.uv,g.nv,2));
    if(g.lm!==undefined) geo.setAttribute('lm',A(Uint16Array,g.lm,g.nv,2,true)); if(g.col!==undefined) geo.setAttribute('col',new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Uint8Array(buf,g.col,g.nv*4),4),3,0,true));
    geo.setIndex(new THREE.BufferAttribute(new (S.compact&&g.nv<65536?Uint16Array:Uint32Array)(buf,g.idx,g.ni),1));
    if(!mats[k]){const D={},u={c:{value:lin(d.c)},lmax:{value:S.lmax},rug:{value:d.r},spec:{value:Math.min(1,d.s*1.7)}}; if(d.t){D.TEX=1;u.map={value:T[d.t]};u.ech={value:d.k}} if('AB'.includes(g.at)){D.LMAP=1;u.lmap={value:LM[g.at]};u.jour=jour} if(d.g==='veg')D.VEG=1; if(d.g==='lum')D.LUM=1; if(d.g==='lampe')D.LAMPE=1; if(d.g==='metal')D.METAL=1; if(d.g==='verre')D.VERRE=1;
      const m=mats[k]=new THREE.ShaderMaterial({uniforms:u,defines:D,vertexShader:VS,fragmentShader:FS,side:THREE.DoubleSide,transparent:d.g==='verre',depthWrite:d.g!=='verre'}); if(d.s>.1||d.g==='metal'||d.g==='verre') attente.push([m,g.p]);}
    const me=new THREE.Mesh(geo,mats[k]); me.matrixAutoUpdate=true; (obj[g.o]=obj[g.o]||new THREE.Group()).add(me); me.userData.verre=d.g==='verre'; me.userData.miroir=g.m==='miroir';
  }
  for(const k in obj){obj[k].name=k; scene.add(obj[k]);}
  // le plan d'origine
  let plan=null; if(opt.plan){const t=await img(opt.plan,true);t.anisotropy=8;const q=S.plan,geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(q.flat(),3));geo.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,1,0,1,1,0,1],2));geo.setIndex([0,1,2,0,2,3]);plan=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({map:t,transparent:true,toneMapped:false,side:THREE.DoubleSide}));plan.renderOrder=5;plan.visible=false;scene.add(plan);}
  function refleter(renderer,taille=256){ // photographie chaque pièce pour ses reflets
    const tm=renderer.toneMapping,cs=renderer.outputColorSpace; renderer.toneMapping=THREE.NoToneMapping; const verres=[]; scene.traverse(o=>{if(o.userData.verre)verres.push(o)}); verres.forEach(o=>o.visible=false);
    const prise=(p)=>{const rt=new THREE.WebGLCubeRenderTarget(taille,{type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter}),c=new THREE.CubeCamera(.05,300,rt);c.position.set(...p);scene.add(c);c.update(renderer,scene);scene.remove(c);return rt.texture};
    const dehors=prise([S.sonde?S.sonde[0]:0,S.sonde?S.sonde[1]:-12,2]); const R=S.pieces.map(r=>r.dehors?null:prise([(r.b[0]+r.b[3])/2,(r.b[1]+r.b[4])/2,r.b[2]+1.45]));
    for(const [m,p] of attente){const r=S.pieces[p]||{},in_=p>=0&&R[p];m.defines.REFL=1;const b=r.b||[0,0,0,1,1,1];Object.assign(m.uniforms,{env:{value:in_?R[p]:dehors},b0:{value:new THREE.Vector3(b[0],b[1],b[2])},b1:{value:new THREE.Vector3(b[3],b[4],b[5])},pc:{value:new THREE.Vector3((b[0]+b[3])/2,(b[1]+b[4])/2,b[2]+1.45)},parallaxe:{value:in_?1:0},niv:{value:Math.log2(taille)}});m.needsUpdate=true;}
    verres.forEach(o=>o.visible=true); renderer.toneMapping=tm; renderer.outputColorSpace=cs;
  }
  return {S,scene,obj,plan,dome,refleter,jour};
}
export {THREE};
