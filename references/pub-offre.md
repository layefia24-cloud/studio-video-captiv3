# Style « Pub » : une vidéo qui vend une offre

Pour un produit, un service, une formation ou une personne qui se présente. Moteur `studio.html` (réglages : `studio.md`). Modèle à copier : `exemple-pub-offre.py`. Marche avec un compte gratuit (`rendu_gratuit.py`).

## Le look
- **Une seule couleur**, celle de la marque (`acc=`). Fond crème (`sable`), noir (`encre`) et la couleur pleine (`plein` avec `deco='arcs'`), en alternance. Des arcs fins dans deux coins.
- **Un titre court en haut** : un mot fin, un mot fort en couleur (`titre='Juste / *ton téléphone*'`). Il résume la phrase, il ne la répète pas.
- **De petits sous-titres en bas**, mot à mot (`sous_titres=True`).
- **Au milieu, une vraie image** : le produit, un téléphone, une photo, des objets. Pour une personne qui se présente : sa photo détourée.
- Une nouvelle scène toutes les 1 à 2 s. Entre 25 et 45 s en tout.

## La construction
| Moment | Ce qu'on montre | Scènes utiles |
|---|---|---|
| 0 à 4 s | ce que la personne veut, ou ce qu'elle rate | `telephone`, `cinema`, `eclats` |
| la preuve | le vrai résultat | `mur`, `carrousel`, `avantapres`, `visage` |
| 2 ou 3 raisons | un grand numéro, puis une image par raison | `numero`, puis `schema`, `compare`, `titre` avec `~mot barré~` |
| ce qu'on reçoit | tout ce qui est compris | `jetons`, `liste`, `recu` |
| l'offre | le produit, le prix, la garantie, le bouton, la flèche | `offre` |

L'écran du bouton reste **au moins 3 s**.

## Les deux scènes de ce style
- `numero` : `n=1`. Il lui faut une demi-seconde de voix au moins : écris « Première raison », pas « Un ».
- `offre` : `image` (objet du kit ou PNG détouré), `prix`, puis si besoin `ancien`, `reduc`, `note`, `garantie`, `garantie2`, `bouton`, `fleche=0` (sans flèche). Temps : `barreT`, `prixT`, `garantieT`, `boutonT`.
- Pas de bouton sous la vidéo ? Mets `bouton='Écris-nous sur WhatsApp'` et `fleche=0`.

## À respecter
Le prix, l'ancien prix, la remise et la garantie viennent de la personne. Pas d'ancien prix si le produit n'a jamais été vendu à ce prix. Pas de faux avis, pas de fausse urgence. Un chiffre inventé porte le mot « Exemple ».
