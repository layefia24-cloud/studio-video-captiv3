# Sous-titres « surligne » (style STUDIO CAPTIV)

Serif très gras blanc (**Merriweather 900**), contour sombre et ombre douce, le **mot dit** posé dans une boîte arrondie **orange `#F0A13D`**. Lignes courtes : coupées aux points et virgules, puis en morceaux équilibrés de 4 mots au plus. C'est le style à proposer par défaut pour une pub ou une storytime ; les titres et cartes de la même vidéo suivent la même police (titre = boîte orange, texte blanc en majuscules ; prix = chiffres en orange).

## Dans une vidéo montée avec le moteur (`render.mjs`)
```json
"captions": { "on": true, "style": "surligne", "y": 0.73, "size": 6, "couleur": "#F0A13D" }
```
`size` en % de la largeur (6 ≈ 64 px en 1080), `maxWords` vaut 4 par défaut avec ce style. Sur une seule scène : `"capStyle": "surligne"`.

## Sur une vidéo déjà faite (refaire les sous-titres d'une pub)
```bash
python3 <studio>/scripts/sous_titres.py video.mp4 --efface --corrige corrections.json --out video_st.mp4
```
- sans `--mots`, la voix est transcrite (faster-whisper medium) ; avec une voix refaite à part : `--voix voix.wav`, ou `--mots work/words.json` ;
- `--corrige` : `{"Center": "Senteurs", "Muste": "Musc"}` pour les noms de marque et les mots mal entendus ; les nombres sont écrits « 5 000 » tout seuls ;
- `--efface` retire seulement les **lettres** des anciens sous-titres (ligne blanche, grand mot orange) dans la bande y 1225–1575 (`--bande`), sans flouter l’image autour, puis assombrit doucement la bande. Les titres de couleur (dorés, etc.) ne sont pas effacés : couvre-les avec une boîte orange au moins aussi large que l'ancien titre ;
- regarde la vidéo image par image : une zone floue reste là où l'ancien texte était, et un ancien texte peut réapparaître pendant un fondu.

Police : `scripts/fonts/Merriweather-900.ttf` (et 700), licence SIL OFL 1.1 (`scripts/fonts/LICENCES.txt`).
