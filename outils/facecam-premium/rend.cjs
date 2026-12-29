// Vidéo : node rend.cjs <travail> sortie.mp4 <image début> <image fin>   (30 images/s, sans le son)
// Contrôle : node rend.cjs <travail> prefixe 0.5,2.1,4.8 - 1             (une photo par temps)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const [W,out,a,b,pas]=process.argv.slice(2),D=path.resolve(W),K=path.join(__dirname,'../../scripts/fonts'),T={'.html':'text/html;charset=utf-8','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const s=http.createServer((q,r)=>{const u=path.posix.normalize(decodeURIComponent(q.url.split('?')[0]));const f=u.startsWith('/fonts/')?path.join(K,u.slice(7)):path.join(D,u);fs.readFile(f,(e,d)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',T[path.extname(f)]||'');r.end(d)})}).listen(0,'127.0.0.1',async()=>{
 const N=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{}),p=await N.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERREUR',e.message));p.on('response',e=>e.status()==404&&!/favicon/.test(e.url())&&console.log('MANQUE',new URL(e.url()).pathname));
 await p.goto(`http://127.0.0.1:${s.address().port}/film.html`);await p.waitForFunction('window.pret',null,{timeout:15000});
 if(pas){for(const t of a.split(',')){await p.evaluate(t=>window.image(t),+t);await p.screenshot({path:`${out}_${(+t).toFixed(2).padStart(5,'0')}.jpg`,type:'jpeg',quality:85})}}
 else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});for(let i=+a;i<+b;i++){await p.evaluate(t=>window.image(t),i/30);const x=await p.screenshot({type:'jpeg',quality:94});if(!ff.stdin.write(x))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
 console.log('ok');await N.close();s.close()});
