// Vraies images pour les vidéos : recherche Pinterest, capture d'une page (dépôt GitHub, site), capture d'une section.
//   node images_web.cjs pinterest "<requête>" <nom>            -> <nom>.json (adresses 736 px) + <nom>.png (planche numérotée à regarder)
//   node images_web.cjs telecharger <nom> 3,7,12 <dossier>     -> <dossier>/<nom>_3.jpg …
//   node images_web.cjs pinterest-video "<requête>" <nom>      -> pareil avec des vidéos : chaque vignette porte son numéro et sa durée
//   node images_web.cjs extrait <nom> 3 <dossier> [début] [durée]   -> <dossier>/<nom>_3.mp4 : 5 s sans le son (10 s au plus) ; lien d'origine dans <dossier>/sources.txt
//   node images_web.cjs page <url> <sortie.png> [largeur] [hauteur]       capture téléphone, thème sombre
//   node images_web.cjs section <url> "<titre de section>" <sortie.png> [hauteur] [largeur]   ex. « Install » d'un README GitHub
// Passe par le proxy https_proxy s'il existe (environnement cloud). Choisis des images sans visage de tiers.
const fs = require('fs');
let pw; for (const m of process.env.SANS_PLAYWRIGHT ? ['playwright-core'] : ['playwright', 'playwright-core']) { try { pw = require(m); break } catch (e) {} }
if (!pw) { require('child_process').execSync('npm i --silent --no-audit --no-fund --no-save playwright-core', {cwd: __dirname, stdio: 'ignore'}); pw = require('playwright-core') }   // compte claude.ai : playwright n'est pas là
const {chromium} = pw;
const px = process.env.https_proxy || process.env.HTTPS_PROXY;
const launch = async () => {
  const o = px ? {proxy: {server: px}, args: ['--ignore-certificate-errors']} : {};
  if (!process.env.SANS_PLAYWRIGHT) { try { return await chromium.launch(o) } catch (e) {} }
  const c = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find(f => f && fs.existsSync(f));   // sinon Chrome du système, puis celui installé par gratuit.sh
  if (c && !process.env.SANS_PLAYWRIGHT) return chromium.launch({...o, executablePath: c});
  const x = (await import('@sparticuz/chromium')).default; return chromium.launch({...o, executablePath: await x.executablePath(), args: [...x.args, ...(o.args || [])]});
};
const [mode, ...A] = process.argv.slice(2);
(async () => {
  if (mode === 'pinterest') {
    const [q, nom] = A; const b = await launch(); const p = await b.newPage({viewport: {width: 1400, height: 2200}, locale: 'fr-FR'});
    try { await p.goto('https://www.pinterest.com/search/pins/?q=' + encodeURIComponent(q), {waitUntil: 'domcontentloaded', timeout: 45000}) } catch (e) {}
    await p.waitForTimeout(5000); await p.mouse.wheel(0, 1500); await p.waitForTimeout(2500);
    let im = await p.$$eval('img', a => a.map(i => i.src).filter(s => /pinimg\.com\/236x/.test(s))); im = [...new Set(im)].slice(0, 24);
    fs.writeFileSync(nom + '.json', JSON.stringify(im.map(s => s.replace('/236x/', '/736x/'))));
    await p.setContent('<body style="margin:0;background:#fff;display:grid;grid-template-columns:repeat(8,170px);gap:4px">' + im.map((s, i) =>
      `<div style="position:relative;height:240px;overflow:hidden"><img src="${s}" style="width:170px;height:240px;object-fit:cover"><b style="position:absolute;left:4px;top:4px;background:#000;color:#fff;font:700 20px sans-serif;padding:2px 6px">${i}</b></div>`).join('') + '</body>');
    await p.waitForTimeout(3000); await p.setViewportSize({width: 1400, height: 740}); await p.screenshot({path: nom + '.png'}); await b.close();
    console.log(!im.length ? '✗ 0 image : Pinterest est bloqué dans ce compte, ou la recherche ne donne rien. Demande les images à la personne.' : `${im.length} images : regarde ${nom}.png puis « telecharger ${nom} 0,3 <dossier> »`);
  } else if (mode === 'pinterest-video') {
    const [q, nom] = A; const b = await launch(); const p = await b.newPage({viewport: {width: 1400, height: 2200}, locale: 'fr-FR'}); const L = [];
    p.on('response', async r => { if (!/BaseSearchResource/.test(r.url())) return; try {
      for (const x of (await r.json()).resource_response.data.results || []) { const l = x.videos && x.videos.video_list; if (!l) continue;
        const c = Object.values(l), v = c.find(u => /\.mp4/.test(u.url)) || c[0]; if (L.some(o => o.v === v.url)) continue;
        L.push({v: v.url, vignette: v.thumbnail || '', duree: Math.round((v.duration || x.videos.duration || 0) / 1000), l: v.width, h: v.height, pin: 'https://www.pinterest.com/pin/' + x.id + '/'}) } } catch (e) {} });
    try { await p.goto('https://www.pinterest.com/search/videos/?q=' + encodeURIComponent(q) + '&rs=typed', {waitUntil: 'domcontentloaded', timeout: 45000}) } catch (e) {}
    for (let i = 0; i < 12 && !L.length; i++) await p.waitForTimeout(1000);
    await p.mouse.wheel(0, 1500); await p.waitForTimeout(2500); const V = L.slice(0, 24);
    fs.writeFileSync(nom + '.json', JSON.stringify(V));
    await p.setContent('<body style="margin:0;background:#fff;display:grid;grid-template-columns:repeat(8,170px);gap:4px">' + V.map((o, i) =>
      `<div style="position:relative;height:240px;overflow:hidden"><img src="${o.vignette}" style="width:170px;height:240px;object-fit:cover"><b style="position:absolute;left:4px;top:4px;background:#000;color:#fff;font:700 20px sans-serif;padding:2px 6px">${i} · ${o.duree} s</b></div>`).join('') + '</body>');
    await p.waitForTimeout(3000); await p.setViewportSize({width: 1400, height: 740}); await p.screenshot({path: nom + '.png'}); await b.close();
    console.log(!V.length ? '✗ 0 vidéo : Pinterest est bloqué dans ce compte, ou la recherche ne donne rien. Demande les vidéos à la personne.' : `${V.length} vidéos : regarde ${nom}.png puis « extrait ${nom} 3 <dossier> [début] [durée] »`);
  } else if (mode === 'extrait') {
    const [nom, ix, dir, de, du] = A; const L = JSON.parse(fs.readFileSync(nom + '.json')); fs.mkdirSync(dir, {recursive: true}); const {execFileSync} = require('child_process');
    for (const i of ix.split(',').map(Number)) { const o = L[i], f = `${dir}/${nom}_${i}.mp4`; if (!o || !o.v) { console.log(`✗ pas de vidéo n° ${i} dans ${nom}.json`); continue }
      const t = Math.min(10, +du || 5), d = Math.max(0, Math.min(+de || 0, Math.max(0, (o.duree || 1e9) - t)));
      try { execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', d, '-i', o.v, '-t', t, '-an', '-vf', 'fps=30', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f].map(String), {timeout: 90000}) }
      catch (e) { console.log(`✗ vidéo ${i} : téléchargement impossible (${String(e.stderr || e.message).trim().slice(-160)})`); continue }
      fs.appendFileSync(`${dir}/sources.txt`, `${nom}_${i}.mp4\t${o.pin}\n`); console.log('ok', f, `(${t} s à partir de ${d} s, sans le son)`) }
  } else if (mode === 'telecharger') {
    const [nom, ix, dir] = A; const L = JSON.parse(fs.readFileSync(nom + '.json')); fs.mkdirSync(dir, {recursive: true});
    const b = await launch(); const ctx = await b.newContext();
    for (const i of ix.split(',').map(Number)) { const r = await ctx.request.get(L[i]); fs.writeFileSync(`${dir}/${nom}_${i}.jpg`, await r.body()); console.log(r.status(), `${dir}/${nom}_${i}.jpg`) }
    await b.close();
  } else if (mode === 'page') {
    const [url, out, w, h] = A; const b = await launch();
    const p = await b.newPage({viewport: {width: +w || 430, height: +h || 932}, deviceScaleFactor: 2, locale: 'fr-FR', colorScheme: 'dark'});
    try { await p.goto(url, {waitUntil: 'networkidle', timeout: 45000}) } catch (e) {}
    await p.waitForTimeout(1500); await p.screenshot({path: out}); console.log('ok', out, '·', await p.title()); await b.close();
  } else if (mode === 'section') {
    const [url, titre, out, H, Wd] = A; const b = await launch();
    const p = await b.newPage({viewport: {width: +Wd || 900, height: 1400}, deviceScaleFactor: 2, colorScheme: 'dark'});
    try { await p.goto(url, {waitUntil: 'networkidle', timeout: 45000}) } catch (e) {}
    const el = p.locator('article h1, article h2, article h3, h1, h2, h3').filter({hasText: titre}).first(); await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(800);
    const bb = await el.boundingBox();
    await p.screenshot({path: out, clip: {x: Math.max(0, bb.x - 16), y: bb.y - 12, width: Math.min(+Wd || 900, bb.width + 32), height: +H || 600}}); console.log('ok', out); await b.close();
  } else console.log('modes : pinterest | telecharger | pinterest-video | extrait | page | section (voir en tête du fichier)');
})();
