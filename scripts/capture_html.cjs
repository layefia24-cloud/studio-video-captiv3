// Capture des pages HTML en PNG (utilisé par visuels.py).
//   node capture_html.cjs taches.json
// taches.json : [{"html": "/chemin/page.html", "out": "/chemin/image.png", "w": 1080, "h": 1350, "page_entiere": false}]
const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const T = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch();
  for (const t of T) {
    const p = await b.newPage({viewport: {width: t.w, height: t.h}, deviceScaleFactor: t.echelle || 1});
    await p.goto('file://' + t.html);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(150);
    await p.screenshot({path: t.out, fullPage: !!t.page_entiere});
    if (t.blocs) {  // haut de chaque bloc (titre, paragraphe, ligne de liste…) pour couper les pages entre deux blocs
      const b = await p.evaluate(s => [...document.querySelectorAll(s)].map(e => [Math.round(e.getBoundingClientRect().top + scrollY), /^H[1-4]$/.test(e.tagName) ? 1 : 0]), t.blocs);
      fs.writeFileSync(t.out + '.blocs.json', JSON.stringify(b));
    }
    const deb = await p.evaluate(() => [...document.querySelectorAll('[data-ajuste]')].filter(e => e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2).length);
    console.log(t.out + (deb ? `  ⚠ ${deb} bloc(s) de texte trop long(s)` : ''));
    await p.close();
  }
  await b.close();
})();
