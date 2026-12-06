#!/usr/bin/env node
// Captures de la page de vente comme sur un téléphone (390 px), section par section, + erreurs JavaScript et débordements.
// Usage : node captures_mobile.mjs dossier_page/ [captures/] [--sections "#offre,#faq"]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const args = process.argv.slice(2); const si = args.indexOf('--sections');
const sections = si >= 0 ? args.splice(si, 2)[1].split(',').filter(Boolean) : null;
const dir = path.resolve(args[0] || '.'); const out = path.resolve(args[1] || 'captures'); fs.mkdirSync(out, { recursive: true });
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.mp4': 'video/mp4', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); } }); });
await new Promise(ok => srv.listen(0, '127.0.0.1', ok));
const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
const errs = []; pg.on('pageerror', e => errs.push(String(e)));
await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html`, { waitUntil: 'networkidle' }); await pg.waitForTimeout(800);
await pg.screenshot({ path: `${out}/page_haut.png` });
const els = sections ? (await Promise.all(sections.map(s => pg.$(s)))).filter(Boolean) : await pg.$$('section');
let i = 0;
for (const el of els) { await el.scrollIntoViewIfNeeded(); await pg.waitForTimeout(400); await el.screenshot({ path: `${out}/section_${String(i++).padStart(2, '0')}.png` }); }
const over = await pg.evaluate(() => { const W = document.documentElement.clientWidth, o = [];
  document.querySelectorAll('body *').forEach(e => { const r = e.getBoundingClientRect();
    let clip = false; for (let p = e.parentElement; p; p = p.parentElement) { const s = getComputedStyle(p); if (/(hidden|auto|scroll|clip)/.test(s.overflowX)) { clip = true; break; } }
    if (!clip && r.width > 0 && (r.right > W + 1 || r.left < -1) && getComputedStyle(e).position !== 'fixed') o.push(`${e.tagName}.${e.className} → ${Math.round(r.right)}`); });
  return o.slice(0, 15); });
await b.close(); srv.close();
console.log('captures dans', out, `(${i} sections)`);
errs.forEach(e => console.log('✗ erreur JavaScript :', e)); over.forEach(o => console.log('⚠ dépasse la largeur :', o));
if (!errs.length && !over.length) console.log('✓ aucune erreur, rien ne dépasse');
