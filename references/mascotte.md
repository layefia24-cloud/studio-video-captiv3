# Ton personnage (mascotte) : le créer, le découper, l'animer, le faire parler

Le kit ne contient aucun personnage : chacun crée le sien. Sans personnage, les vidéos marchent aussi, la mise en page se recentre.
Il peut y en avoir un ou plusieurs (un vendeur et sa cliente, un animal, un robot, un objet qui parle).

## 1. Guider la personne (pose ces questions en un seul message)
- Qui est-ce ? (homme, femme, animal, robot, objet), son âge, son caractère.
- Sa tenue et ses couleurs, celles de la marque si possible. Un détail qu'on reconnaît tout de suite (bonnet, lunettes, tablier).
- Le style qu'elle imagine. Exemples pour l'aider, sans rien imposer : dessin animé 3D, dessin plat 2D, pâte à modeler, réaliste.
- Où elle le crée : ChatGPT ou Gemini. Puis donne-lui les textes ci-dessous déjà remplis avec ses réponses.

Elle a déjà un personnage ? Garde-le : saute le message 1 et joins son image à la première planche.
Un personnage inventé, pas la copie d'un personnage connu ni d'une vraie personne qui n'a pas donné son accord.

## 2. Les textes à copier dans ChatGPT ou Gemini
**Message 1, le personnage :**
> Crée un personnage original pour mes vidéos : [un jeune vendeur de fruits souriant, bonnet bleu, tablier orange], style [ton style : dessin animé 3D, dessin plat 2D…].
> Une seule image, de face, de la tête à la taille, bras le long du corps, bouche fermée, fond uni magenta #FF00FF, sans ombre et sans texte.

Quand le personnage plaît, continuer **dans la même conversation**, une planche par message.

**Message 2, planche 1 :**
> Garde exactement ce personnage : même visage, même coiffure, même tenue, mêmes couleurs, même style.
> Fais une planche carrée de 9 poses, en grille de 3 colonnes et 3 lignes, dans la plus grande taille possible. Dans chaque case : le personnage de face, de la tête à la taille,
> entier, à la même taille, bouche fermée. Laisse un grand espace vide entre les poses : personne ne touche son voisin ni le bord.
> Fond uni magenta #FF00FF partout, sans ombre, sans cadre, sans ligne, sans texte, sans numéro.
> Les 9 poses dans l'ordre : 1 bras croisés, 2 explique avec les deux mains, 3 réfléchit avec la main au menton, 4 pouce levé, 5 visage sérieux,
> 6 montre le haut du doigt, 7 montre la gauche de l'image, 8 montre la droite de l'image, 9 salue de la main.

**Message 3, planche 2 :** le même texte, avec ces poses :
> 1 surpris, 2 très joyeux les bras levés, 3 en colère, 4 triste, 5 rit, 6 a peur, 7 hausse les épaules, 8 dit stop avec la main, 9 dit chut avec le doigt.

**Message 4, planche 3 :** le même texte, avec ces poses :
> 1 tient un téléphone, 2 tient des billets, 3 a une idée le doigt levé, 4 fait un cœur avec les mains, 5 lève le poing de victoire, 6 applaudit,
> 7 dit oui, 8 dit non avec le doigt, 9 dit au revoir de la main.

**Message 5, pour le faire parler (facultatif) :**
> Garde exactement ce personnage. Une image large avec 3 fois la même pose, côte à côte : de face, il explique avec les deux mains. Rien ne change sauf la bouche :
> 1 bouche fermée, 2 bouche à moitié ouverte, 3 bouche grande ouverte. Même taille, même position, grand espace entre les trois. Fond uni magenta #FF00FF, sans ombre ni texte.

Une planche réussie ressemble à `references/exemple-planche-mascotte.jpg` (un robot d'exemple, à montrer à la personne ; il ne sert pas de mascotte par défaut).
Cela fait 27 poses. Personnage rose, violet ou rouge vif : demander un fond **vert #00FF00** à la place du magenta.
Elle télécharge les images en taille d'origine (pas une capture d'écran) et les envoie toutes ensemble.
Une pose ratée ou un visage qui change : redemander cette planche seulement.

## 3. Découper
```bash
python3 $S/scripts/mascotte.py poses planche1.png planche2.png planche3.png --out videos/proj/mascotte
python3 $S/scripts/mascotte.py bouche bouches.png --pour mains --out videos/proj/mascotte      # il parle dans la pose « mains »
```
**Regarde `controle.jpg` avant la suite** : une pose entière par image, sous le bon nom, sans reste de fond.
- Le compte n'est pas bon : `--grille 3x3`. Les poses sont dans un autre ordre : `--noms bras_croises,mains,…`.
- Deux poses se touchent, une main est coupée, le visage change : c'est l'image qu'il faut refaire, dis-le à la personne.
- Il peut parler dans plusieurs poses : une planche de bouches par pose, avec `--pour <pose>`. Garde alors la même pose pendant qu'il dit la phrase.

Noms, dans l'ordre des trois planches : `bras_croises mains pensive pouce serieuse montre_haut montre_gauche montre_droite salut`,
`surprise joie colere triste rire peur doute stop chut`, `telephone argent idee coeur bravo applaudit oui non fin`.

## 4. Animer
Dès que `proj/mascotte/` existe, `ecrire(…)` met le personnage dans la vidéo : il respire, rebondit à chaque pose et parle en suivant le volume de la voix.
Une pose qui n'existe pas est remplacée par la plus proche.
```python
B(2, 'panel', 'mains', [card(…)], gestes=[[2.9, 'montre_haut'], [3.8, 'pouce']])   # change de pose sans changer de scène
B(5, 'dark', 'awa/surprise', […])      # plusieurs personnages : proj/mascotte/awa/, proj/mascotte/moussa/ ; un seul à l'écran à la fois
B(8, 'black', 'mains', […], mascot=False)   # pas de personnage dans cette scène
ecrire(…, mascotte=False)                   # pas de personnage dans cette vidéo
```
| Moment | Pose |
|---|---|
| Ouverture, affirmation | `bras_croises`, `salut` |
| Question, secret | `pensive`, `doute`, `chut` |
| Problème, mise en garde | `serieuse`, `triste`, `peur`, `stop`, `non` |
| Explication | `mains` (il parle), `montre_haut` vers la carte affichée au-dessus |
| Prix, commande | `argent`, `telephone` |
| Résultat, fin | `pouce`, `bravo`, `joie`, `fin` |

La bouche s'ouvre selon le volume de la voix (3 positions) : ça suit bien une voix off, ce n'est pas une synchronisation lettre par lettre.
Compte gratuit : rien n'est gardé d'une conversation à l'autre. Dis à la personne de mettre ses planches dans les fichiers de son projet.
