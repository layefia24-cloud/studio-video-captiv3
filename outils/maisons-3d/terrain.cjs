// node filmer.cjs <W> <nom> <dossier> <debut> <fin> [pas] [largeur] : rend les images de la visite dans Chromium
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [W,n,D,a,b,pas='1',w='1080']=process.argv.slice(2);fs.mkdirSync(D,{recursive:true});
const T={'.js':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'},R={code:__dirname,fonts:path.join(__dirname,'../../scripts/fonts'),W,three:W+'/js/node_modules/three'};
const s=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);if(q.method==='POST'){const L=[];q.on('data',x=>L.push(x)).on('end',()=>{const f=path.join(D,path.basename(u));fs.writeFileSync(f+'.t',Buffer.concat(L));fs.renameSync(f+'.t',f);r.end('ok')});return}
 const [,k,...p]=u.split('/');if(!R[k]||p.includes('..')){r.statusCode=404;return r.end()}const f=path.join(R[k],...p);fs.readFile(f,(e,d)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',T[path.extname(f)]||'application/octet-stream');r.end(d)})}).listen(0,async()=>{
 const N=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await N.newPage();p.on('console',m=>['error','warning'].includes(m.type())&&console.log(m.text().slice(0,600)));p.on('pageerror',e=>console.log('ERR',e.message));p.setDefaultTimeout(0);
 let t=Date.now();await p.goto(`http://localhost:${s.address().port}/code/terrain.html?n=${n}&w=${w}&dx=${process.env.DX||0}`);await p.waitForFunction('window.pret',null,{timeout:90000});const tot=await p.evaluate('window.pret');console.log('prêt',(Date.now()-t)/1000,'s, total',tot);t=Date.now();let k=0;
 for(let i=+a;i<+b;i+=+pas){const f=String(i).padStart(5,'0')+'.jpg';if(fs.existsSync(path.join(D,f)))continue;await p.evaluate(([i,u])=>window.image(i/30,u),[i,'/'+f]);k++}
 console.log(n,k,'images',((Date.now()-t)/1000/Math.max(k,1)).toFixed(2),'s/image');await N.close();s.close()});
