# Les 4 styles « Pub » : Offre, Preuve, Studio, Histoire

Pour un produit, un service, une formation ou une personne qui se présente. Moteur `studio.html` (réglages : `studio.md`). Marche avec un compte gratuit (`rendu_gratuit.py`).

| Style | L'idée | Modèle |
|---|---|---|
| **Pub Offre** | les raisons, le prix, le bouton (tout ce qui suit) | `exemple-pub-offre.py` |
| **Pub Preuve** | on voit la demande, le travail se fait, puis le résultat | `exemple-pub-preuve.py` |
| **Pub Studio** | fond noir, lumière dorée, le produit tourne, très peu de mots | `exemple-pub-studio.py` |
| **Pub Histoire** | un personnage vit le problème, trouve la solution, puis l'offre | `exemple-pub-histoire.py` |

Les quatre finissent par la scène `offre`. Change l'histoire, les images, la couleur et l'ordre : deux clients ne doivent pas avoir la même vidéo.

- **Preuve** : `demande` (la phrase écrite), `pistes` (le travail), puis le résultat en grand (`tourne`, `cinema`, `telephone`). Marche aussi avec un service : le message du client, le travail, avant/après (`avantapres`). La demande et le résultat doivent être vrais.
- **Studio** : `fond='nuages'`, `acc` doré ou la couleur de la marque, `eclats` (un mot à la fois), le produit de loin puis de près. 15 à 20 s. Il faut deux belles photos du produit sur fond noir (`cinema`, `clair=1`), ou une photo détourée (`tourne`).
- **Histoire** : une phrase par étape (situation, problème, il cherche, il trouve, soulagement, offre). Personnages : `python3 scripts/objets.py homme` ou `femme`, ou les photos de la personne. L'histoire est inventée : ne la présente pas comme un vrai avis.

## Le look de Pub Offre
- **Une seule couleur**, celle de la marque (`acc=`). Fond crème (`sable`), noir (`encre`) et la couleur pleine (`plein` avec `deco='arcs'`), en alternance. Des arcs fins dans deux coins.
- **Un titre court en haut** : un mot fin, un mot fort en couleur (`titre='Juste / *ton téléphone*'`). Il résume la phrase, il ne la répète pas.
- **De petits sous-titres en bas**, mot à mot (`sous_titres=True`).
- **Au milieu, une vraie image** : le produit, un téléphone, une photo, des objets. Pour une personne qui se présente : sa photo détourée.
- Une nouvelle scène toutes les 1 à 2 s. Entre 25 et 45 s en tout.

## La construction de Pub Offre
| Moment | Ce qu'on montre | Scènes utiles |
|---|---|---|
| 0 à 4 s | ce que la personne veut, ou ce qu'elle rate | `telephone`, `cinema`, `eclats` |
| la preuve | le vrai résultat | `mur`, `carrousel`, `avantapres`, `visage` |
| 2 ou 3 raisons | un grand numéro, puis une image par raison | `numero`, puis `schema`, `compare`, `titre` avec `~mot barré~` |
| ce qu'on reçoit | tout ce qui est compris | `jetons`, `liste`, `recu` |
| l'offre | le produit, le prix, la garantie, le bouton, la flèche | `offre` |

L'écran du bouton reste **au moins 3 s**.

## Les deux scènes propres aux pubs
- `numero` : `n=1`. Il lui faut une demi-seconde de voix au moins : écris « Première raison », pas « Un ».
- `offre` : `image` (objet du kit ou PNG détouré), `prix`, puis si besoin `ancien`, `reduc`, `note`, `garantie`, `garantie2`, `bouton`, `fleche=0` (sans flèche). Temps : `barreT`, `prixT`, `garantieT`, `boutonT`.
- `photo='i/gateau.jpg'` à la place de `image` : une vraie photo dans un cadre, au-dessus du prix (`cadre='50% 80%'` choisit la partie visible). `cinema` avec `clair=1` garde la photo lumineuse ; `y=.17` met le titre en haut.
- Pas de bouton sous la vidéo ? Mets `bouton='Écris-nous sur WhatsApp'` et `fleche=0`.

## Des images qui donnent envie
**La photo du produit fait la pub.** Prends d'abord celles de la personne. Sinon, cherche sur Pinterest (`images_web.cjs pinterest "strawberry cake luxury photography" gateau`, voir `conseils-premium.md`), regarde la planche et garde les 3 ou 4 plus belles : lumière douce, fond propre, produit net, en plein écran.
- Les objets du kit servent de petits détails, jamais de produit principal (gâteau, plat, parfum, bijou…).
- Écarte une image avec un filigrane, une signature, du texte ou une autre marque. Les photos appartiennent à leurs auteurs : dis à la personne de mettre les siennes si elle en a.
- Regarde chaque image en grand avant le rendu : si elle ne donne pas envie, change-la.

## À respecter
Le prix, l'ancien prix, la remise et la garantie viennent de la personne. Pas d'ancien prix si le produit n'a jamais été vendu à ce prix. Pas de faux avis, pas de fausse urgence. Un chiffre inventé porte le mot « Exemple ».
