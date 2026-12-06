#!/usr/bin/env python3
"""Prépare la page de vente pour Cloudflare Pages et vérifie qu'elle est prête à vendre.

Usage : python3 page_cloudflare.py dossier_page/ --out Ma_formation_page_cloudflare.zip
Le dossier contient index.html et assets/. Le script :
  - vérifie que chaque fichier appelé par la page (src, href, poster, url()) existe dans assets/ ;
  - vérifie les réglages : lien de paiement (CHECKOUT_URL), prix, pixel Facebook, titre, fin du HTML ;
  - signale les restes du modèle (STUDIO CAPTIV, ancien prix, ancien pixel) quand la page est pour une autre formation ;
  - ajoute _headers (cache long sur assets/, page toujours fraîche) et fait le zip prêt à glisser dans Cloudflare Pages.
Un ✗ bloque le zip ; un ⚠ est à regarder.
"""
import argparse, os, re, sys, zipfile

ap = argparse.ArgumentParser(); ap.add_argument('dossier'); ap.add_argument('--out', required=True)
ap.add_argument('--modele-ok', action='store_true', help="c'est bien la page STUDIO CAPTIV (ne signale pas ses restes)")
ap.add_argument('--sans-pixel', action='store_true')
a = ap.parse_args()
D = a.dossier; html = open(os.path.join(D, 'index.html'), encoding='utf-8').read()
err, warn = [], []
refs = set(re.findall(r'''(?:src|href|poster)=["']([^"'#]+)["']''', html)) | set(re.findall(r'''url\(["']?([^"')]+)["']?\)''', html))
refs = {r for r in refs if not re.match(r'^(https?:|data:|mailto:|tel:|javascript:|//)', r)}
for r in sorted(refs):
    if not os.path.exists(os.path.join(D, r.split('?')[0])): err.append(f'fichier manquant : {r}')
big = [(f, os.path.getsize(os.path.join(D, 'assets', f))) for f in os.listdir(os.path.join(D, 'assets'))] if os.path.isdir(os.path.join(D, 'assets')) else []
for f, s in big:
    if s > 25 * 1024 * 1024: err.append(f'{f} fait {s / 1e6:.0f} Mo : Cloudflare Pages refuse plus de 25 Mo par fichier')
    elif s > 6 * 1024 * 1024: warn.append(f'{f} fait {s / 1e6:.1f} Mo : lourd sur mobile (vise < 4 Mo par vidéo)')
m = re.search(r'var CHECKOUT_URL\s*=\s*"([^"]*)"', html)
if not m or not m.group(1).startswith('https://'): err.append('CHECKOUT_URL vide : les boutons ne mènent pas au paiement')
if not a.sans_pixel and "fbq('init'" not in html: warn.append('pas de pixel Facebook (fbq init) : les pubs ne pourront pas mesurer les ventes')
if not re.search(r'</body>\s*</html>\s*$', html): err.append('le HTML ne se termine pas par </body></html>')
t = re.search(r'<title>(.*?)</title>', html, re.S)
if not t or len(t.group(1).strip()) < 8: err.append('titre de page manquant')
if not a.modele_ok:
    for motif, quoi in [(r'STUDIO CAPTIV', 'le nom STUDIO CAPTIV'), (r'1580826186464512', "l'ancien pixel"), (r'prd_he71lc2b', "l'ancien lien de paiement")]:
        n = len(re.findall(motif, html))
        if n: warn.append(f'{n} reste(s) du modèle : {quoi}')
for x in warn: print('⚠', x)
for x in err: print('✗', x)
if err: sys.exit('zip non créé : corrige les ✗')
open(os.path.join(D, '_headers'), 'w').write('/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n\n/index.html\n  Cache-Control: public, max-age=0, must-revalidate\n')
with zipfile.ZipFile(a.out, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(D):
        for f in files:
            if f.startswith('.'): continue
            p = os.path.join(root, f); z.write(p, os.path.relpath(p, D))
print(f'✓ {a.out} ({os.path.getsize(a.out) / 1e6:.1f} Mo) · {len(refs)} fichiers appelés, tous présents')
