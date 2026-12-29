# Face caméra premium

La personne parle, et le décor change derrière elle : mur de vidéos, dossier qui s'ouvre, imprimante, grand mot dans son dos, plans de coupe d'une ou deux secondes.
`film.html` est un **exemple complet de 17 s** : copie sa mécanique, change tout le reste (texte, objets, couleurs, vidéos).

1. **Préparer** : `python3 preparer.py ma_video.mp4 <travail> --cartes clip1.mp4 clip2.mp4 --plans tel=main.mp4 hall=lieu.mp4 --detoure modele.ts`
   - `--detoure` enlève le fond derrière la personne. Il demande `torch`, `opencv-python-headless` et le modèle TorchScript de Robust Video Matting (github.com/PeterL1n/RobustVideoMatting, licence GPL-3.0, non fourni). Compte à peu près une minute de calcul pour 3 s de vidéo sans carte graphique.
   - Sans détourage, garde seulement les scènes où la personne est plein cadre et les plans de coupe.
2. **Adapter `<travail>/film.html`** :
   - `N_IMAGES` : le nombre donné par `preparer.py` ;
   - `SEG` : les morceaux de voix gardés, en secondes de la vidéo d'origine (les pauses sautent) ;
   - `SUB` : les sous-titres, `[mot, temps]`, avec `'k'` pour le mot fort ;
   - `window.image` : une scène par `if (t < …)`. Chaque objet doit montrer exactement ce que dit la phrase.
3. **Contrôler** quelques images : `node rend.cjs <travail> controle 0.5,2.1,4.8 - 1`. Rien ne doit couvrir le visage.
4. **Rendre** par morceaux, en parallèle : `node rend.cjs <travail> m0.mp4 0 177`, puis `177 354`… et assembler avec `ffmpeg -f concat`.
5. **Son** : couper la voix avec les mêmes `SEG`, puis poser les bruitages avec `scripts/sfx.py`.

Règles : plans de coupe de 1 à 3 s, la personne revient toujours ; un seul mot fort par phrase ; pas de musique obligatoire. Filme seulement des personnes d'accord.
