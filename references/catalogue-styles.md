# Les 18 styles par leur nom

**« Montre-moi les styles »** : envoie les deux images `catalogue-styles-1.jpg` et `catalogue-styles-2.jpg` (dans ce dossier), puis demande seulement : « Lequel te plaît ? »

## Les règles
- **La personne choisit librement.** N'impose pas un style selon son métier, et ne réduis pas la liste. Tous les styles vont à tous les métiers.
- **« Aide-moi à choisir »** : là seulement, conseille. Demande si elle veut se montrer et ce que la vidéo doit faire (vendre, expliquer, faire connaître), puis propose un ou deux noms avec une phrase chacun.
- **Elle peut mélanger** : « Magazine, mais avec mes couleurs », « Pub Offre, avec ma mascotte ». Garde le style demandé et change ce qu'elle demande.
- Parle avec les **noms**, pas avec les codes ni les noms de fichiers.
- Si elle a déjà choisi, ne redemande pas. Si elle ne parle pas de style, montre les deux images avec tes questions.
- Garde son choix pour les vidéos suivantes, sauf si elle en change.

## Quoi utiliser
Lis seulement le guide du style choisi.

| Nom | Ce que c'est | Guide | Modèle à copier | Compte gratuit |
|---|---|---|---|---|
| **Pub Offre** | vendre une offre : raisons, prix, bouton | `pub-offre.md` | `exemple-pub-offre.py` | oui |
| **Pub Preuve** | la demande écrite, le travail, puis le résultat | `pub-offre.md` | `exemple-pub-preuve.py` | oui |
| **Pub Studio** | fond noir, lumière dorée, le produit tourne | `pub-offre.md` | `exemple-pub-studio.py` | oui |
| **Pub Histoire** | un personnage vit le problème, puis trouve la solution | `pub-offre.md` | `exemple-pub-histoire.py` | oui |
| **Affiche** | papier clair, grands titres, vrais objets | `affiche.md` | `exemple-affiche.py` | oui |
| **Nuit** | la même chose en sombre, avec une couleur vive | `affiche.md` | `exemple-affiche-nuit.py` | oui |
| **Magazine** | belles lettres, ombre de fenêtre, chic | `affiche.md` | `exemple-affiche-magazine.py` | oui |
| **Bonhomme** | des personnages à tête cube racontent | `affiche.md` | `exemple-affiche-bonhomme.py`, `exemple-affiche-personnages.py` | oui |
| **Cinéma** | téléphones et cartes en 3D : appli, site, boutique | `cinema.md` | `exemple-cinema-voix.py`, `exemple-cinema-appli.py` | oui |
| **Silence** | que des mots à lire, sans voix | `cinema.md` | `exemple-cinema-silence.py` | oui |
| **Rythme** | astuces et listes, ça change très vite | `dynamique.md` | `exemple-dynamique.py` | oui |
| **Douceur** | crème, lettres fines, calme | `editorial.md` | `exemple-editorial.json` | oui (1) |
| **Prestige** | sobre, une couleur ; avec ou sans la personne ; aussi en 16:9 | `studio.md` | `exemple-studio-court.py`, `exemple-studio-long.py` | oui |
| **Papier** | la personne en bas, des cartes blanches en haut | `ombres.md` | `exemple-ombres-9x16.json` | oui (1) |
| **Mascotte** | son personnage parle à sa place | `mascotte.md`, `dynamique.md` | `exemple-dynamique.py` | oui |
| **Objets** | des objets autour de la personne détourée | `codes.md` (O1 à O21) | `exemple-objets-illustres.json` | non (2) |
| **Décor** | le fond change derrière la personne | `../outils/facecam-premium/LISEZMOI.md` | dans ce dossier | non (2) |
| **Maison 3D** | un terrain ou un plan devient une maison | `../outils/maisons-3d/README.md` | dans ce dossier | non (2) |

(1) Écris `<dossier>/<nom>/config.json` à partir du modèle, avec `duration` ; pas de `build.py`. Les images citées vont dans `<dossier>/proj/`. Pour Papier, sors les images de la vidéo de la personne dans `<dossier>/proj/work/frames/` (`ffmpeg -i moi.mp4 -vf fps=30,scale=1080:-2 -q:v 4 …/%04d.jpg`), mets leur nombre dans `source.count`, et copie `words.json` dans `<dossier>/proj/work/`. Puis `rendu_gratuit.py <dossier> <nom>` comme d'habitude.
(2) Dis-le avant de commencer : « Ce style demande la version avancée de Claude. » Propose le plus proche : Papier ou Prestige pour Objets et Décor, Affiche pour Maison 3D.

**Elle dit seulement « une pub »** ? Montre les quatre Pub et laisse-la choisir.

**Mascotte** : elle n'en a pas encore ? `mascotte.md` donne les textes à copier pour la créer.
