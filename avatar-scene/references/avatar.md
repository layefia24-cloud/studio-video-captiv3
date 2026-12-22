# L'avatar
Le moteur fournit un **personnage neutre** (`moteur/avatar.js`), dessiné pour ce kit, avec 25 poses :
`neutre sourire serieux joie explique presente pointe doigt deux trois pouce cool ok stop colere bras_croises choc triste facepalm reflechi doute victoire telephone touche appel`.
La bouche bouge quand le visage est droit et la bouche fermée ; `joie`, `choc`, `victoire`, `triste`, `facepalm`, `reflechi`, `doute` et `telephone` gardent leur dessin : à réserver aux réactions courtes.

## Mettre son propre avatar
Une image détourée par pose (PNG ou WebP, fond transparent), même personnage, même tenue, mi-corps de face. Dans `projet.json` :
```json
"avatar": {"entree": 0.1, "poses": [[0.1,"explique"],[1.2,"choc"]],
  "images": {
    "explique": {"src":"moi/explique.webp","w":600,"h":640,"cx":320,"s":0.5,"y":40,"b":[320,240,28,0],"o":[290,165,370,165,18],"peau":"#99582a"},
    "choc": {"src":"moi/choc.webp","w":600,"h":640,"cx":318,"s":0.5,"y":40}}}
```
- `src` : chemin depuis le projet. `w h` : taille de l'image. `cx` : milieu de la tête, pour que la tête ne saute pas d'une pose à l'autre. `s` : échelle (tête finale de 85 à 100 px). `y` : haut de l'image dans la zone avatar (460×350).
- `b` (facultatif) : bouche `[x, y, demi-largeur, rotation]` ; `o` : yeux `[x1, y1, x2, y2, taille]` ; `peau` : couleur sous la bouche et les paupières. Sans `b` ni `o`, le visage reste celui de l'image.
- Fournis **toutes** les poses citées dans `poses`, sinon le personnage neutre apparaît à la place.
- Avatar d'une autre personne : seulement avec son accord.
