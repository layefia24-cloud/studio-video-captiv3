# Style « dynamique » : contenus quotidiens non publicitaires

C'est le style par défaut des **2 à 3 vidéos par jour** qui construisent l'audience (veille « Challenge IA », astuces, listes d'outils), quand il n'y a ni produit à vendre ni bouton d'achat à la fin.

## À quoi ça ressemble
- La mascotte est en bas de l'écran. Elle change de pose à chaque scène, avec un léger mouvement et un petit rebond. Elle est seule : jamais deux mascottes, ni deux fois le même visage à l'écran en même temps.
- Les sous-titres s'affichent mot à mot. Le mot dit est en couleur pleine, les mots déjà dits sont atténués. Les mots-clés sont dans une boîte avec des poignées de sélection.
- En haut, une interface animée change toutes les 0,5 à 1 s : cartes numérotées qui se retournent, avant/après avec volet, fenêtre de chat qui tape, liste qui se coche, réseau d'applis, terminal, compteur, courbe, tampon.
- La fin est toujours la même :
  1. la carte de profil, dont le bouton « S'abonner » se fait toucher, avec la grille du challenge ;
  2. le mot-clé se tape dans la case de commentaire, sur un clavier AZERTY ;
  3. les notifications de messages s'empilent.
- Pas de musique. La voix et des bruitages discrets suffisent.

## Les deux palettes, à alterner d'une vidéo à l'autre
| Palette | Fonds | Sous-titres | Pour |
|---|---|---|---|
| `neon` | noir, accent vert citron lumineux | au milieu (sous l'interface) | outils, codes, « secret », tech |
| `terra` | terracotta / crème / anthracite en coupes franches | en haut | listes de projets, méthodes, finances |

Change de fond à chaque scène (`bg`) : c'est la coupe franche qui donne le rythme.

## La mascotte
- Les poses sont dans `references/mascotte/` : `bras_croises`, `mains`, `pensive`, `pouce`, `serieuse`.
- Copie ce dossier dans `proj/mascotte/`.
- Choisis la pose selon le sens de la phrase :

| Moment de la phrase | Pose |
|---|---|
| Ouverture, affirmation | `bras_croises` |
| Question, secret | `pensive` |
| Mise en garde, prix | `serieuse` |
| Explication | `mains` |
| Résultat, fin | `pouce` |

- Pour une nouvelle pose : un autocollant sur fond blanc pur se découpe le long de son contour blanc. Ne télécharge pas de modèle de détourage.

## Le script : challenge 21 jours
Chaque vidéo quotidienne fait partie du **challenge « 21 jours pour maîtriser l'IA et ses secrets »**. Demande le numéro du jour, ne le devine pas : plusieurs vidéos peuvent partager le même jour.

Ordre du script :
1. **Le hook**, en premier, sans « Challenge IA. » devant.
2. Une ou deux phrases, puis le rappel du jour : « N'oublie pas : on est au premier jour du challenge vingt et un jours pour maîtriser l'IA et ses secrets. » Si une autre vidéo du même jour est déjà sortie : « on est toujours au premier jour ».
3. Le corps.
4. La fin, toujours en deux temps : « Abonne-toi et regarde les autres vidéos du challenge. Et si t'es déjà abonné, commente MOT pour recevoir le lien / le guide / les prompts. »

À l'écran :
- au rappel du jour : `big('JOUR N')` et `days(N)` (grille des 21 jours : jours passés cochés, jour en cours qui pulse) ;
- à « Abonne-toi » : `follow(...)`, la carte de profil dont le bouton « S'abonner » se fait toucher ; l'avatar est un badge « IA », jamais le visage de la mascotte, qui est déjà à l'écran ;
- au commentaire : `comment(...)` et `notifs(...)`.

## Les vraies images
Montre ce dont on parle avec de vraies images, pas seulement des interfaces dessinées.

**Images envoyées par la personne** (logos, icônes des réseaux) : utilise-les en premier.

**Dépôt GitHub, skill, site d'un outil** : capture-les toi-même avec `scripts/images_web.cjs`.
- `node images_web.cjs page <url> page.png` donne la page en format téléphone, en thème sombre.
- `node images_web.cjs section <url> "Install" install.png 400` donne une section du README : installation, liste des skills.
- `shot(...)` affiche une capture haute qui défile dans un cadre.

**Illustrations** (graphiques, bureau, studio, agenda) :
1. `node images_web.cjs pinterest "<requête>" <nom>` donne une planche numérotée.
2. Regarde la planche et choisis.
3. `node images_web.cjs telecharger <nom> 3,7 <dossier>` télécharge les images choisies.
4. Affiche-les avec `photo(...)`, ou en haut d'une carte avec `card(..., img=...)`.

Règles :
- pas de visage de tiers : prends des objets, des écrans, des mains ;
- un site qui bloque les robots (par exemple l'aide d'OpenAI) : n'insiste pas, prends l'image envoyée par la personne ;
- une page qui demande un compte (claude.ai, réglages de ChatGPT) : ne te connecte pas, dessine l'interface avec `chat`, `lst` ou `term`.

## Fabriquer
1. **Script** : comme pour toute vidéo non publicitaire (pack `ig-*`, `ig_fr.py hook / beats / human / detect`, voir SKILL.md, étape 2).
2. **Voix** : `voix_studio.py voix.txt --voix-prete captiv_femme_pub`, puis `voix_cri.py`.
3. **Mots minutés** :
   - `prepare.py voix_finale.wav --audio-only --words --out work`.
   - Recale ensuite les mots du script sur ces temps (orthographe du script, pas celle de la transcription).
4. **Config** : un `build.py` par vidéo, qui utilise `scripts/dyn_lib.py`.
   - **Mots** : `mots(...)` lit les mots minutés.
     - `fusions=` recolle « slash clean up » en `/cleanup`.
     - `corr=` corrige l'affichage, par exemple `ChatGPT`.
   - **Repères** : `t('mot', n)` donne le début de la n-ième occurrence d'un mot.
     - `n=-1` donne la dernière occurrence.
     - Les élisions sont ignorées : `t('installer')` trouve « l'installer ».
   - **Scènes** : `B(t, fond, pose, [éléments], flash=True)` crée une scène.
     - Éléments : `big`, `card`, `wipe`, `pill`, `app`, `lst`, `chips`, `stamp`, `chat`, `comment`, `notifs`, `photo`, `shot`, `days`, `follow`.
     - Autres éléments, à passer en `dict(k=...)` : `network`, `dash`, `docs`, `brand`, `chart`, `term`, `counter`, `price`, `repo`.
   - **Réglages communs à tous les éléments** :
     - `at` : apparition ;
     - `until` : disparition sèche ;
     - `out` : sortie en fondu ;
     - `sc` : agrandir ;
     - `x` / `y` : position en fraction de l'écran ;
     - `w` : largeur.
   - **Fin** : `fin_cta(t, 'MOT', notifs=3)` donne la durée et l'heure de la première notification.
   - **Écriture** : `ecrire(...)` écrit le config. `bruitages(cfg, path)` place les bruitages d'après les éléments.
   - Modèle complet : `references/exemple-dynamique.py`.
5. **Rendu** : `bash scripts/dyn_rendu.sh <dossier> <nom>`. Il enchaîne :
   1. son à -14 LUFS, voix allongée jusqu'à la fin, bruitages ;
   2. rendu avec `render.mjs --engine dyn.html` ;
   3. `qa.py --rythme dynamique` ;
   4. planches de revue à 4 images par seconde.

## Revue (avant chaque envoi)
Regarde toutes les planches, puis quelques images en taille réelle.

Points qui ont posé problème et qu'il faut vérifier :
- Aucun texte sur le visage d'une photo ou de la mascotte : un tampon va sur le vêtement, une pastille au-dessus de la tête.
- Les éléments qui ont `sc` ne doivent pas sortir de l'écran : réduis `w` en même temps.
- Une scène ne reste jamais vide plus de 0,5 s : mets un élément dès le début de la scène, puis le suivant avec `at`.
- La fin ne dépasse pas la dernière notification de plus de 1,4 s : au-delà, le contrôle « silence » échoue.
- Un chiffre inventé pour illustrer (chances, prix) est marqué « Exemple ».
- Les notifications de fin restent neutres (« Nouveau commentaire », « Nouveau message ») : pas de faux témoignage, pas de faux nom de client.
