# La page de vente (modèle STUDIO CAPTIV)

Modèle complet, testé et déployé : `modeles/page-vente-studio-captiv.html` (HTML + CSS + JS dans un seul fichier, images et vidéos dans `assets/`). On part **toujours** de ce modèle : on remplace le contenu, on garde la structure, le design et les scripts (minuteur, prix, paiement, pixel).

## L'ordre des sections (et à quoi chacune sert)
| # | Section | Rôle | Règle |
|---|---|---|---|
| 1 | Barre du haut + **hero** : titre, sous-titre, image produit, prix, bouton | promesse en 3 s | titre = résultat + « avec l'IA » + bénéfice ; image produit = mockup qui montre les modules |
| 2 | **Le problème** (« Tu publies avec très peu de vues. Eux vendent sans vidéos. ») | la cible se reconnaît | ses mots, sa situation, jamais de culpabilisation |
| 3 | **Tu te reconnais ?** cartes avec icônes pro | identification | 4 à 6 situations précises, icônes au trait (même style que la section équipe) |
| 4 | **La méthode en 4 étapes** | ça a l'air simple | verbe d'action + une phrase par étape |
| 5 | **Nos réalisations** (vidéos) | preuve | 4 à 6 vraies vidéos faites avec la méthode, lecture auto sans son, sous-titrées |
| 6 | **Pour ton contenu, et pour tes clients** + les types de résultats | étendue de la valeur | liste des grands types de vidéos / résultats |
| 7 | **Les modules** (« 10 modules + 1 bonus. 2 h 14 de pratique. ») | concret | une image par module = le meilleur plan de SA vidéo ; titre orienté bénéfice ; 2 lignes « tu vas savoir… » |
| 8 | **Les bonus contre les excuses** | lever les freins | un bonus = une excuse (« pas de technique », « petit budget », « pas le temps »…) |
| 9 | **Une équipe à tes côtés** | rassurer | accompagnement réel seulement (groupe, réponses), « tu ne seras jamais seul·e » |
| 10 | **C'est pour toi si… / Ce n'est pas pour toi si…** | qualifier | 4 à 5 lignes chacune, la 2ᵉ liste repousse honnêtement les mauvais acheteurs |
| 11 | **Imagine dans 30 jours** | projection | scènes concrètes de la vie après, sans promesse chiffrée |
| 12 | **Tout ce que tu reçois** (récapitulatif) | valeur perçue | chaque élément listé, valeur en FCFA seulement si défendable |
| 13 | **Garantie** (sceau de l'utilisateur) | risque inversé | le texte dit exactement les conditions ; le sceau renvoie à ces conditions |
| 14 | **FAQ** | dernières objections | 5 à 7 questions courtes ; pas de liste d'outils internes ; pas de question qui oblige à promettre (vues, ventes) |
| 15 | **Le prix ne restera pas à X FCFA** | décision | paliers réels de prix ; minuteur par visiteur qui le dit |
| 16 | **Dernier contraste** (« Continue à tout faire à la main. Ou… ») + bouton | dernière poussée | une phrase, un bouton |

## Les réglages (bloc `RÉGLAGES` en bas du HTML)
`CHECKOUT_URL` (lien de paiement Chariow), `PRICE`, `PRICE_REF` (prix d'après lancement, barré), `PAYMENT_MODES`, `ACCESS_TEXT`, `GUARANTEE_DAYS`, `DURATION_HOURS` (minuteur par visiteur), `END_DATE`, `BRAND`, `CONTACT_EMAIL`. Le pixel Facebook se change dans le `<head>` (`fbq('init', 'ID')`) et le `<noscript>` ; le clic sur un bouton envoie `InitiateCheckout` (valeur, devise XOF). L'achat (`Purchase`) se mesure côté Chariow (pixel ajouté dans Chariow) : le dire à l'utilisateur.

## Images et vidéos (`assets/`)
- **webp** pour les images (qualité 80, largeur 1200 max), **mp4 H.264 sans son** pour les vidéos de la page (720 px de large, 2 à 4 Mo, `poster` en jpg).
- Image de chaque module : le meilleur plan de sa vidéo (net, lisible, représentatif), recadré proprement — jamais une capture floue ou un écran de chargement.
- Image produit : mockup (téléphone/ordinateur/boîte) qui montre le vrai nombre de modules ; régénérée si le programme change.
- Sceau de garantie, logo : fichiers fournis par l'utilisateur, posés tels quels (pas d'ombre ajoutée).

## Vérifier et livrer
```bash
node <fab>/scripts/page/captures_mobile.mjs page/ captures/              # captures téléphone, erreurs JS, débordements
python3 <fab>/scripts/page/page_cloudflare.py page/ --out Formation_page_cloudflare.zip   # contrôles + zip
```
1. Publie la page en lien privé (Artifact) pour la relecture sur téléphone ; chaque retouche = capture de la zone changée.
2. Zip Cloudflare : Cloudflare → Workers & Pages → Créer → Pages → « Importer des fichiers » → glisser le zip. Domaine personnalisé ensuite.
3. Après déploiement : tester un clic sur un bouton (le paiement Chariow s'ouvre), vérifier le pixel avec l'extension Meta Pixel Helper.
