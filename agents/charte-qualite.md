# Charte qualité des illustrations (anti « IA slop »)

Tous les agents de l'équipe jugent avec cette grille. Un plan d'illustration n'entre dans une vidéo que s'il obtient **7/10 ou plus** et ne déclenche **aucun refus immédiat**.

## Refus immédiats (note 0, on ne discute pas)
- Filigrane, logo d'un autre compte, nom d'utilisateur TikTok/Instagram, bouton d'interface (cœur, partager, barre de progression) visible à l'écran.
- Texte incrusté qui se lit (titres, sous-titres d'une autre langue, recette écrite) **dans la zone que nous allons garder**, sauf si ce texte est justement le sujet.
- Visage ou mains déformés, objets qui fondent, texte illisible de type IA, peau en plastique, lumière impossible : les signes d'une image générée bâclée.
- Une personne reconnaissable mise en avant pour vendre quelque chose qu'elle n'a pas choisi (on ne fait pas dire à quelqu'un ce qu'il n'a pas dit).
- Une marque concurrente lisible (logo, nom sur l'emballage) dans une vidéo pour un client.
- Image floue, pixelisée, trop sombre ou compressée en blocs quand on la monte au format final (plus petit côté < 540 px pour une vidéo plein écran).
- Contenu choquant, sexualisé ou qui se moque d'une personne.

## La note sur 10
| Critère | Points | Ce qu'on regarde |
|---|---|---|
| **Pertinence au mot près** | 4 | Montre-t-il *exactement* ce que dit la phrase à ce moment (« elle emballe sa commande » → des mains qui emballent, pas « un carton ») ? Le public le comprend-il en 1 seconde, sans le son ? |
| **Qualité de l'image** | 2 | Net, bien exposé, couleurs propres, cadrage qui tient en 9:16 (ou au format demandé) sans couper le sujet. |
| **Composition pour notre montage** | 1 | Le sujet reste visible avec nos sous-titres (zone basse) et notre titre (zone haute) ; il y a de la place pour le texte. |
| **Cohérence avec les autres plans** | 2 | Même famille de lumière et de couleurs, même époque, même niveau de gamme que le reste de la vidéo et que la marque. Pas un plan « banque d'images » au milieu de plans faits main. |
| **Authenticité** | 1 | On croit que c'est vrai : gestes réels, matières réelles, décor crédible pour le public visé (Afrique de l'Ouest francophone quand c'est le sujet). |

## Règles de montage qui évitent l'effet slop
1. **Un plan = une idée** : il illustre une phrase précise, jamais « un peu tout ».
2. **Le meilleur passage seulement** : 1,2 à 3 s par plan (jusqu'à 4 s pour un geste qui se termine). On coupe *dans* le geste, pas avant qu'il commence.
3. **Jamais deux fois la même source** dans une vidéo, sauf demande explicite.
4. **Pas de plan générique** (poignée de main, ampoule, globe, gens qui sourient à un ordinateur) : si le mieux qu'on trouve est générique, on préfère une scène animée du moteur.
5. **Le mouvement sert le rythme** : un plan calme sur une phrase calme, un plan vif sur un hook ; jamais un plan qui bouge dans tous les sens sous un texte qu'il faut lire.
6. **Les vraies images de l'utilisateur passent avant** les illustrations trouvées : Pinterest complète, ne remplace pas.
7. **Sources gardées** : chaque plan garde sa source dans `illus/sources.json` ; pour une vidéo vendue ou publiée pour un client, on préfère les contenus dont l'auteur est d'accord ou sous licence claire, et on le dit à l'utilisateur.

## Verdict
- **≥ 8** : excellent, on garde.
- **7** : acceptable si rien de mieux après une 2ᵉ recherche.
- **≤ 6** : refusé. On relance une recherche plus précise, ou on remplace par une scène animée du moteur.
