# Scripts de pub captivants (hooks percutants · 5 phrases qui retiennent · format pub)

À lire avec `references/script-captivant.md` (CLAC, 5 frameworks, lock-in, corps, fin). Ce fichier ajoute ce qui est propre à une **vidéo publicitaire** (pub d'un produit, d'un service ou d'une formation, 30 à 60 s, un bouton à cliquer à la fin) : les 5 phrases qui retiennent, la structure d'une pub, le format du script à livrer et les contrôles.

Idée centrale : **les gens ne regardent pas une vidéo jusqu'à la fin parce que le montage est beau. Ils restent à cause de ce qu'on dit.** Le montage sert la phrase, pas l'inverse.

## 1. Les 5 phrases qui retiennent

| # | Phrase | Ce qu'elle fait | Où la placer | Modèle |
|---|---|---|---|---|
| 1 | **Montre le résultat d'abord** | Le spectateur sait où il va, donc il suit chaque étape jusqu'au résultat. | Hook (0-5 s) | « Voici [le résultat] que j'ai fait [avec quoi / en combien de temps]. » puis « Maintenant, je te montre comment. » |
| 2 | **Ce n'est pas A, ni B, c'est C** | Élimine les deux réponses évidentes : il reste pour découvrir le C. | Hook | « Pour [objectif], ce n'est pas [A], ni [B]. C'est autre chose. » |
| 3 | **Énonce une idée reçue, puis contredis-la** | Crée un désaccord : il reste pour savoir pourquoi. | Hook | « Tout le monde dit que [idée reçue]. C'est faux. » |
| 4 | **Relance en plein milieu** | Rattrape ceux qui allaient partir, au moment où l'attention baisse. | Vers 40 à 60 % de la vidéo, puis toutes les 15 à 20 s | « Mais il y a une meilleure façon. » · « Ou encore mieux… voici la meilleure. » · « Mais ce n'est pas le plus impressionnant. » · « Et la troisième, c'est celle qui compte le plus. » |
| 5 | **Pose une condition** | Rend l'information suivante indispensable : il reste pour savoir quoi. | Juste avant le conseil le plus important (souvent avant le CTA) | « Mais ça ne marchera pas si tu oublies ceci. » · « Seule condition : … » |

Règles :
- **Une seule condition par vidéo**, gardée pour le conseil le plus important. Deux conditions s'annulent.
- Les phrases 1, 2 et 3 sont des **hooks** : chaque script en utilise une (en plus des 5 frameworks de `script-captivant.md`, qu'elles complètent : phrase 1 = framework « démonstration », phrase 3 = framework « tu crois que X »).
- Les phrases 4 et 5 se mettent **dans tous les scripts** de plus de 30 s : au moins une relance au milieu, une condition avant la fin.
- La relance annonce toujours quelque chose de **mieux ou de plus important** que ce qui précède, et la suite doit tenir cette promesse.
- La condition doit être un **vrai conseil** (souvent ce que la formation ou le produit enseigne), jamais un faux suspense.

## 2. Structure d'une pub de 40 à 50 s

| Temps | Partie | Contenu |
|---|---|---|
| 0-5 s | **Hook** (phrase 1, 2 ou 3) | Phrase dite + texte écran de 3 à 6 mots + visuel qui bouge dès la 1re seconde. |
| 5-12 s | **Lock-in** | Une méthode de `script-captivant.md` section 2 (contraste avant / maintenant, preuve, objection…). |
| 12-25 s | **Preuve / étapes** | Montrer, pas dire : vraies réalisations, enregistrement d'écran réel, étapes numérotées. |
| ~20-25 s | **Relance** (phrase 4) | Une phrase courte, la musique baisse, l'image se fige ou zoome. |
| 25-35 s | **Le meilleur** | Ce que la relance a promis. |
| 33-40 s | **Condition + dernière ligne** (phrase 5) | Le conseil clé, puis la dernière ligne (écrite en premier) en texte cinétique plein écran. |
| 38-50 s | **CTA** | Une seule action : « Clique sur le bouton. » Couverture, prix, bouton qui pulse. |

Toujours : **écrire la dernière ligne en premier** (une phrase courte, en opposition ou en image : « Avant, je montais mes vidéos. Maintenant, je les dirige. »), puis construire le reste à rebours.

## 3. Format du script à livrer (le même pour chaque pub)

```
## Hook N · Pub — « Titre court »
Durée : environ XX s. Méthodes : <phrase utilisée au hook>, <lock-in>, relance au milieu, condition, dernière ligne <type>.
Dernière ligne écrite en premier : « … »

| Temps | Voix off (mot pour mot) | À l'écran |
| 0-5 s | <la phrase dite> | Visuel : … · Texte : « … » (3 à 6 mots). Sous-titres mot à mot sur toute la vidéo. · Son : … |
| …     | …                         | Visuel : … · Texte : … · Outils : … |

Pourquoi ça marche : 2 ou 3 raisons, une par technique.
À respecter / À vérifier : chaque promesse à prouver (vidéo réelle, chiffre, fonctionnalité).
CTA alternatifs : « … » • « … »
```

Dans la colonne « À l'écran », sépare Visuel / Texte / Son / Outils par « · » (pas de `<br>`). Les visuels utilisent de **vraies réalisations** et de **vrais enregistrements d'écran** : la vidéo prouve ce que la voix dit. Le texte à l'écran ne cache jamais un visage ni un geste important.

Pour la vérification automatique, écris aussi `script.txt` avec les balises `[HOOK A]`… `[LOCKIN]` `[CORPS]` `[RELANCE]` `[CONDITION]` `[FIN]`, puis :
`python3 <studio>/scripts/script_check.py script.txt --duree 45 --pub`

## 4. Contrôles d'une pub (en plus de `script-captivant.md` section 6)
- Le hook utilise la phrase 1, 2 ou 3, en 12 mots maximum pour la 1re phrase.
- Au moins **une relance** (phrase 4) entre 35 % et 70 % du texte ; une toutes les 15 à 20 s au-delà de 40 s.
- **Une seule condition** (phrase 5), placée dans le dernier tiers.
- **Un seul CTA** à la fin (« Clique sur le bouton »), pas de liste « like, abonne, partage ».
- Voix off lisible à 2,5-2,7 mots par seconde : 45 s ≈ 110 à 120 mots.

## 5. Honnêteté (non négociable, une pub peut être refusée sinon)
- **Hooks à la 1re personne** (« J'utilise… », « toutes mes vidéos… ») : seulement si c'est vrai pour la personne dont c'est la voix.
- **Aucun résultat garanti** (ventes, vues, revenus), aucun chiffre inventé ; un ordre de grandeur est signalé « À vérifier ».
- **Fonctionnalités** : n'annonce que ce que l'outil fait vraiment (ex. ne pas promettre des images Pinterest si l'outil ne les récupère pas ; et les images trouvées en ligne appartiennent à leurs auteurs : pour une pub ou un client, images libres de droits ou fournies par le client).
- **Histoires clients** (« le lendemain, il y avait la queue ») : seulement si c'est arrivé ; sinon une formulation prudente.
- Pas de fausse urgence (« plus que 3 places ») ni de prix barré inventé.

## 6. Exemple complet — « Le résultat d'abord » (formation STUDIO CAPTIV, environ 45 s)
Dernière ligne écrite en premier : « Le spectateur ne voit pas ton montage. Il voit ton histoire. »

| Temps | Voix off | À l'écran |
|---|---|---|
| 0-5 s | Voici la pub que Claude a montée pour un restaurant, à partir de 15 secondes filmées au téléphone. | Visuel : la pub finie joue plein écran. · Texte : « LE RÉSULTAT ». |
| 5-8 s | Maintenant, je te montre comment, en trois étapes. | Visuel : la pub se réduit, 3 cases numérotées. · Texte : « 3 étapes ». |
| 8-15 s | Un : elle a filmé son poisson pendant 15 secondes. Rien de plus. | Visuel : le rush brut. · Texte : « 1 · 15 s filmées ». |
| 15-22 s | Deux : j'ai envoyé la vidéo à Claude avec une phrase : « Fais-en une pub qui donne faim, avec une histoire. » | Visuel : enregistrement d'écran réel. · Texte : « 2 · 1 phrase à Claude ». |
| 22-26 s | **[Relance]** Mais ce n'est pas le plus impressionnant. | Visuel : zoom sur la 3e case verrouillée. · Son : la musique baisse. |
| 26-34 s | Trois : Claude a écrit l'histoire, coupé les plans, ajouté les sous-titres, la musique et même le bruit de la friture. | Visuel : la timeline se construit en accéléré. · Texte : « 3 · Claude fait le reste ». |
| 34-39 s | **[Condition]** Seule condition : il faut lui donner une histoire, pas juste des images. Le spectateur ne voit pas ton montage. Il voit ton histoire. | Visuel : texte cinétique. · Texte : « Des images ✗ » → « Une HISTOIRE ✓ ». |
| 39-45 s | Dans STUDIO CAPTIV, je t'apprends à raconter ces histoires et à les faire monter par Claude. Clique sur le bouton. | Visuel : couverture, prix, bouton qui pulse. |

Pourquoi ça marche : le résultat montré d'abord dit où l'on va ; la relance rattrape l'attention avant l'étape la plus forte ; la condition livre le vrai conseil, celui que la formation enseigne.

## 7. Les hooks maison (le style de l'utilisateur, à utiliser en priorité)
Tirés des 16 hooks écrits par l'utilisateur pour STUDIO CAPTIV. Quand tu écris des hooks pour lui ou pour ses clients, **pars d'abord de ces familles**, puis complète avec les 5 phrases (§ 1) et les 5 frameworks de `script-captivant.md`. Garde sa voix : tutoiement, mots simples, une pause « … » juste avant le retournement.

| Famille | Modèle | Ses hooks (version retouchée) | Phrase du § 1 associée |
|---|---|---|---|
| **A · « Savais-tu que… »** (découverte) | « Savais-tu que [ce qu'on croit impossible]… juste avec ton téléphone ? » | « Savais-tu que tu peux créer toutes ces vidéos d'animation juste avec ton téléphone ? Plus besoin de logiciel compliqué… et tu n'as même pas à faire le montage. » · « Savais-tu que toutes mes vidéos sont montées par Claude ? Toutes. Même celle-ci. » | 1 (montrer le résultat pendant la phrase) |
| **B · « Stop. »** (interruption + contre-pied) | « Stop. [Ce que la cible fait] ne [résultat espéré]. Voici ce qui [marche]. » | « Stop. De jolies animations ne vendent rien. Voici ce qui vend. » · « Stop. Si tu penses que faire seulement des vidéos en motion design va vendre tes produits et services… non. » | 3 |
| **C · Question qui interpelle** | « Pourquoi tu ne [action désirable] ? » · « Penses-tu vraiment que [croyance] suffit pour [objectif] ? » | « Pourquoi tu ne construis pas une communauté sur les réseaux, avec des vidéos qui sortent du lot ? » · « Penses-tu vraiment que créer de simples vidéos en motion design suffit pour te démarquer ? » | 3 |
| **D · Constat familier, puis « mais »** | « Tout le monde [fait X] maintenant. Mais [faire comme tout le monde] ne t'aidera pas. » | « Tout le monde fait du motion design maintenant. Mais faire les mêmes animations que tout le monde ne t'aidera pas. » | 2 ou 3 |
| **E · Témoignage à la 1re personne** | « J'utilise [outil] juste avec mon téléphone… et ça change la donne. » · « Ces [vidéos], je les ai créées [comment]… et voilà le résultat. » | « J'utilise Claude Code juste avec mon téléphone… et ça change complètement la donne. » · « Ces animations, je les ai créées juste avec mon téléphone. Je lui ai juste décrit mon idée… et voilà le résultat. » | 1 |
| **F · « Si tu penses que… regarde ça »** (le sceptique) | « Si tu penses que [l'outil] n'est pas capable de [X]… regarde ça. » | « Si tu penses que l'IA n'est pas capable de faire un vrai montage… regarde ça. » | 3 puis 1 |
| **G · « Pas besoin de… »** (lever la contrainte) | « Pas besoin de [matériel / compétence] : [résultat] juste avec ton téléphone. » | « Pas besoin d'ordinateur : l'IA peut monter tes vidéos juste avec ton téléphone. » | 3 |
| **H · Identité + douleur** | « Si tu es [identité], tu sais que [croyance partagée]. Mais [douleur]. » · « Tu veux [désir], mais [obstacle] ? J'ai quelque chose pour toi. » | « Si tu es entrepreneur, tu sais que le contenu peut booster ton activité. Mais tu n'as jamais le temps d'en faire. » · « Tu veux publier plus de contenu pour ton activité, mais le montage te prend beaucoup trop de temps ? J'ai quelque chose pour toi. » | 5 (la douleur pose la condition) |
| **I · L'annonce** | « Après [effort réel], mon équipe et moi avons créé [l'outil] pour [résultat]. » | « Après des semaines de travail intensif, mon équipe et moi avons créé l'outil parfait à connecter à Claude, pour qu'il crée tes vidéos de A à Z. » | 1 (montrer l'outil tout de suite) |

**Ses signatures** : « juste avec ton téléphone », « sans montage » / « plus besoin de logiciel », « Stop. », « … et voilà le résultat », « J'ai quelque chose pour toi ». Réutilise-les, sans en mettre plus de deux dans un même hook.

**Comment retoucher un hook de l'utilisateur** (ce qu'on a fait sur ses 16 hooks) :
- Orthographe et ponctuation corrigées, sa formulation gardée.
- Hook trop long (plus de 5 s, environ 15 mots) : la 1re phrase devient le hook, la suite devient la lock-in zone.
- Pas de boucle ouverte : ajoute la fin qui donne envie de rester (« … regarde ça », « Même celle-ci. », « Voici ce qui vend. »).
- Promesse invérifiable (« génèrent beaucoup de vues ») : remplace par ce qui est vrai (« faites pour arrêter le scroll »).
- Hooks E et I (1re personne, annonce) : seulement si c'est vrai ; une fonctionnalité annoncée doit exister.

## 8. Les styles de scripts maison (pub et éducatif)
Tirés des 21 scripts écrits pour l'utilisateur et validés par lui. Les scripts complets sont dans `references/bibliotheque-scripts.md` : **lis-en au moins deux du même type avant d'écrire**, et imite leur forme, leur ton et leur niveau de détail.

### Deux formats, toujours l'un ou l'autre
| | **Pub** | **Éducatif** |
|---|---|---|
| But | faire cliquer sur le bouton | apprendre une chose utile, puis inviter à la formation |
| Durée | 40 à 50 s | 50 à 55 s |
| Hook | hook maison (§ 7) ou phrase 1-3 (§ 1) | le même hook que la pub du même numéro (on peut tourner les deux à la suite) |
| Corps | contraste avant / maintenant, preuves par de vraies réalisations, démonstration sur téléphone | **boîte magique** : « 3 raisons », « 3 erreurs », « 3 couches », « la formule en 4 éléments », une **récompense toutes les 8 s environ** (chaque élément = une idée applicable), ré-accroche juste avant le dernier élément (« Et la troisième, c'est celle que l'algorithme adore. ») |
| Ton de la voix | énergique, hook rapide et staccato, plus posé et chaleureux sur le CTA | « grande sœur experte » : claire, une courte pause avant chaque étape |
| CTA | « Clique sur le bouton et [bénéfice]. » | une phrase qui relie la leçon à la formation, puis « Clique sur le bouton. » |

### Ce que contient chaque script (dans cet ordre)
1. **Titre** : `## Hook N · Pub — « Titre court qui résume l'angle »` (ou `· Éducatif —`).
2. **Ligne de méthode** : « **Durée :** environ XX s. **Méthodes :** … **Dernière ligne écrite en premier :** « … » ».
3. **Tableau Temps / Voix off (mot pour mot) / À l'écran**, une ligne toutes les 4 à 8 s. Dans « À l'écran » : **Visuel** (ce qu'on voit, avec de vraies réalisations ou un vrai enregistrement d'écran), **Texte** (3 à 6 mots en gros, avec → pour les enchaînements et ✗ / ✓ pour les contrastes), **Son** (whoosh, tap, clic, musique qui baisse avant une relance), **Outils** (les scènes et effets du kit). La 1re ligne précise « Sous-titres mot à mot sur toute la vidéo ».
4. **Pourquoi ça marche** : 2 ou 3 raisons, une par technique utilisée.
5. **À respecter / À vérifier** : chaque promesse à prouver (vidéo réellement faite ainsi, chiffre, fonctionnalité, nombre de prompts annoncé…).
6. **CTA alternatifs** : 2 variantes séparées par « • ».

### Les dernières lignes maison (écrites en premier, 2 phrases courtes)
- **Opposition en deux verbes** : « La pub loue l'attention. Le contenu la gagne. »
- **Redéfinition** : « Une marque, ce n'est pas un logo. C'est ce qu'on reconnaît avant même de lire ton nom. »
- **Image** : « Ton téléphone n'est plus un téléphone. C'est ton studio. » · « Personne ne revient pour un emballage. »
- **Contrarienne** : « L'algorithme ne pousse pas les belles vidéos. Il pousse celles qu'on regarde jusqu'au bout. »
- **Changement d'identité** : « Avant, je montais mes vidéos. Maintenant, je les dirige. »
- **La clé** : « L'IA ne devine pas ton idée. Elle exécute ta description. »
Elle s'affiche en **texte cinétique plein écran**, juste avant le CTA.

### Habitudes de mise en scène
- La vidéo est **sa propre preuve** : on montre ce qu'on dit au moment où on le dit (le style nommé apparaît sur son nom, l'élément cité s'entoure d'un cadre).
- **Écran coupé avant / maintenant** (gris et désaturé en haut ou à gauche, couleur de la marque de l'autre côté) pour tout contraste.
- **Cases numérotées** qui s'allument une à une pour une liste ; la dernière reste verrouillée (cadenas) pendant la ré-accroche.
- Avant une relance : l'image se fige ou zoome, la musique baisse d'un coup.
- Fin : couverture de la formation, prix de lancement, mascotte qui pointe le bouton, bouton qui pulse, « clic » sonore sur le mot « clique ».
- Aucun texte sur un visage ni sur un geste important ; fils de réseaux sociaux **génériques**, sans vraie marque.
