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
- **Studio** : `fond='nuages'`, `acc` doré ou la couleur de la marque, `eclats` (un mot à la fois), `tourne` de loin puis de près. 15 à 20 s. Il faut une photo détourée du produit.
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
- Pas de bouton sous la vidéo ? Mets `bouton='Écris-nous sur WhatsApp'` et `fleche=0`.

## À respecter
Le prix, l'ancien prix, la remise et la garantie viennent de la personne. Pas d'ancien prix si le produit n'a jamais été vendu à ce prix. Pas de faux avis, pas de fausse urgence. Un chiffre inventé porte le mot « Exemple ».
