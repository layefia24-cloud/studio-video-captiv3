# Maison 3D

D'un plan 2D à la maison meublée : vidéo 9:16 et visite interactive. Idéal pour l'immobilier, un architecte, un constructeur.

**À savoir avant** : c'est l'outil le plus lourd du kit. Il demande Claude Code sur un ordinateur ou dans le cloud (pas l'application gratuite), Python avec Blender (`pip install bpy`) et `three`. Plusieurs minutes de calcul par maison. Les pièces et leurs mesures viennent du plan du client : fais-les vérifier par lui avant de publier.

`<W>` est un dossier de travail : `<W>/v` (environnement Python avec `bpy numpy pillow scipy opencv-python-headless`) et `<W>/js/node_modules/three` (`npm i three`).

1. `decoupe.py <images> <W>` : isole chaque plan. Les murs, ouvertures et meubles se décrivent dans `plans.py` (à vérifier avec `controle_plan.py`).
2. `textures.py <W>/tex` : matières et ciel.
3. `tout.sh <W> <nom> 2048 24` : construit la maison dans Blender, calcule la lumière, exporte.
4. `node filmer.cjs <W> <nom> <dossier> 0 9999` puis `montage.py <W> <nom> <sortie.mp4> <sous-dossier>` : la visite en vidéo.
5. `web.py <W> <nom> <site>` pour chaque maison, puis `visite/assembler.sh <W> <site>` : la visite interactive.

`flash.py <dossier d'images>`, avant de livrer : repère les images ratées. Pour en refaire une : `DX=.02 node filmer.cjs W nom dossier_neuf N N+1`.

## La pub « Du terrain vide à la maison » (exemple de 25 s)

`terrain.html` et `terrain.cjs` : terrain nu, mesures, plan qui se pose, murs qui montent, pièces, puis fondations, eau et électricité.
1. `terrain_plan.py <ce dossier> <W>` dessine le plan propre ; `exemple_tech.json` se copie en `<W>/tech.json`.
2. `node terrain.cjs <W> E <dossier> 0 756` rend les images (la maison `E` de `plans.py`), à lancer en trois morceaux.
3. Les temps de chaque scène suivent la voix : change-les dans `window.image`, puis assemble avec `ffmpeg` et pose les bruitages avec `scripts/sfx.py`.

Montre toujours qu'il s'agit d'une image de synthèse, et n'annonce jamais une surface ou un prix que le client n'a pas confirmés.
