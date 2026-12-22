#!/usr/bin/env node
// Rend un projet JSON en vidéo, image par image.
//   node rendu.cjs projet.json --out video.mp4 [--audio piste.wav] [--pages 4]
//   node rendu.cjs projet.json --images 0.5,2,4.2 --out apercu        (contrôle)
//   node rendu.cjs projet.json --sons sons.json                       (liste des bruitages seulement)
const fs = require('fs'), path = require('path'), os = require('os'), { spawnSync } = require('child_process');
// Navigateur : Playwright s'il est là, sinon puppeteer-core et le navigateur installés par ../../scripts/setup.sh
const { execSync } = require('child_process'), { pathToFileURL } = require('url'), KIT = path.resolve(__dirname, '../../scripts');
const cherche = () => { for (const p of [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']) if (p && fs.existsSync(p)) return p;
  const voir = (d, n = 0) => { let r = []; try { r = fs.readdirSync(d, { withFileTypes: true }); } catch {} for (const e of r) { const f = path.join(d, e.name); if (e.isFile() && ['chrome', 'chrome-headless-shell', 'headless_shell'].includes(e.name)) return f; if (e.isDirectory() && n < 5) { const x = voir(f, n + 1); if (x) return x; } } };
  for (const d of ['/opt/pw-browsers', os.homedir() + '/.cache/ms-playwright', os.homedir() + '/.cache/puppeteer']) { const x = voir(d); if (x) return x; } };
async function navigateur() {
  if (!process.env.SANS_PLAYWRIGHT) try { return await require('playwright').chromium.launch({ args: ['--allow-file-access-from-files'] }); } catch {}
  const mod = async n => { const r = require('module').createRequire(KIT + '/'); try { return await import(pathToFileURL(r.resolve(n)).href); } catch { return null; } };
  const pp = await mod('puppeteer-core'); if (!pp) { console.error('Moteur absent : lance `bash ../scripts/setup.sh --sans-voix`'); process.exit(1); }
  let chrome = cherche(), args = ['--no-sandbox', '--allow-file-access-from-files'];
  if (!chrome) { const sc = (await mod('@sparticuz/chromium'))?.default; if (sc) { chrome = await sc.executablePath(); args = [...sc.args, ...args]; } }
  if (!chrome) { console.error('Aucun navigateur : lance `bash ../scripts/setup.sh --sans-voix`'); process.exit(1); }
  const ouverts = []; // un navigateur par page : dans un même navigateur, les captures de Puppeteer s'attendent les unes les autres
  return { newPage: async ({ viewport }) => { const b = await pp.default.launch({ executablePath: chrome, args, headless: true }); ouverts.push(b); const p = await b.newPage(); await p.setViewport(viewport); return p; }, close: () => Promise.all(ouverts.map(b => b.close())) };
}
const FF = (() => { try { execSync('ffmpeg -version', { stdio: 'ignore' }); return 'ffmpeg'; } catch {} try { return execSync('python3 -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"').toString().trim(); } catch { return 'ffmpeg'; } })();
const [, , src, ...r] = process.argv, A = {}; for (let i = 0; i < r.length; i += 2) A[r[i].slice(2)] = r[i + 1];
const cfg = JSON.parse(fs.readFileSync(src, 'utf8')), fps = cfg.fps || 30, dos = path.dirname(path.resolve(src));
if (typeof cfg.phrases === 'string') cfg.phrases = JSON.parse(fs.readFileSync(path.resolve(dos, cfg.phrases), 'utf8'));
for (const o of [...(cfg.plans || []).flatMap(p => p.objets || []), ...Object.values(cfg.avatar?.images || {})]) if (o.src) { const f = path.resolve(dos, o.src), t = { '.png': 'png', '.webp': 'webp' }[path.extname(f)] || 'jpeg'; o.src = `data:image/${t};base64,` + fs.readFileSync(f, 'base64'); }
(async () => {
  const b = await navigateur(), erreurs = [];
  const ouvre = async () => { const p = await b.newPage({ viewport: { width: 720, height: 1280 } }); p.on('pageerror', e => erreurs.push(e.message)); await p.goto('file://' + path.resolve(__dirname, '../moteur/moteur.html')); return [p, await p.evaluate(c => demarre(c), cfg)]; };
  const cliche = async (p, t, f) => { await p.evaluate(t => R.seek(t), t); await p.screenshot({ path: f, type: 'jpeg', quality: 94 }); };
  const [p0, sons] = await ouvre(); if (A.sons) fs.writeFileSync(A.sons, JSON.stringify(sons));
  if (A.images) for (const t of A.images.split(',')) await cliche(p0, +t, `${A.out}_${t}.jpg`);
  else if (A.out) {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'reel-')), N = Math.round(cfg.duree * fps), K = +(A.pages || Math.min(6, os.cpus().length)), pages = [p0]; let i = 0;
    while (pages.length < K) pages.push((await ouvre())[0]);
    await Promise.all(pages.map(async p => { while (i < N && !erreurs.length) { const n = i++; await cliche(p, n / fps, path.join(tmp, String(n).padStart(5, '0') + '.jpg')); } }));
    if (!erreurs.length) { const a = ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(tmp, '%05d.jpg'), ...(A.audio ? ['-i', A.audio, '-c:a', 'aac', '-b:a', '192k', '-shortest'] : []), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', A.out];
      const x = spawnSync(FF, a, { stdio: 'inherit' }); if (x.status) erreurs.push('ffmpeg a échoué'); else console.log(`${A.out} : ${N} images`); }
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  await b.close(); if (erreurs.length) { console.error('ERREUR', [...new Set(erreurs)].join('\n')); process.exit(1); }
})();
