# Questions du brief, sous forme de formulaire

L'utilisateur répond en touchant des choix, jamais en tapant de longues réponses.

## Comment poser les questions
1. **Outil de questions à choix** (AskUserQuestion, s'il est disponible) : 1 à 4 questions par écran, 2 à 4 options par question, **ta recommandation en premier** avec « (recommandé) » dans son libellé, une courte description par option. L'utilisateur peut toujours écrire « Autre ».
2. Plus de 4 questions : fais plusieurs écrans à la suite, les plus importantes d'abord. Ne repose jamais une question dont la réponse est déjà dans le brief.
3. **Sans cet outil** : un mini-formulaire numéroté en une seule fois, options en lettres, recommandation marquée ★, et la consigne « Réponds en une ligne, par exemple : 1A 2C 3B 4A ». Si l'utilisateur répond « ok » ou « comme tu veux », prends toutes les recommandations.
4. Après les réponses, demande seulement les **ressources** à joindre (photos, logo, vidéo, voix), en une liste courte.
5. **Si `marque.json` existe** (la marque ou `clients/<nom>/marque.json`), saute toutes les questions dont il a la réponse (couleurs, logo, voix, style, sous-titres, fin, formats). En **mode express** (`express.md`), il n'y a qu'une question : « Je lance ? », avec le script.

## Première question, toujours : le type de vidéo
Si le brief ne le dit pas clairement, commence par cette question seule, puis adapte tout le reste (questions, styles proposés, ressources demandées) à la réponse.

| Type | Pour qui | Familles de styles à proposer (montre les vignettes) | Ressources à demander |
|---|---|---|---|
| **Face caméra avec motion design** | créateurs, influenceurs, coachs qui se filment | Reels : L1 + L2 + L4 + L17 (★), L13 / L14 (variantes couleur), A2, A3, A5, un effet X derrière la personne (X1–X16) ou le style objets illustrés (O1–O6) ; YouTube 16:9 : **K, Studio premium** (★ : K21, K2, K8, K16), P1 + P2 + P8 + P10 ; courte haut de gamme : K21, K19, K18, K14 | la vidéo filmée (verticale ou 16:9) |
| **Sans visage éducative** | ceux qui ne veulent pas se montrer, formations, explications, contenus quotidiens | **Dynamique avec mascotte** (★ pour les vidéos courtes du quotidien : skill `videos-educatives-dynamiques`), **Studio premium K** (★ pour une longue 16:9 ou un ton haut de gamme : K1, K5, K10, K11, K15), éditorial crème E (E2 + E3 + E5 + E9 + E15), motion design B (B4, B12, B13, B14, B15), texte plein écran P8 | un personnage détouré ou les poses de la mascotte, le logo, les captures et photos des outils cités |
| **Mascotte** | marques ou créateurs qui ont un personnage à la place d'un visage | **Dynamique avec mascotte** (★, skill `videos-educatives-dynamiques` : la mascotte en bas, scènes qui changent toutes les 1,5 à 2 s, identités, fin « commente MOT » avec récompense) | 5 poses de la mascotte sur fond transparent (bras croisés, mains jointes, pensive, pouce levé, sérieuse) |
| **Démo d'interface (application ou site web)** | SaaS, applications, boutiques en ligne, formations en ligne | Stageshow SS (★), téléphone E11, cartes d'interface L2, A10, B10, B18 | captures d'écran ou enregistrement de l'écran, liste des étapes à montrer |
| **Pub en motion design (produit ou service)** | e-commerçants, entreprises, prestataires | Produit : P3 sans visage (★, photo dans un cadre + pastilles), P9, P16, B9, B16, E11, **dynamique e-commerce** (vidéo courte sans visage avec mascotte, vraies photos du produit, une identité par bénéfice, fin « commente MOT pour recevoir le lien » : skill `videos-educatives-dynamiques`) ; haut de gamme : K5, K9, K13, K14 ; Service : K3, K15, K11, E3, E4, E5, P17 ; appel à l'action L17 ou E15 | photos du produit ou du service, logo, l'offre exacte (prix seulement s'il est donné) |

**Pour le style, montre d'abord les 18 noms** (`catalogue-styles.md` et ses deux images) : la personne choisit librement. Le tableau ci-dessus sert seulement si elle demande un conseil.

Les couleurs du style s'adaptent toujours à la marque de la personne (logo, couleurs, ou image de sa vidéo) : demande-les (question 8 bis) et applique-les avec `palette.py` (`"ed"` pour l'éditorial crème, `"palette"` pour les autres styles).

## Bien se comprendre (le plus important)
Le but : que la personne dise **exactement** ce qu'elle aime et ce qu'elle n'aime pas, et que tu ne fabriques rien sur une supposition.

1. **Dès le premier message**, invite-la à envoyer du contenu d'inspiration, sans obligation : « N'hésite pas à m'envoyer des vidéos, captures ou liens qui t'inspirent : le kit peut recréer presque n'importe quelle vidéo d'animation, de motion design, de démo ou de tutoriel. » Si elle en envoie, regarde-les en entier et dis-lui ce que tu y vois (rythme, effets, couleurs, typo) avant de proposer quoi que ce soit (`references/remake.md`).
2. **Ce qu'elle aime, ce qu'elle n'aime pas** : pose ces questions à choix (choix multiple), en plus de sa réponse libre si elle veut préciser.

| # | Question | Choix (★ = recommandé) |
|---|---|---|
| G1 | Quel rythme te plaît ? | Dynamique, un changement chaque seconde ★ · Très rapide, coupes franches · Posé et élégant |
| G2 | Qu'est-ce que tu aimes voir ? (plusieurs choix) | Gros titres animés · Cartes et interfaces qui apparaissent · Personnage ou mascotte · Chiffres et compteurs |
| G3 | Qu'est-ce que tu ne veux surtout pas ? (plusieurs choix) | Trop de texte à l'écran · Trop d'effets qui fatiguent · Musique trop forte · Couleurs qui ne sont pas les miennes |
| G4 | Une vidéo, un compte ou un détail que tu aimes particulièrement ? | J'envoie une inspiration ★ · Je décris avec mes mots · Rien de précis, propose-moi |

   Si une réponse est vague (« un truc stylé », « comme d'habitude »), demande un exemple ou propose 2 ou 3 choix concrets avec les vignettes du look book.
3. **Récapitulatif avant de fabriquer** (après toutes les questions, avant tout rendu) :
   > Ce que j'ai compris : tu aimes … · tu ne veux pas … · la vidéo fera … s, au format …, avec … Tu valides ou tu corriges ?
4. **Dans le même message**, dis-lui quoi faire à la livraison :
   > Quand je t'envoie la vidéo, regarde-la en entier, puis dis-moi précisément ce qui te plaît et ce qui ne te plaît pas, avec le moment (« à 0:08, trop lent », « la fin, parfait »). Je corrige exactement ça.
5. **À chaque retour**, reprends ses mots en liste (garder / changer), corrige seulement ça, et rappelle-lui de regarder la nouvelle version en entier.

Après la réponse, propose **3 options de style adaptées** (la recommandée en premier, avec sa vignette), puis pose les autres questions de la banque.

## Banque de questions (prends celles qui manquent, dans cet ordre)
| # | Question | Options habituelles |
|---|---|---|
| 1 | Pour qui est la vidéo ? | Ma propre page · Mon entreprise / ma boutique · Un client (freelance) |
| 2 | Quel format ? | Vertical 9:16 (Reels, TikTok) ★ · 16:9 (YouTube) · Les deux |
| 3 | Quelle durée ? | 15–20 s · 30–45 s ★ · 60 s et plus |
| 4 | Avec ou sans visage ? | Face caméra (vidéo fournie) · Sans visage, motion design ★ · Mélange |
| 5 | Quel but ? | Éduquer puis présenter l'offre ★ · Vendre directement · Faire connaître |
| 6 | Quelle voix ? | Voix IA féminine ★ · Voix IA masculine · Ma voix enregistrée · Sans voix (texte) |
| 6 bis | Quelle voix IA ? (après le script, voir `SKILL.md` § 4, étape 1) | 3 ou 4 **voix prêtes** du kit qui collent au genre, à la langue, à l'accent et au ton voulus (`tts.py --liste-voix`, échantillons `voix-pretes/*.mp3` à faire écouter), ta recommandation en premier · Autres voix (6 échantillons de `tts.py --catalogue` sur son texte) |
| 6 ter | Vidéo d'inspiration envoyée : que garder ? | S'inspirer du style et l'adapter à ma marque ★ · Copier fidèlement les animations |
| 7 | Quel style ? (montre les vignettes) | 3 styles du look book adaptés au sujet, avec leur code |
| 8 | Quel appel à l'action ? | Mot-clé en commentaire ★ · Lien en bio · Message WhatsApp |
| 8 bis | Quelles couleurs ? | Celles de mon logo ★ (tirées avec `palette.py`) · Je donne mes codes couleur · Celles du style |
| 9 | Combien de versions ? | 1 · 2 versions à comparer ★ |
| 10 | Quelles images as-tu ? | Photos du produit · Logo · Captures d'écran · Aucune (scènes texte) |

Pour la question 7, montre la vignette de chaque style proposé (`vignettes/<code>.jpg`) avant ou avec la question.


## Questions du script (après le type de vidéo)
| # | Question | Choix (★ = recommandé) |
|---|---|---|
| S1 | Le but de la vidéo ? | Faire écrire sur WhatsApp ★ · Faire commenter · Faire acheter · Faire s'abonner |
| S2 | Le ton ? | Conversationnel, comme à une amie ★ · Expert posé · Énergique · Humour |
| S3 | Quel hook garder ? | A (★ le mieux noté) · B · C — avec la phrase, le texte écran et le visuel de chacun |
| S4 | Quelle fin ? | Choix A ou B en un mot ★ · Question miroir · Prendre position · Mot-clé en commentaire (seulement si tu envoies vraiment quelque chose) · Défi |
