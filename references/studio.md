# Famille K « Studio premium » (codes K1 à K35) : longues 16:9 et courtes 9:16

Le style le plus sobre et le plus classe du kit : fond calme, **une seule couleur** déclinée en quatre, textes fins avec un mot fort, tout se révèle du flou au net. Pour une vidéo YouTube, une formation, une vidéo d'expert, une offre haut de gamme, avec ou sans personne filmée.

Moteur : `scripts/studio.html`. Aide au montage : `scripts/studio_lib.py`. Vignettes : `vignettes/K*.jpg` (verticales) et `vignettes/K*-long.jpg` (16:9). Exemples complets : `exemple-studio-long.py` et `exemple-studio-court.py`.
**Lis d'abord `conseils-premium.md`** : que montrer selon la phrase, couleurs, textes, placement, rythme.

## Fabriquer
1. **Questions** (en plus de `questions.md`) : longue (16:9) ou courte (9:16) ? une vidéo de la personne ou sans visage ? sa couleur, ou une photo d'où la tirer ?
2. **Le plan** : un tableau, une ligne par phrase, avec la scène choisie. Fais-le valider.
3. **`build.py`** dans `<dossier>/<nom>/`, à côté de `voix.txt`, `voix_finale.wav` et `work/words.json` (images et vidéos dans `<dossier>/proj/`) :
```python
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F = Studio('work/words.json', format='16:9', acc='#c9643b', fond='charbon', marque=dict(nom='Studio Kalma'))
F.scene('Ton client décide / en *trois secondes*', 'visage', video='moi.mp4', cote='gauche')
F.scene('Un chiffre / devient +une colonne+', 'colonnes', items=[dict(v=4, p='4', s='Jour 1'), dict(v=9, p='9', s='Jour 2', t='@colonne')])
F.ecrire('../proj/film.json')
```
   Sans voix : `Studio()` et un temps `t=` par scène ; les phrases s'écrivent au rythme de la lecture.
4. **Contrôle** : dans `proj/`, `node <studio>/scripts/render.mjs --engine studio.html --config film.json --stills 0.8,2.1,4 --out t`, regarde chaque scène, corrige.
5. **Rendu** : `python3 <studio>/scripts/rendu_gratuit.py <dossier> film`. S'il s'arrête, relance la même commande. Une vidéo longue se fait partie par partie.

`format=` : `'16:9'`, `'9:16'`, `'4:5'`, `'1:1'`. Le même montage passe d'un format à l'autre : change `format=`, puis revérifie chaque scène.

## La couleur
`acc='#c9643b'` suffit : la version vive, la version riche, le blanc et le noir teintés sont calculés. Pour la prendre dans une photo : `accent('../proj/i/moi.jpg')` donne les trois couleurs fortes, propose-les à la personne. Écarte celle qui vient de la peau ou des lèvres.
Valeurs sûres : terracotta `#c9643b`, or `#b8863b`, bleu cobalt `#2f5bd8`, vert forêt `#2f7a55`, bordeaux `#9c2f3f`. Une seule par vidéo.

## Le texte
`/` = à la ligne. Texte simple = fin. `*mot fort, en couleur*`, `+gras+`, `#gras en couleur#`, `=dans un cadre=`, `[dans un cadre vif]`, `{petite étiquette}`, `_italique élégant_`, `&écriture à la main&`, `~barré~`, `^en contour^`.
Réglages communs : `x`, `y` (0 à 1), `aligne` (`centre`, `gauche`, `droite`, `escalier`), `gros=1.2`, `large` (en pixels), `entree='eparse'` (les lettres arrivent dans le désordre), `legende=False` (la phrase est dite, pas écrite).
`'@mot'` dans un réglage = le moment où ce mot est dit ; `'@mot-0.2'`, `'@mot~2'` (2e fois).

## Les scènes
`items` accepte `'texte'` ou `dict(s='texte', t='@mot', …)`. `n` = un objet du kit (`python3 scripts/objets.py <mot>`) ou une image PNG détourée de `proj/`. `image` = une photo de `proj/`, un objet du kit, ou un petit dessin d'écran : `page`, `texte`, `video`, `graphe`.

| Code | Scène | Ce qu'on voit | Réglages |
|---|---|---|---|
| K1 | `titre` | La phrase sort du flou, un trait fin se tire dessous | `objets=[O('sablier', x=.5, y=.8, s=230)]`, `trait=0` |
| K2 | `chapitre` | Un numéro géant qui s'efface, le titre, des photos floues aux coins | `n=1`, `petit='Partie'`, `images=[4 max]` |
| K3 | `parcours` | Des volets s'allument un par un | `items` (2 à 7, `image`), `actif=3` = combien s'allument |
| K4 | `carrousel` | Les cartes des parties défilent | `items` (`image`, `p='Partie 1'`) |
| K5 | `schema` | Une photo annotée à la main, flèches fines | `image`, `items=[dict(s='le cuir', vers=[.7,.8], xy=[.8,.85])]` (`vers` = point sur la photo, `xy` = place du mot) |
| K6 | `cles` | Des cubes de verre lumineux | `items` (2 à 6), `rassemble=1` = ils jaillissent du centre, `actif=1` = un seul allumé |
| K7 | `anneau` | Des images rondes tournent autour d'un objet ou d'un mot | `images`, `objet='boite-carton'` ou `mot='…'` |
| K8 | `colonnes` | Des colonnes de verre montent, la valeur compte | `items=[dict(v=12, p='12', s='Affiche')]`, `vrai=1` = hauteurs strictement proportionnelles |
| K9 | `seuil` | Des jetons montent et passent la ligne | `seuil='Le client écrit'`, `items=[dict(n=…, s=…, t='@mot')]` (2 à 4) |
| K10 | `jetons` | Des disques posés, longue ombre en diagonale | `items=[dict(n=…, s=…)]` (2 à 4) |
| K11 | `reseau` | Ce qui entre, le cœur, ce qui sort, des points voyagent | `coeur='telephone'`, `entrees`, `sorties`, `sort='@mot'` |
| K12 | `fenetre` | Une fenêtre, ses dossiers, le curseur clique | `nom`, `items` (2 à 8, `image`), `clic=1`, `clicT='@mot'`, `pastilles` |
| K13 | `recu` | Les lignes s'écrivent, le total tombe | `nom`, `items=[dict(s=…, p=…, accent=1)]`, `total`, `totalT` |
| K14 | `prix` | L'ancien prix est barré, le vrai arrive | `image`, `ancien`, `prix`, `prixT`, `pastille` |
| K15 | `phases` | La barre avance, chaque phase reçoit sa coche | `items` (2 à 4, `image`) |
| K16 | `courbe` | La courbe avance, la phrase en cours s'éclaire | `points`, `noms`, `texte`, `unite=' ventes'`, `finT` |
| K17 | `parts` | Une répartition en blocs | `items=[dict(p='60 %', s=…)]` (2 ou 3, du plus grand au plus petit) |
| K18 | `cible` | Un cadre trouve le sujet dans la photo, une flèche le nomme | `image`, `boite=[x, y, l, h]`, `mot`, `t0` ; plusieurs : `cibles=[…]` |
| K19 | `cinema` | Photo plein écran assombrie, phrase en escalier, arc fin, nom | `image`, `cote` (`gauche` = sujet à gauche, `droite`, `centre`), `arc=[x, y, rayon]`, `nom`, `role`, `nb=1` |
| K20 | `citation` | Les mots d'un côté, la personne de l'autre | `qui='homme-presente'` ou un PNG détouré, `source` |
| K21 | `visage` | La personne filmée ; une moitié s'assombrit pour le texte | `video='moi.mp4'` ou `image`, `cote` (`gauche`, `droite`, `bas`), `items`, `carte='graphe'`, `nb=1` ; phrase sans texte : `legende=False` |
| K22 | `mur` | Un mur d'images défile derrière la phrase | `images` (5 ou plus), `paysage=1` |
| K23 | `collage` | Noir et blanc découpé, contour de couleur, mot géant derrière | `sujet='femme-telephone'`, `mot`, `motT` |
| K24 | `eclats` | Un mot seul, l'un remplace l'autre | `items=['Montrer', 'Rassurer']` |
| K25 | `compte` | Le chiffre et ses petits carrés | `n=5`, `sur=7`, `nom='jours'` |

**La vidéo de la personne** (`visage`) : mets-la dans `proj/`. Si c'est elle qui parle, son image reste calée sur sa voix toute seule (sa voix = `voix_finale.wav`, même début que la vidéo). `debut=12.5` montre un autre passage.
**Chiffres, avis, citations** : seulement les vrais de la personne. Sinon, écris « exemple » à l'écran.

## Les fonds (`fond=` pour toute la vidéo, `th=` pour une scène)
| Code | Fond | Pour |
|---|---|---|
| K26 | `rideau` : barres de lumière verticales | ouverture, chapitres |
| K27 | `nuages` : nuit et lueurs douces | mot seul, schéma, émotion |
| K28 | `charbon` : gris foncé, grille à peine visible | chiffres, listes, vidéo longue |
| K29 | `creme` : blanc chaud, formes floues dans deux coins (`deco='arcs'`, `'vague'`, `'ronds'` ou `''`) | conseils, produit, prix |
| K30 | `blanc` : blanc et grille fine | interface, explication |
| K31 | `plein` : la couleur de la marque, rayons doux | prix, appel à l'action (une seule fois) |

Deux ou trois fonds par vidéo, pas plus.

## Les passages (`tr=`)
| Code | Passage | Effet |
|---|---|---|
| K32 | `zoom` (par défaut) | on avance dans l'image, elle se floute, la suivante arrive nette |
| K33 | `lumiere` | la scène se ramasse en un point de lumière, puis un éclair doux : pour un chapitre ou un prix |
| K34 | `glisse` | la suivante pousse par la droite |
| K35 | `plonge` | la caméra plonge vers la suivante |

`coupe` = coupe franche. Deux sortes de passages au plus par vidéo.

## Pièges
- `✗ la phrase dit…, la voix dit…` : la phrase du build doit suivre `voix.txt` mot à mot.
- Une scène de moins de 1,2 s ne se lit pas : regroupe-la avec la suivante, ou mets `eclats`.
- Un carton vide au début d'une scène : avance ce qu'il doit montrer (`prixT`, `t='@mot-0.3'`).
- `visage` avec un gros plan : `decale=.05` pour moins zoomer.
