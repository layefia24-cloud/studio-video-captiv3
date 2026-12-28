---
name: videos-educatives-dynamiques
description: Fabriquer des vidéos courtes 9:16 très dynamiques sans visage, avec ou sans personnage (mascotte), pour l'éducatif (challenge IA, astuces, listes d'outils, skills et agents) et l'e-commerce (produit, offre). Elles contiennent des vraies images et preuves, l'identité de chaque outil, la photo des personnes citées, une voix IA vérifiée, des sous-titres surlignés et une fin « commente MOT » avec le mot en très grand et ce qu'on reçoit. À utiliser pour « fais la vidéo du jour », « vidéo éducative », « vidéo avec la mascotte », « refais cette vidéo dans mon style », « vidéo produit sans visage ».
---

# Vidéos éducatives dynamiques (sans visage, mascotte, e-commerce)

Le moteur est celui du kit STUDIO CAPTIV (`<studio>` = le dossier `studio-video-captiv3`) :
- rendu : `scripts/dyn.html` ;
- éléments : `scripts/dyn_lib.py` ;
- méthode détaillée : `references/dynamique.md` ;
- modèle complet : `references/exemple-dynamique.py`.

Lis `references/dynamique.md` avant la première vidéo de la session.

## Ce qu'on veut voir (le niveau attendu)
- **Très très dynamique et mouvementé** : une nouvelle scène toutes les 1,5 à 2 s, chacune déclenchée par un mot de la voix (`t('mot')`). La caméra bouge à chaque scène (zoom, glissé, petite rotation) et un « whoosh » marque chaque changement. Une scène qui dure plus de 3 s reçoit un nouvel élément.
- **Complète en illustrations et en preuves** :
  - les vraies images de ce dont on parle : captures des pages GitHub, du site ou de l'appli (`images_web.cjs`), images fournies par l'utilisateur, photos du produit ;
  - les vrais chiffres (étoiles, prix) ;
  - un exemple inventé est toujours marqué « Exemple ».
- **Une identité pour chaque skill, agent ou outil** : `persona(emo='🦥', name='Ponytail', role='le dev senior paresseux', r=20)`, en grand quand on le présente. Une liste (« onze skills, chacun son travail ») devient une grille de petites identités (`r=6` à `9`).
- **La photo des personnes citées**, au moment où leur nom est dit : `persona(img='gens/hormozi.jpg', name='Alex Hormozi', role='Offres', r=21)`. Photo carrée recadrée sur le visage, environ 480 px.
- **Le personnage de l'utilisateur en bas, s'il en a un** (`references/mascotte.md` : création avec ChatGPT ou Gemini, découpe, bouche qui parle), qui change de pose avec les scènes. Jamais deux fois le même visage à l'écran : l'avatar de la carte d'abonnement est le badge « IA ». Aucun texte sur un visage.
- **Sous-titres mot à mot surlignés**, mots-clés dans une boîte. Pas de musique.
- **Palettes** `neon` et `terra`, en alternance d'une vidéo à l'autre.

## Le script
1. Le hook en premier.
2. Le rappel du jour du challenge (« N'oublie pas : on est toujours au deuxième jour du challenge vingt et un jours pour maîtriser l'IA et ses secrets »). Demande le numéro du jour, ne le devine pas.
3. Le corps, puis la fin en deux temps : « Abonne-toi et regarde les autres vidéos du challenge. Et commente mot pour recevoir les cinq skills (le lien, les onze prompts…) tout de suite, si t'es abonné. »
4. Vérifie le texte : `python3 <studio>/scripts/ig_fr.py detect voix.txt` doit passer.
5. Pas de faux témoignage ni de faux nom.

## La voix et la prononciation
1. Génère la voix avec la voix du kit : `python3 <studio>/scripts/voix_studio.py voix.txt --voix-prete captiv_femme_pub --sortie voix_finale.wav`. Lance d'abord VoiceStudio (`bash outils/voicestudio/demarrer.sh`).
2. Contrôle « cri » : `python3 <studio>/scripts/voix_cri.py voix_finale.wav`. Si une zone est signalée, lance `bash <studio>/scripts/calme.sh voix_finale.wav`, puis contrôle de nouveau.
3. Mots minutés : `python3 <studio>/scripts/prepare.py voix_finale.wav --audio-only --words --out work`, puis `python3 <studio>/scripts/aligne.py <dossier>` (les mots exacts du script) et `python3 <studio>/scripts/recale_fin.py <dossier>` (les vrais temps de la fin).
4. **Prononciation du mot à commenter** :
   - Dans `voix.txt`, il est écrit en minuscules (« commente photo »). Les capitales sont lues de travers : « PHOTO » a donné « peu d'auto », « SKILLS » a donné « skiller ».
   - Lis la transcription de la fin, que `recale_fin.py` affiche. Si le mot n'est pas reconnu (« clone » entendu « Claude »), change la tournure (« commente clone, comme un clone d'appli, … »), régénère et relis.
   - Pour changer seulement la fin d'une voix validée : `bash <studio>/scripts/fin_voix.sh <dossier> nouvelle_fin.wav`, avec le texte de la nouvelle fin dans `nouvelle_fin.txt`.

## Le montage (`build.py`)
```python
from dyn_lib import *
W = mots('<dossier>/work/words.json', corr={'ia': 'IA'})
t = T(W); mot_cta(W, t)          # mot à commenter affiché en MAJUSCULES
b = [B(0, 'dark', 'bras_croises', [photo('pin/hook.jpg', y=.18, w=.36), big('Le hook', y=.41, size=6.2, box=True)]), ...]
fin, tf = fin_recompense(t, 'MOT')
b.append(B(t('Abonne') - .1, 'black', 'pouce', [follow(.6, y=.2), days(2, y=.38, r=3, title='')]))
b.append(B(t('commente') - .2, 'dark', 'pouce', [comment('MOT', y=.27, type=.3)]))
b.append(B(tf, 'black', 'pouce', recompense('MOT', [dict(t='Le lien', icon='🔗'), dict(t='11 skills', icon='📦')], tf, y=.1, sous='les 11 skills, en DM'), flash=True))
cfg = ecrire('<dossier>/proj/MOT.json', 'neon', W, b, fin=fin, cles=[...])
# couleurs de la marque (si marque.json) : python3 <studio>/scripts/marque.py appliquer marque.json <dossier>/proj/MOT.json
bruitages(cfg, '<dossier>/proj/MOT_sfx.json')
```
- **Les 3 dernières secondes au moins** : le mot en très grand et des cartes illustrées de ce qu'on reçoit. Donne des noms de carte courts (10 lettres environ).
- `y=.2` en `terra` et `y=.1` en `neon`.
- `at=` est toujours un temps absolu de la vidéo (`t('mot')`), jamais relatif à la scène.
- Attention aux préfixes : `t('Abonne')` trouve aussi « abonnement », `t('trouve')` trouve aussi « trouver ». Donne le numéro d'occurrence : `t('Abonne', 2)`.
- Zones libres :
  - `neon` : éléments entre y = 0,1 et 0,42, sous-titres vers 0,45 ;
  - `terra` : éléments entre y = 0,15 et 0,55, tête de la mascotte vers 0,62.

Rendu : `bash <studio>/scripts/dyn_rendu.sh <projets> <nom>`, qui fait le son, les bruitages, la vidéo, `qa.py --rythme dynamique` (12/12 attendu), les planches de revue et le contrôle des zones sûres (`zones_sures.py`).

Pressé ou plusieurs vidéos d'un coup : mode express (`references/express.md` du kit). Après la revue, `livrer.py` sort tous les formats de `marque.json`, les `.srt` et la couverture.

## Revue avant chaque envoi
Regarde **toutes** les planches (4 images par seconde), puis quelques images en taille réelle, surtout la fin. Vérifie :
- aucun texte ni sous-titre sur un visage ou sur une photo de personne ;
- les identités et les photos sont grandes et lisibles (`r` ≥ 15 quand elles sont seules) ;
- rien ne sort de l'écran ;
- aucun nom de carte n'est coupé ;
- le bandeau « en DM » ne cache ni les cartes ni les sous-titres ;
- aucune scène ne reste vide plus de 0,5 s ;
- le mot à commenter est bien entendu dans la transcription et s'affiche en MAJUSCULES.
- aucun texte à lire sous l'interface de Reels, TikTok ou Shorts (planche `zones_<nom>_planche.jpg`) ;
- en 4:5, 1:1 et 16:9 (`_revue/` de la livraison) : rien de coupé, titre et appel lisibles.

## Variantes
- **Éducative sans visage** (astuces, tutoriels, listes d'outils, veille du challenge IA) : tout ce qui précède. Un personnage peut remplacer la personne.
- **Mascotte** : la même chose pour une marque qui a son personnage. Ses planches de poses passent par `mascotte.py` (`references/mascotte.md`).
- **E-commerce (produit ou offre, sans visage)** :
  - les vraies photos du produit (`photo`, `shot`) ;
  - une identité par bénéfice ou par usage (`persona` avec emoji) ;
  - le prix barré seulement s'il est donné (`dict(k='price', …)`) ;
  - des avis seulement s'ils sont réels.
  - Fin : « commente MOT pour recevoir le lien (le prix, le catalogue) tout de suite », avec en récompense les photos du produit ou le lien de commande.
  - Pour une pub avec bouton d'achat, utilise plutôt la scène `ombres` du kit (`references/ombres.md`).

## Règles de la maison
- Pas de musique.
- Les fichiers de voix clonée (`voix_off_*`) ne sont jamais commités tant que la personne n'a pas confirmé le consentement de la voix.
- Aucun identifiant de modèle d'IA dans les livrables ni dans les commits.
- Ne télécharge pas de modèle de détourage ou de retouche (LaMa, rembg) : l'utilisateur l'a refusé.
- Les livraisons vont dans le dossier de travail, puis sont envoyées à l'utilisateur après la revue.
