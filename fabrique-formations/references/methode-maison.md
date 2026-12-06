# La méthode maison (comment on travaille)

Tirée de la fabrication complète de STUDIO CAPTIV : 11 modules, 5 pubs, la page de vente et son déploiement. Chaque agent la lit avant de commencer. En cas de doute, cette page gagne sur les habitudes générales.

## 1. Le public et le ton
- **Afrique de l'Ouest francophone** (Côte d'Ivoire, Sénégal, Cameroun, Bénin, Togo…). Exemples, prénoms (Awa, Fatou, Koffi, Mariam, Ibrahim), métiers (boutique de cosmétiques, maquis, coach, freelance) et situations de là-bas.
- **Tutoiement**, phrases courtes, ton d'un grand frère ou d'une grande sœur qui a déjà réussi : chaleureux, direct, jamais condescendant.
- **Téléphone d'abord** : la plupart des élèves suivent sur téléphone, souvent avec peu de données. Tout ce qui se fait sur téléphone est montré sur téléphone ; l'ordinateur est un « en plus ».
- **Prix en FCFA**, paiement unique, mobile money (Wave, Orange Money, MTN) et carte via **Chariow**.
- **Mots préférés** : « étape par étape », « vidéos détaillées », « tu vas savoir… », « concrètement ». **À éviter** : « vidéos animées » pour parler des modules, « écran par écran », « Soyons honnêtes », jargon anglais sans explication, promesses absolues (« sans vues » → « avec très peu de vues »).

## 2. Les points de validation (l'utilisateur décide, Claude propose)
On ne fabrique jamais en entier sans accord. À chaque étape, on propose **le meilleur choix en premier** dans un formulaire à choix, avec une phrase de pourquoi :
1. **L'offre et le programme** (promesse, cible, modules, bonus, prix) ;
2. **Les hooks** (3 variantes notées sur 10) et le script ou plan de chaque vidéo ;
3. **Un aperçu court** (60 à 90 s d'un module, ou une image clé de pub) avant le rendu complet ;
4. **La vidéo finie**, déjà vérifiée : l'utilisateur ne juge que le goût, jamais un défaut mesurable ;
5. **La page**, publiée en lien privé pour être regardée **sur téléphone**, puis le zip Cloudflare.
Ensuite, les retouches arrivent souvent par petites phrases (« ajoute "si" », « enlève cette phrase », « éclaircis un peu l'ombre ») : on fait **exactement** la retouche demandée, rien de plus, et on renvoie la capture de la zone changée.

## 3. Ce qu'on ne fait jamais
- Inventer un chiffre, un résultat, un avis, un témoignage, une capture de vente. Un exemple est présenté comme exemple.
- Une garantie qui dit plus que ses conditions (un sceau « satisfait ou remboursé » au-dessus d'une garantie conditionnelle doit renvoyer aux conditions).
- Une fausse urgence (le minuteur de la page est par visiteur et le dit ; le prix de lancement monte vraiment ensuite).
- Cloner une voix ou montrer une personne sans son accord.
- Envoyer une vidéo qu'on n'a pas regardée (planche d'images + transcription de la vidéo finale comparée au script).
- Ajouter un effet ou une ombre que personne n'a demandés sur un élément fourni par l'utilisateur (logo, sceau, photo).

## 4. Le style STUDIO CAPTIV
- **Couleurs** : fond brun-noir chaud (#100908) avec un halo rouge-brun, accent corail (#F2553D), crème (#FFF3EE). Pour une autre marque : `charte.json` (voir `references/anatomie-module.md`).
- **Polices** : Inter (vidéos), Poppins (PDF), Fraunces italique pour les titres de page de style « serif ».
- **Modules 16:9** : l'écran enregistré posé dans un cadre arrondi, léger zoom avant à chaque plan, zoom de lecture sur le téléphone, exemples en écran partagé, cartes « Au programme / À retenir / Ta mission », messages à copier, repères de partie, barre de progression, sous-titres, nappe musicale discrète.
- **Pubs 9:16** : hook en 1 seconde, démonstrations dans des téléphones, prix barré, appel à l'action unique.
- **Page** : sombre et premium, gros titres serif, preuves en vidéo (réalisations), lisible au pouce.

## 5. Les livrables d'une formation
| Livrable | Format | Fait par |
|---|---|---|
| Fiche offre + programme | Markdown ou doc | architecte-pedagogique |
| Scripts et plans des modules | `module_XX.json` + script lisible | scenariste-formation |
| Modules premium | MP4 1920×1080 + `.srt` | realisateur-modules |
| Fiches mémo | 1 PDF (une page par module) | realisateur-modules |
| Hook « teaser » du module 1 | montage des meilleurs résultats | realisateur-modules |
| Pubs | 3 à 5 vidéos 9:16 (+ 4:5 si besoin) | realisateur-pubs |
| Images de la page | image produit, une image par module (meilleur plan de sa vidéo), extraits « réalisations » | integrateur-page |
| Page de vente | lien de relecture + zip Cloudflare | redacteur-page + integrateur-page |
