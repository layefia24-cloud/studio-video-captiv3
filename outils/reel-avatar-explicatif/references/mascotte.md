# Le personnage du moteur
Le kit est livré avec un **personnage neutre** : un petit robot original, dessiné par `scripts/personnage.py` (27 poses SVG dans `moteur/personnage/`). Il sert aux deux styles : `"mascotte":"neutre"`, ou rien. Tu peux changer ses couleurs en haut du script, puis le relancer. **Pour une vraie marque, remplace-le par ta propre mascotte** (plus bas).

| Pour | Poses |
|---|---|
| Expliquer | `explique` `presente` `accueil` `pointe` `doigt` `deux` `trois` |
| Réagir | `neutre` `sourire` `joie` `choc` `serieux` `colere` `triste` `reflechi` `clin` `pouce` `stop` `victoire` `bras_croises` `dodo` |
| Avec un objet | `telephone` `appel` `lecture` `ecrit` `ordinateur` `tasse` |

- Bouche animée pendant la parole et clignements : automatiques.
- D'autres noms sont acceptés (`ok`, `fier`, `doute`, `the`, `calme`…) et prennent la pose la plus proche : liste `ALIAS` dans `moteur/avatar.js`.
- Style néon : le personnage est coupé à la poitrine, les objets tenus en main se voient peu. Pour les montrer, le poser dans la scène : `{"type":"mascotte","pose":"lecture","h":420}`.

## Mettre ta propre mascotte
1. Prépare une image par pose, fond transparent (`.webp` ou `.png`), même personnage, même taille de tête, cadré à mi-corps. À demander au générateur d'images : *« même personnage, même tenue, même trait, à mi-corps, [POSE], fond transparent, une pose par image, tête de la même taille »*.
2. Range-les dans `moteur/ma_mascotte/`. N'utilise qu'un personnage qui t'appartient, et l'image d'une vraie personne seulement avec son accord.
3. Dans `moteur/avatar.js`, ajoute les poses et une ligne à `MASCOTTES` :
```js
const POSES_MOI = { calme: {w: 720, h: 850, cx: 368, s: 0.79, y: 8}, explique: {w: 606, h: 593, cx: 374, s: 1.04, y: 8} };
moi: { poses: POSES_MOI, alias: {neutre: 'calme'}, defaut: 'calme', dossier: 'ma_mascotte/', ext: '.webp', k: {captiv: .8, neon: 1}, dy: 0, bouche: false }
```
`w h` = taille de l'image ; `cx` = milieu du visage en pixels ; `s` = échelle pour que la tête fasse ~250 px de haut. Avec des images fixes, garde `bouche: false`.
4. Dans le projet : `"mascotte":"moi"`. Poses minimales : calme, explique, présente, doute, sérieux, victoire, pouce, clin d'œil.
