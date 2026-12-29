# Famille « Affiche vivante » (codes D1 à D73) : objets détourés, grands titres, caméra qui voyage

Moteur : `scripts/affiche.html`. Aide au montage : `scripts/affiche_lib.py`. Objets : `scripts/objets`. Vignettes : `vignettes/D*.jpg`. Exemples complets : `exemple-affiche.py` (papier) et `exemple-affiche-nuit.py` (sombre et couleurs), `exemple-affiche-magazine.py` (élégant : beauté, mode, maison, restaurant), `exemple-affiche-bonhomme.py` (conseil, formation, service), `exemple-affiche-personnages.py` (une histoire jouée par les personnages).
Format **9:16**, sans visage. Le style : une idée par scène, un objet en photo avec son ombre, un titre en escalier (petit, géant, noir), très peu de couleurs.

## Quand le choisir
Conseil, pub d'une marque ou d'un service, histoire en étapes, « 3 questions à te poser », annonce d'offre. Pour montrer une application en 3D, prends plutôt la famille C.

## Fabriquer la vidéo
1. **Voix** (facultative) : comme les autres vidéos, `<dossier>/affiche/` contient `voix.txt`, `voix_finale.wav`, `work/words.json` et `build.py`. Sans voix : `Affiche()` et un temps `t=` par scène, les phrases s'écrivent au rythme de la lecture.
2. **`build.py`** : une ligne par phrase.
```python
import sys; sys.path.insert(0, '<studio>/scripts')
from affiche_lib import *
F = Affiche('work/words.json', acc='#f0642b', acc2='#0d4aa6', fond='papier', coin='etoile', marque=dict(nom='Ma Marque', site='mamarque.com'))
F.scene('Ta marque / a besoin / *d’histoire,* / +pas de bruit.+', objets=[O('megaphone', y=.66, s=820, couleur=1)])
F.scene('Avant de parler, / demande-toi / +à qui, pourquoi, où.+', 'autour', objet=O('ampoule', s=620), items=[dict(s='À qui ?', t='@qui'), dict(s='Pourquoi ?', t='@pourquoi'), dict(s='Où ?', t='@où')], tr='monte')
F.ecrire('../proj/affiche.json')
```
3. **Contrôle** : dans `proj/`, `node <studio>/scripts/render.mjs --engine affiche.html --config affiche.json --stills 0.8,2.1,4 --out t`, et regarde chaque scène.
4. **Tout en une commande** : `python3 <studio>/scripts/rendu_gratuit.py <dossier> affiche`. Si elle s'arrête, relance la même : elle reprend.

## Écrire le titre
`/` = à la ligne. Texte simple = petit. `*géant*` (gris dégradé), `+gros noir+`, `#couleur de la marque#`, `=surligné=`, `[encadré avec le curseur]` (D2), `~barré~` (D3), `^en contour^`, `_italique_`, `{étiquette noire}`, `&écrit à la main&` (D51 : 2 à 4 mots, sans majuscules partout).
Trois lignes au plus, un seul mot géant. `legende=False` : la voix parle mais rien ne s'écrit. Pour toute scène : `y` (hauteur du titre, 0 à 1), `x`, `aligne='gauche'`, `large`, `gros`, `entree='vague'` (D17).

## Les objets : `O('nom', …)`
396 illustrations réalistes (qualité photo, fond transparent) sont déjà dans le kit. **Jamais d'emoji ni d'autocollant** : ça fait amateur. Cherche d'abord ici. Pour une photo de décor qui manque : règles Pinterest dans `conseils-premium.md`.
```
python3 scripts/objets.py restaurant livraison              # par métier, idée ou objet
python3 scripts/objets.py beaute --planche work/choix.jpg   # tout voir en une image, puis la regarder
```
Droits : `scripts/objets/LICENCES.txt` (usage commercial libre).
- `x`, `y` : le centre (0 à 1) ; `s` : taille en pixels ; `r` : angle ; `t` : son moment (`'@mot'`).
- `couleur=1` : garde ses couleurs. Sans ça, il est en noir et blanc (le plus élégant : **un seul objet en couleur par vidéo ou par scène**). `couleur='marque'` : les objets orange du kit (boutique, caddie, ebook, cadeau, bulle, etiquette, graphique, dossier, tshirt…) prennent la couleur `acc` de la marque. Les signes (valide, croix, attention, fleche-haut, eclair, flamme, courbe-hausse, medaille-or…) gardent toujours leurs couleurs.
- Un grand objet au centre (700 à 900) et 1 à 4 petits objets autour (220 à 300) avec `zoom=1`, chacune sur son mot : l'image se remplit sans se charger.
- Arrivée : `de='gauche'`, `'droite'`, `'haut'`, `'bas'`, `'coin'`, ou `zoom=1`, ou `tour=1` (D35 : montre, trophee, colis, telephone).
- `dessous=1` : le titre passe devant lui. Sans ça, c'est l'objet qui passe devant le titre. `flou=6` : au loin. `sort=` : il s'en va.
- **Ton propre produit** : `O('i/monproduit.png', …)`, une photo détourée (PNG transparent) dans `proj/i/`.

## Réglages de la vidéo : `Affiche(…)`
`fond` : `papier`, `blanc`, `nuit`, `couleur` (= `acc`), `couleur2` (= `acc2`) ; par scène : `th='nuit'`. `acc`, `acc2` : les deux couleurs de la marque. `police` : rien (Montserrat), `'moderne'`, `'serif'` (italique élégant), `'magazine'` (D51 : le plus chic, les lettres se posent et s'effacent une à une). `couleurs=True` : tous les objets en couleur. `marque=dict(nom, logo, site)` : en haut et en bas de chaque scène (`marque=0` dans une scène pour la cacher).
`coin` : `etoile` (ou tout autre objet), `feuille`, `equerre`, `zigzag`, `''` = rien. `derriere='MOT'` : mot fantôme géant au fond. `motif` : `lignes`, `points`, `croix`.
`ombre` : `fenetre` ou `feuilles` (D45, fonds clairs), `soie` (D46, fond nuit). Autres coins : `asterisque` (D47), `origami` (D48), `courbes` (D49), `fleur` et `soleil` (D50). Tout se règle aussi par scène ; `''` = rien.
`trait` (D53, scène `affiche`) : `pinceau`, `fil`, `cercle`, `fils` ; `traitY` = hauteur, à caler sur l'objet ; `traitCouleur`.

## Les scènes
| Code | Scène | Réglages |
|---|---|---|
| D1 | `affiche` | `objets=[O(…), …]` |
| D4 | `teles` | `items=[dict(p='petit', s='Mot', t=…)]` : 2 ou 3 télés |
| D5 | `faisceau` | `objet` (`loupe` par défaut, ou `megaphone`, `lampe`…), `yc` hauteur |
| D6 | `marches` | `items=[dict(s, t, accent)]` : 2 à 4 marches |
| D7, D9 | `autour` | `objet`, `items=[dict(p, s, t, xy=[x, y])]` : 2 à 6 mots courts ; `cercle=1` trace le cercle, `angle` par mot |
| D8 | `loupe` | `passe=[[temps, x, y], …]` le trajet, `zoom` |
| D10 | `accolade` | `items`, `bout=dict(p, s, t)` : le mot où tout se rejoint |
| D11 | `voyage` | `etapes=[dict(phrase, objets, t, xy=[colonne, ligne])]` : 3 à 6 étapes, la caméra suit les pointillés |
| D12 | `bandes` | `items=[dict(s, t, accent)]` : jusqu'à 5 |
| D13 | `bascule` | `gauche=dict(s, objet)`, `droite=dict(s, objet)`, `penche` (moment), `vers='droite'` |
| D14 | `ruban` | `objet`, `col` |
| D15 | `pastille` | `objet`, `col` |
| D16 | `verre` | `items=[dict(s, t)]` : 2 à 4 boutons (fond nuit conseillé) |
| D18 | `manege` | `objet`, `images=[…]` : 6 à 9 photos |
| D19 | `classeur` | `images=[…]`, `couleurs=1`, `fin` (moment de la dernière) ; la première image de la liste est celle du dessus |
| D20 | `cercles` | 2 ou 3 `items`, `uni` (moment), `coeur='mot'` (sinon une coche) |
| D21 | `ciseaux` | `garde='…'`, `jette=['…', '…']`, `coupe` (moment) |
| D22 | `podium` | 3 `items` dans l'ordre 1, 2, 3 ; `objet` posé en haut |
| D23 | `deplie` | `nom`, `items=['…']` (jusqu'à 5), `ouvre` |
| D24 | `zero` | `mot`, `plonge` (la caméra passe dans le trou ; la scène suivante en `tr='zoom'`) |
| D25 | `lot` | `objet`, `saute` (moment) |
| D26 | `tampon` | `img` ou `objet`, `mot`, `tampon` (moment) |
| D27 | `fleche` | `mot`, `trace` (moment) |
| D28 | `sol` | `objet` ou une liste |
| D29 | `bouton` | `mot`, `clic` (moment) |
| D30 | `contact` | `nom`, `logo`, `petit`, `slogan`, `bouton`, `items=['site', 'téléphone']` |
| D31 | `ailes` | `objet` (billets par défaut), `part` (moment de l'envol) |
| D32 | `foule` | `objets` au-dessus de la foule |
| D33 | `calendrier` | `de`, `a`, `nom='Jour'`, `fin` |
| D34 | `ardoise` | `items=[dict(s, t)]`, `objet='bloc'` pour une feuille blanche |
| D52 | `echo` | `mot`, `col`, `objets` |
| D54 | `photo` | `image`, `objets` (débordent devant), `nb=1` noir et blanc, `soleil=0` sans l'étoile, `plein='bas'` ou `'haut'` |
| D55 | `bandeaux` | `images=[dict(p='i/photo.jpg', s='Mot')]` : 2 à 4 |
| D56 | `voile` | `image`, `voile='clair'`, `'couleur'` ou sombre, `y` pour ne pas cacher le sujet |
| D57 | `viseur` | `items=[dict(n='objet' ou 'i/produit.png', s='mot', t)]` : 3 à 6 |
| D58 | `mots` | `items=['mot', dict(s, t='@mot')]` : 3 à 5, avec `legende=False` si la voix dit la phrase |
| D59 | `croquis` | `dessin='…'` (ou une liste de `dict(n, x, y, s)`) : reflechir, megaphone, ampoule, fusee, fleur, panier, cible, maison, argent, livre, telephone, main |
| D60 | `bonhomme` | `pose='…'` (liste plus bas), `femme=1`, `miroir=1` (regarde de l'autre côté), `mot` ou `image` à écrire sur ce qu'il tient, `qui=[dict(pose, femme, x, s, de)]` pour 2 ou 3 personnes, `panneau=dict(p='VENTES', s=0, de=48)` avec `montre`, `pose='serre'` + `tetes=['TOI','MOI']` pour la poignée de main |
| D61 | `relie` | `mot`, `items=[dict(n, s)]` : 4 à 6 |
| D62 | `boucle` | `objet` au centre, `items=[dict(n, s)]` : 3 à 6 |
| D63 | `chaine` | `items=[dict(n, s)]` : 3 à 5 mots courts |
| D64 | `cases` | `items=['…']` : 3 à 5, la dernière en couleur |
| D65 | `volet` | `avant`, `apres` = `dict(s, objet, items)` ou `dict(s, image)` ; `bouge` (arrivée), `fin` (le volet recouvre l'avant) |
| D66 | `releve` | `objet`, `etiquette`, `items=['600 vues', '12 ventes']` (les chiffres montent) |
| D67 | `recherche` | `mot` tapé, `items` propositions, `choix` = numéro cliqué (0 = la première) : 4,5 s au moins |
| D68 | `tableau` | `items=[dict(p, s)]` deux chiffres, `barres=[…]`, `noms=[…]`, `nom` |
| D69 | `chiffre` | `nombre`, `mots=['ERREURS', 'PAR JOUR']`, `objets` |
| D70 | `valide` | `mot`, `coche` (moment) |
| D71 | `profil` | `nom`, `bio`, `logo` ou `initiales`, `compteurs=[[27, 'vidéos', 3]]` (fin, nom, départ), `images` : 3 à 6 |

## Les personnages (D60)

Des silhouettes noires en costume, à la tête en bloc, déjà animées : le bras se lève, il marche, il court, il tape au clavier. Les accessoires (sac, mégaphone, parapluie, marche) prennent la couleur `acc`. Choisis la pose qui **joue la phrase**, et change de pose à chaque scène.

- Homme (41) : repos, pense, inquiet, bras-croises, hausse, bravo, saute, montre, presente, idee, pouce, salue, stop, annonce, telephone, appel, filme, micro, touche-ecran, panneau, pancarte, explique, jumelles, loupe, marche, court, monte, porte, porte-devant, livre, pousse, tire, mallette, sacs, billets, parapluie, ordi, bureau, reflechit-assis, decourage, tend.
- Femme en longue jupe (22), avec `femme=1` : repos, pense, inquiet, bras-croises, hausse, bravo, montre, presente, idee, pouce, salue, annonce, telephone, appel, filme, micro, panneau, livre, marche, sacs, ordi, tend.
- On peut écrire (`mot='…'`, ` / ` pour aller à la ligne) ou mettre une photo (`image='i/x.jpg'`) sur : porte, porte-devant, livre, pousse, panneau, pancarte, explique, touche-ecran. `tete='1'` écrit sur la tête.
- marche, court, mallette : il entre en marchant. `avance=80` le fait continuer d'avancer (pixels par seconde).
- En image fixe, dans n'importe quel style : `O('homme-pense')`, `O('femme-sacs')`, ou `python3 scripts/objets.py --copier proj/i homme-pense` (PNG transparent). Tout voir : `python3 scripts/objets.py personnage --planche work/p.jpg`.

## Les passages : `tr=`
`fouet` (D36, par défaut), `chevron` (D37), `blocs` (D38), `anneaux` (D39), `bande` (D40), `iris` (D41), `pellicule` (D42), `vrille` (D43), `pousse` et `monte` (D44), `recul` (D72 : part de tout près puis recule, parfait pour la **première scène**), `diagonale` (D73), `flou`, `zoom`, `eclair`, `coupe`.

## Ce qui fait la différence
- **Un seul fond et deux couleurs** par vidéo, des fonds simples. Pas de dégradé de plusieurs couleurs.
- **Peu de mots** : 2 à 6 par scène, et de l'air autour de l'objet.
- Une scène toutes les 2 à 3 s. `voyage` peut durer 8 s : il bouge tout le temps.
- **Des passages variés**, mais pas tous : `fouet`, `pousse` et `monte` pour le rythme, un passage fort (`chevron`, `anneaux`, `iris`, `pellicule`) toutes les 4 ou 5 scènes, quand on change d'idée.
- Le style magazine : `ombre='fenetre'`, passages `flou` surtout, un `pousse` ou un `iris` de temps en temps. Une vidéo = un seul décor de coin, deux au plus.
- Tableaux, profils et relevés : les vrais chiffres du client, ou écris « exemple » à l'écran.
- Pas de musique : les bruitages sont posés tout seuls.
- Chiffres, avis et noms : seulement des vrais.
