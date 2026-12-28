# Famille « Cinéma » (codes C1 à C45) : pubs et lancements d'application, sans visage

Moteur : `scripts/cine.html`. Aide au montage : `scripts/cine_lib.py`. Vignettes : `vignettes/C*.jpg`. Exemples complets : `exemple-cinema-voix.py` (pub avec voix, 21 scènes) et `exemple-cinema-appli.py` (lancement d'application, bruitages seulement) et `exemple-cinema-silence.py` (C32 à C45, sans voix, avec des phrases à lire).
Format : **9:16**. Le style : une idée par phrase, une scène toutes les 1 à 2,5 s, du vrai relief (téléphones, cartes et ordinateur en 3D), une petite légende grise qui s'écrit mot à mot, puis **le mot-clé en très grand** lettre par lettre.

## Quand le choisir
- **Pub d'un produit, d'une formation, d'un service** : une voix raconte, chaque phrase a sa scène (C1 à C24).
- **Lancement ou démo d'une application, d'un site, d'une boutique en ligne** : peu ou pas de voix, des couleurs vives, des écrans qui bougent, des bruitages (C25 à C31).
- **Effets forts et passages** pour les deux (C32 à C45).
On peut mélanger les deux.

## Fabriquer la vidéo
1. **Voix** : écris `voix.txt`, génère la voix, puis transcris-la : `work/words.json` (liste `[mot, début, fin]`). Range tout comme pour les vidéos dynamiques : `<dossier>/film/` contient `voix.txt`, `voix_finale.wav`, `work/words.json` et `build.py`. Vérifie qu'aucun mot n'a été avalé. Sans voix : `Film()` et un temps `t=` dans chaque scène (la phrase, si tu en mets une, s’écrit au rythme de la lecture ; `attend=0.5` la retarde), ou `Film(estime='texte')` pour des temps de lecture estimés.
2. **Images** dans `<dossier>/proj/i/` : photos du client, ou photos libres (crédite l'auteur). Jamais le visage d'une personne sans son accord.
3. **`build.py`** : une ligne par phrase.
```python
import sys; sys.path.insert(0, '<studio>/scripts')
from cine_lib import *
F = Film('work/words.json', acc='#f5911e')          # acc = couleur de la marque
F.scene('Ton client fait défiler *vidéo après vidéo.*', 'espace', mots=['Vidéo 1', 'Vidéo 2', 'Vidéo 3'], arrive='@vidéo~2')
F.scene('Aujourd’hui, tu écris *une phrase,*| et Claude s’occupe *du montage.*', 'demande', app='Claude', texte='Fais ma vidéo', clic='@phrase+0.25', site=site)
F.ecrire('../proj/film.json')                            # écrit aussi ../proj/film_sfx.json (bruitages calés)
```
4. **Contrôle** : dans `proj/`, `node <studio>/scripts/render.mjs --engine cine.html --config film.json --stills 0.8,2.1,4 --out t` et regarde chaque scène.
5. **Tout le reste en une commande** : `python3 <studio>/scripts/rendu_gratuit.py <dossier> film` (vidéo par morceaux, voix, bruitages, contrôle `qa.py`, planches). Si la commande s'arrête, relance la même : elle reprend.

**Dans une phrase** : `*mot-clé*` = en très grand ; `|` = la légende repart à zéro. Les phrases doivent reprendre les mots de la voix, dans l'ordre.
**Dans un réglage de temps** : `'@mot'` = quand ce mot est dit ; `'@mot~2'` = la 2e fois dans la scène ; `'@mot+0.3'` = 0,3 s après ; `'@mot>'` = quand il finit.
**Réglages communs** : `th` (fond : `blanc creme points nuit noir code degrade photo pop ciel`), `fond` (une couleur), `tr` (entrée : `fouet cote zoom flou flash coupe`), `legende=False` (pas de texte), `capY` (hauteur du texte, 0 à 1), `t` (début, sans voix).

## Les scènes
| Code | `F.scene(…, 'nom')` | Réglages |
|---|---|---|
| C1 | `code` | `lignes` (texte, ou `dict(s=, i=retrait, t0=, t1=)`), `num` (1er numéro), `oy` (hauteur), `legende=False`. Couleurs : `b[bleu] o[accent] v[vert] r[rouge] g[gris] c[ciel] x[géant]`. Une ligne dite par la voix se tape au rythme des mots (`dit=True` si elle commence par un signe, `dit=False` si la voix ne la dit pas) |
| C2 | `espace` | `mots` (la caméra traverse la file), `arrive` (moment où elle s'arrête) |
| C3 | `mosaique` | `texte` (« 150 »), `imgs` (15 photos ou plus), `cols` (finesse), `y`, `arrive` |
| C4 | `code` + `terminal` | `terminal=dict(s='v[Vidéo prête]', t=)` : le panneau monte sous le code |
| C5 | `demande` | `app`, `texte` (la demande), `clic`, puis le résultat : `site=dict(nom, menu, titre, sous, bouton, apres, img, cartes=[[img, titre, sous]])` ou `img` ; `presse` (le doigt touche le bouton) |
| C6 | `armee` | `a` et `b` : ce qu'on voit avant et après (`dict(g='▶', bg=)` ou `dict(img=, plein=1)`), `flip` (la vague les retourne), `arrive` |
| C7 | `viseur` | `img`, `clic` (la photo), `recul`, `mur` (images des autres téléphones) |
| C8 | `photo` | `img`, ou `film=[images]` + `ips` (vraie vidéo découpée en images), `flash` (un moment, ou plusieurs `[2.1, 2.4, 2.7]` = rafale), `tirage=1` (photo tirée posée de biais) |
| C9 | `lampe` | `img`, `allume` (moment), `lx` (position de la lampe, 0 à 1) |
| C10 | `cadre` | `img`, `boite=[x, y, l, h]` (0 à 1, autour du sujet), `serre` |
| C11 | `ligne` | `mots=[dict(s=, t=)]` : le mot sort de la ligne |
| C12 | `egal` | `items=[dict(g='💡', t=, bg=)]`, `signe` (`'='` par défaut, `''` pour aucun), `taille` |
| C13 | `ordi` | `ecrans=[dict(img=, t=)]`, `recul` |
| C14 | `chute` | `texte`, `mots`, `tombe` : la phrase s'écroule |
| C15 | `retourne` | `site` ou `img`, `flip`, `code=[lignes]`, `plonge` (on entre dedans) |
| C16 | `code` + `faute` | dans une ligne : `faute=dict(x=début, n=longueur, vers='texte corrigé', t=)` et `fixe=1` |
| C17 | `plan` | `site`, `dessine` (fin du tracé), `remplit`, `aides=['Claude', 'Image']` (noms des curseurs) |
| C18 | `appli` | `url`, `titre`, `sous`, `label`, `valeur`, `unite`, `plein` (moment où tout est rempli), `lignes=[[titre, sous, img]]`, `col` |
| C19 | `ligne` + `ouvre` | `ouvre=dict(img=, t=)` : la ligne s'écarte et découvre l'image |
| C20 | `badge` | `g` ou `img`, `nom`, `sous`, `pied` ; mets `capY=.68` |
| C21 | `epingle` | `auteur`, `texte`, `lien`, `clic` |
| C22 | `seul` | `img`, `masque` (PNG détouré du sujet) ou `sujet=[x, y, l, h]`, `isole` |
| C23 | `code` + `cases` | `cases=dict(n=5, t0=, t1=)` : jours ou étapes qui se remplissent |
| C24 | `fiche` | `g` ou `logo`, `lignes=[…, dict(s=, gros=1), dict(s=, col='acc')]` |
| C25 | `sort` | `ecran`, `bloc` (numéro de l'élément qui sort), `sort` (moment), `range` (il rentre) |
| C26 | `pop` | `lignes` (titre géant sur 1 ou 2 lignes, qui monte de derrière le téléphone), `temps=[…]` (moment de chaque ligne), `ecrans=[dict(t=, ecran=, couleur=)]` |
| C27 | `pastilles` | `ecran`, `items=[dict(s=, g=, bg=)]`, `tombe` |
| C28 | `logo` | `nom`, `g` (emblème) ou `img`, `sous`, `col` |
| C29 | `pile` | `items=[dict(s=petit texte, t=titre, g=, bg=)]`, `choisi=dict(i=, t=)` |
| C30 | `demoapp` | `ecrans`, `gestes=[dict(t=, sur=bloc, vers=écran, effet='monte')]`, `zooms=[dict(t=, sur=bloc, z=1.5)]` (`z=1` pour reculer) |
| C31 | `duo` | `ecrans` (deux), `part` (les téléphones repartent). **Boucle parfaite** : 1re scène `pose=1`, dernière scène les mêmes `ecrans` avec `boucle=1` : la fin retombe sur la première image |
| C32 | `mot` | `texte`, `balaye=[couleur, couleur]` (la couleur traverse le mot), `plonge` (moment où la caméra entre dans une lettre : la scène suivante commence dans cette couleur, avec `tr='coupe'`), `col`, `taille` |
| C33 | `annees` | `mots` (jours, années, prix qui montent et s’éloignent), `grand` (le dernier, géant), `arrive` |
| C34 | `passe` | `ecrans` (deux), `de` et `a` (numéro du bloc dans le 1er puis dans le 2e écran), `sort`, `passe`, `pose` (moments), `fonds=[couleur 1, couleur 2]` |
| C35 | `rentre` | `ecran`, `bloc` (numéro du bloc `grand`), `rentre` (moment du recul), `seul` et `fond2` (couleurs avant et après), `suite=[dict(g= ou img=, bg=, t=, s=)]` + `nomBloc` (bloc `texte` qui change en même temps) |
| C36 | `discute` | `app`, `messages=[dict(moi=1, s=, t=), dict(s=, img=, t=)]`, `haut` (hauteur), `sombre=False` |
| C37 | `page` | `img`, `nom`, `menu`, `sur`, `titre`, `champs=[[nom, valeur]]` (2), `bouton`, `chiffres=[[valeur, nom]]`, puis `defile` (moment) et `bas=dict(titre=, cartes=[[img, titre, sous]])` |
| C38 | `signe` | `titre`, `montant`, `sous`, `nom`, `note`, `signe` et `fini` (moments), `bg` |
| C39 | `logo` + `cache=1` | `nom`, `g` ou `img`, `tuile` (couleur de l’emblème), `fond`, `sous` |
| C40 | `demoapp` + `effet` | dans un geste : `effet='plein'` (la couleur part du bouton et remplit l’écran, avec confettis) ou `effet='garde', de=, a=` (la ligne touchée reste et glisse à sa nouvelle place) |
| C41 | `mosaique` + `plonge` | `toi='Toi'` (la case colorée), `plonge` (moment où on y entre) |
| C42 | `code` + `recul` | `recul` (on recule : tout le fichier apparaît), `dessous=[lignes]` (sinon un exemple) ; dans une ligne : `ok=` (elle s’écrit en gris penché, puis prend ses couleurs à ce moment) |
| C43 | `armee` + `eteint` | `a=[…]` avec plusieurs faces mélangées, `avance=1` (on descend vers un téléphone), `eteint` (les lumières sautent) |
| C44 | `entree=` (toute scène avec un mot-clé) | `'arc'` (les lettres sautent par-dessus la légende), `'flou'` (géant et flou, puis net), `'serre'` (lettres écartées qui se rejoignent), `'colle'` (lettres superposées qui s’ouvrent), `'tombe'` (elles tombent et rebondissent) |
| C45 | `pastilles` + `flotte=1` | les pastilles flottent en grand, puis `tombe` dans le téléphone ; `vrac` (degrés de désordre) |

### Dessiner un écran (C25 à C31)
`dict(fond=, col=, blocs=[…])`, ou `dict(img='capture.png')` pour une vraie capture. Les blocs, de haut en bas :
`dict(k='titre', s=)` · `dict(k='grand', g= ou img=, h=)` · `dict(k='texte', s=, t=taille)` · `dict(k='carte', t=, v=, s=, g=, bg=, compte=0, t0=, t1=)` (le chiffre monte) · `dict(k='ligne', t=, s=, v=, img= ou g=)` · `dict(k='champ', t=, v=, t0=, t1=)` (se tape) · `dict(k='choix', t=, on=True ou moment)` · `dict(k='actions', items=[['＋', 'Produit']])` · `dict(k='btn', s=, charge=, fini=, bas=1)` (charge, puis devient une coche).
Un écran tient environ 5 blocs. Texte trop long = il est coupé : raccourcis-le.

## Les règles du style
- **1 à 2,5 s par scène** (5 s au plus, sauf une démo d'application pleine de gestes). Change de fond entre deux scènes : clair, sombre, photo.
- **Un seul mot-clé géant par scène**, deux au plus. Mets la fin de la phrase en mot-clé : c'est elle qu'on retient.
- **Relie les scènes** : un élément qui survit à la coupe (C34, C35, C40, C45) ou une couleur qu’on traverse (C32, C41) vaut mieux qu’une simple coupe. Une fois toutes les 3 ou 4 scènes suffit.
- Change aussi l’arrivée du mot-clé (`entree=`, C44) une scène sur trois.
- Alterne les effets : jamais deux fois le même code de suite.
- Garde un seul accent de couleur pour les pubs (C1 à C24) ; trois ou quatre couleurs vives pour les lancements (C25 à C31).
- Chiffres d'un écran inventé : écris « exemple ». Chiffres d'un client : les siens.
- Sons : seulement les bruitages écrits par `F.ecrire`, calés sur les gestes.

Photos des vignettes C : Pexels (Mikhail Nilov, FENG HE, MART PRODUCTION, Timur Weber, Света Задорина, Jakhongir Eshnazarov). Pour tes vidéos, mets tes propres images.
