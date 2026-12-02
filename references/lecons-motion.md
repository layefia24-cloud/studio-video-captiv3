# Leçons de montage : le motion design « dossier sombre » et la « toile blanche »

Étude image par image (planches toutes les 2 s sur 21 min, puis 8 à 10 images/s sur les passages clés, avec reanimate) d'une vidéo YouTube 16:9 qui décortique un style de Reels éducatifs très regardé, puis le refait avec une IA. Deux styles à apprendre : **le Reel 9:16** qu'elle analyse et **la vidéo 16:9** elle-même. On en garde les règles, jamais la marque, le visage ou les images de la personne étudiée.

## 1. Ce qui rend le style addictif (en chiffres)
- **Un changement toutes les 0,5 à 1 s** : un nouvel élément ou une nouvelle scène. Le regard n'a jamais le temps de quitter l'écran.
- **28 % de personne + texte, 72 % d'animation plein écran.** La personne revient surtout sur les **phrases de transition** (« Voilà les 3 choses à régler », « Lequel en premier ? ») pour « ramener » le spectateur, puis on repart en animation.
- **Ce qu'on montre raconte l'histoire** : chaque visuel fait un travail de narration (la foule = l'audience, l'entonnoir = les étapes, le cerveau = la psychologie). Un monteur qui fait seulement « joli » est remplaçable ; celui qui comprend le contenu ne l'est pas.

## 2. Les 5 règles de design (constantes dans toutes les scènes)
1. **Le cadre** : titre cinématique dans le tiers haut, animation au centre, personne en bas. Le spectateur voit en même temps ce qu'il va apprendre, l'image qui l'explique et la personne qui le dit.
2. **Le texte** : une seule police sans-serif, 6 à 7 mots, la phrase importante en bas, soulignée en rouge ; un mot peut passer en italique serif pour le relief.
3. **Les couleurs** : un fond gris très sombre **ou** blanc cassé, et **un seul accent** (rouge) réservé à l'objet focal, là où l'œil doit aller.
4. **Les fonds** : sombre = gris pointillé + vignette ; clair = blanc cassé, trame légère et grille qui s'efface au centre.
5. **Les formes** : ronds pour les profils et avatars, carrés arrondis partout, pilules pour l'emphase ; coins à 20 px (à l'échelle 1080), traits fins, look net et moderne.

## 3. Les 17 types de scènes et quand les utiliser
| # | Type | Quand | Code |
|---|---|---|---|
| 1 | Un objet réel au centre (document, produit) aux coins arrondis | montrer une vraie chose : crédibilité | M7 |
| 2 | Téléphone ou vidéo arrondie | parler d'un contenu, d'un style de vidéo | M8 |
| 3 | Avatars ou vignettes en cercle autour d'un objet | parler de créateurs, de plusieurs vidéos | M9 |
| 4 | Liste en rectangles arrondis ou entonnoir en chapitres | faire sentir la progression de la vidéo | M2, M20 |
| 5 | Boîte de script au centre, mots forts en couleur | storytelling, écriture, contenu | M10 |
| 6 | Courbes et chiffres, interface simple | progrès, croissance | M11, M12, M21 |
| 7 | Carte de profil type réseau social | marque personnelle, profils | M12 |
| 8 | Boîte de prompt d'IA ou document produit par l'IA | un prompt, un document construit | M13 |
| 9 | Pipeline d'éléments reliés par des traits | automatisation, système, parcours client | M5 |
| 10 | Éléments d'interface arrondis, l'option choisie qui brille | présenter des options | M14 |
| 11 | Foule d'icônes colorées selon la logique | l'audience et sa réaction | M3, M4 |
| 12 | Cerveau (objet réaliste) avec icônes autour | l'esprit, la psychologie du spectateur | M15 |
| 13 | Lignes circulaires avec personnes ou dessins | le lien entre un élément et le centre | M3, M9 |
| 14 | Feuille de route : points reliés par une ligne | storytelling, étapes | M5 |
| 15 | Calendrier | jours, mois, planning | M16 (ou `icon` calendar) |
| 16 | Illustration-métaphore (cible, route…) | une image mentale de l'idée | M15 |
| 17 | Carte de fin « commente le mot » + visuel du cadeau | appel à l'action | M24 |

En face caméra plein écran : grand mot en capitales sur la poitrine + petite ligne (M18).

## 4. Le style 16:9 de la vidéo elle-même (YouTube)
- **Hook** : 8 vignettes en 1 s (une toutes les 0,12 s), puis zoom flou vers une carte de profil dont le compteur d'abonnés monte de 0 au vrai chiffre en 2 s (M12), lent zoom avant, flou de sortie.
- **Toile blanche quadrillée** (M19) : les idées s'écrivent mot à mot à côté des objets ; le mot qui vient d'apparaître est bleu clair puis passe en noir ; le mot clé est dans une **boîte bleue**.
- **Chapitres** : pastilles numérotées 1 à 5 en dégradé bleu → violet → vert qui « tombent » au bout de fils (M20), puis la pastille seule à gauche + le titre du chapitre qui s'écrit.
- **Chiffres sur la personne** : personne décalée à droite, côté gauche assombri, anneau 28 % → 72 % qui se remplit (M21).
- **Mur de références** qui apparaît en vague, balayage bleu sur les cartes, puis la caméra file vers le haut (M22).
- **Annotations** : un exemple au centre, trois étiquettes reliées par des traits courbes (« titre en haut », « animations », « personne en bas ») (M23).
- **Transitions** : zoom flou (le plus fréquent), feuille blanche qui monte sur la personne pour passer au thème clair, fondu au noir pour revenir à la personne, carte minuscule qui grandit puis la caméra entre dedans.
- **Fin** : une seule action, « commente ».

## 5. La méthode pour apprendre N'IMPORTE QUEL style à l'IA (à appliquer avec le kit)
1. **Références** : 10 à 20 vidéos du style visé, dans un dossier.
2. **Planches** : `reanimate` (`frames.ts` + `sheet.ts`) transforme chaque vidéo en planches d'images.
3. **Tableau de décomposition**, une ligne par type de scène retrouvé dans plusieurs vidéos : **type de scène | design | animations | quand et pourquoi**. C'est ce tableau qui donne à l'IA les règles de design, les règles d'animation et la psychologie (où mettre quoi). Garde-le dans `style.md`.
4. **Traduction en moteur** : chaque type → un calque `motion` (ou `remake`, `short`…), écrit en config avec les couleurs de l'utilisateur.
5. **Document de plan, ligne par ligne** : pour chaque phrase du script, ce qu'on voit à l'écran (avec la référence visuelle). 15 minutes de plan rendent la vidéo 10 fois meilleure : c'est l'étape `guide.py` du kit.
6. **Fabrication scène par scène avec aperçus** (`render.mjs --stills`), validation, puis rendu complet.
7. **Feuille de sons** : chaque événement visible → un bruitage (`motion_sfx.py`), puis `sfx.py`.
8. **Contrôle côte à côte** avec la référence (`sheet.ts compare`).

## 6. Règles à retenir pour le kit
- Un changement visible toutes les 0,5 à 1 s pour un Reel « addictif » (1,5 à 3 s reste le minimum pour un style calme).
- Une couleur d'accent, un objet focal par scène.
- Retour à la personne sur chaque phrase de transition.
- Les visuels illustrent le sens de la phrase, pas seulement son mot-clé.
- Le plan ligne par ligne avant la fabrication, la feuille de sons après.
