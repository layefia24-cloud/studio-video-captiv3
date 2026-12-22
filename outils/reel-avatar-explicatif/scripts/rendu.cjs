#!/usr/bin/env node
// Rend un projet JSON en vidéo, image par image.
//   node rendu.cjs projet.json --out video.mp4 [--audio piste.wav] [--pages 4]
//   node rendu.cjs projet.json --images 0.5,2,4.2 --out apercu        (contrôle)
//   node rendu.cjs projet.json --sons sons.json                       (liste des bruitages seulement)
const fs = require('fs'), path = require('path'), os = require('os'), { spawnSync } = require('child_process');
let chromium; try { ({ chromium } = require('playwright')); } catch { console.error('Playwright manque : npm i playwright && npx playwright install chromium'); process.exit(1); }
const [, , src, ...r] = process.argv, A = {}; for (let i = 0; i < r.length; i += 2) A[r[i].slice(2)] = r[i + 1];
const cfg = JSON.parse(fs.readFileSync(src, 'utf8')), fps = cfg.fps || 30, dos = path.dirname(path.resolve(src));
if (typeof cfg.phrases === 'string') cfg.phrases = JSON.parse(fs.readFileSync(path.resolve(dos, cfg.phrases), 'utf8'));
for (const p of cfg.plans || []) for (const o of p.objets || []) if (o.src) { const f = path.resolve(dos, o.src), t = { '.png': 'png', '.webp': 'webp' }[path.extname(f)] || 'jpeg'; o.src = `data:image/${t};base64,` + fs.readFileSync(f, 'base64'); }
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), erreurs = [];
  const ouvre = async () => { const p = await b.newPage({ viewport: { width: 720, height: 1280 } }); p.on('pageerror', e => erreurs.push(e.message)); await p.goto('file://' + path.resolve(__dirname, '../moteur/moteur.html')); return [p, await p.evaluate(c => demarre(c), cfg)]; };
  const cliche = async (p, t, f) => { await p.evaluate(t => R.seek(t), t); await p.screenshot({ path: f, type: 'jpeg', quality: 94 }); };
  const [p0, sons] = await ouvre(); if (A.sons) fs.writeFileSync(A.sons, JSON.stringify(sons));
  if (A.images) for (const t of A.images.split(',')) await cliche(p0, +t, `${A.out}_${t}.jpg`);
  else if (A.out) {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'reel-')), N = Math.round(cfg.duree * fps), K = +(A.pages || Math.min(6, os.cpus().length)), pages = [p0]; let i = 0;
    while (pages.length < K) pages.push((await ouvre())[0]);
    await Promise.all(pages.map(async p => { while (i < N && !erreurs.length) { const n = i++; await cliche(p, n / fps, path.join(tmp, String(n).padStart(5, '0') + '.jpg')); } }));
    if (!erreurs.length) { const a = ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(tmp, '%05d.jpg'), ...(A.audio ? ['-i', A.audio, '-c:a', 'aac', '-b:a', '192k', '-shortest'] : []), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', A.out];
      const x = spawnSync('ffmpeg', a, { stdio: 'inherit' }); if (x.status) erreurs.push('ffmpeg a échoué'); else console.log(`${A.out} : ${N} images`); }
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  await b.close(); if (erreurs.length) { console.error('ERREUR', [...new Set(erreurs)].join('\n')); process.exit(1); }
})();
