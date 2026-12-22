# Look book n° 2 : le style « néon citron » (12 références mesurées)

12 vidéos `v6` à `v17` d'un même créateur, **15 282 images** (~509 s), toutes mesurées par programme. À l'œil : des planches à 2 images/s, et des bandes d'images consécutives sur les moments clés, pas sur la totalité. Deux vidéos (v6, v8) sont sans son ; v6 est le début de v7. Instants : `chronologies-neon.md` (à ±0,25 s, sauf ceux donnés au centième).
**Finesse** : à 30 i/s, rien n'existe entre deux images, donc 33,3 ms. **Règle** : on reprend le langage, jamais la marque, le pseudo, l'avatar, les images ni les textes du créateur.
À écrire dans le projet : `"look": "neon", "mascotte": "neutre"`.

## 1. L'idée en une phrase
La scène en haut fabrique sous nos yeux ce que dit la voix ; à chaque mot clé, **objet, onde, lumière et petit zoom tombent sur la même image** ; la mascotte réagit en bas à droite, du début à la fin.

## 2. Mise en page (720×1280)
| Zone | Place | Règle |
|---|---|---|
| Scène | x 30–690, y 95–790 | pas de bord : les objets flottent sur le fond |
| Sous-titres | 1re ligne y ≈ 783, 2e ≈ 831 | centrés, sous la scène |
| Mascotte | visage centré x ≈ 518, y ≈ 1055–1079, 175×212 px | coupée par le bas, présente dès l'image 0 |
| Pseudo | haut droite, puis bas gauche | change de place toutes les ~8 s, en 0,3 s |

## 3. Couleurs
Fond `#09080d` → `#0c0b12`. **Un seul accent : `#cafa42`** (halo `#dafe5a`). Carte `#141a20`. Mots déjà dits `#80838b`. Fond du cadre `#2f381d`.
Les autres couleurs ont un sens : rouge `#f6524e` = refus ou problème · or = mémoire, étoiles, argent · violet = révéler, lire · bleu = nuit, curseur, « suivre » · orange = feu. **Bains** plein écran : nuit `#141d51`→`#090b1d`, aube `#7c5a40`→`#0a0b14`.

## 4. Sous-titres
Figtree demi-gras 43 px, interligne 48. **La ligne est composée d'avance** : chaque mot apparaît à sa place définitive, rien ne se recentre. Jusqu'à 7 mots sur 2 lignes.
| Image | Mot normal | Mot clé |
|---|---|---|
| 0 | très flou, 35–55 % | flou |
| 1 | 80 % | flou |
| 2 | net | 2 poignées et le fond |
| 3 | — | cadre fermé |
| 4 | — | taille finale |

Le mot précédent devient gris en 2–3 images. Le cadre reste jusqu'à la fin du groupe et **s'élargit** si le mot suivant en fait partie.

## 5. L'impact (la signature)
- **Onde** : rayon 206, 338, 432, 484, 522 px sur les 5 premières images (v14, 9,37 s), trait 3–5 px, éteinte en 10–13 images.
- **Lumière** radiale de la couleur du sens, ×0,75 à chaque image. Elle passe **derrière** les objets : le texte reste lisible.
- **Zoom** +3 à 4 %, revenu en ~8 images.
- **Tampon** : image 0 ×1,9 à moitié transparent, 1 ×1,8, 2 ×1,3–1,7, 3–4 posé, penché de −6 à −10°, puis l'onde.
- Une onde par mot encadré, jamais à chaque mot.

## 6. Transitions (images)
| Vu | Durée | Moteur |
|---|---|---|
| L'ancienne scène devient une vignette, la nouvelle monte du bas, penchée de ~4° | 8–10 | `pousse` |
| La scène tombe | 6–9 | `tombe` |
| Fêlures puis tessons | 4–5 + 10 et plus | `tessons` |
| Ouverture en cercle, ou zoom dans un élément | 6–8 | `iris`, ou `camera` / `vers2` |
| Glissé de côté | 5 | `glisse` |
| Voile blanc à 40 % | 5 | `lavage` |
| Barre blanche puis gris (pause) | 5 | `gel` |
| Noir puis nuit | 3 + 5 | `bains` |
| Objet qui charge ou s'enfuit | ~12 | effet `vitesse` + sortie `gauche`/`droite` |
| Carte qui jaillit d'une ligne, fond flouté | 8 | à composer : entrée `surgit` + `grise` |
| Défilement flou ; aspiration en un point qui explose | 6–10 | **pas encore dans le moteur** |

## 7. Mascotte
Une pose toutes les 0,5 à 1 s, sur le sens du mot. Dans les références, seul le bras bouge (~4 images), la bouche change toutes les 1–2 images, clignement en 4–5 images. Dans le moteur : fondu de pose en 3 images ; la bouche du personnage neutre bouge et ses yeux clignent. Avec une mascotte en images fixes : petit rebond de parole, pas de bouche animée.
Humeurs : choc (tirets blancs), gouttes, « zzz », fête, rayons, projecteur (la scène s'éteint, cône vert), gros plan ×1,25. Fin : clin d'œil et pouce.

## 8. Rythme et son (mesuré)
| | Références | À viser |
|---|---|---|
| Grands mouvements | 0,49–1,13 /s | 0,9–1,1 |
| Plus longue scène calme | 0,17–0,63 s (3,27 s sur 2 cartons de fin) | ≤ 0,6 s |
| Luminosité médiane | 29,5–42 (74,7 pour l'extrait v6) | 28–48 |
| Volume | −13,8 à −14,1 LUFS | −14 |
| Crête | −1,6 à +0,2 dBTP | **≤ −1** (les références saturent un peu : ne pas copier) |

Voix devant, nappe discrète, **coup grave sous chaque impact** (+4,7 dB dans les graves). Voix et bruits sont mélangés dans les références : le calage exact du bruit sur l'image n'est connu qu'à ±150 ms ; le moteur le pose sur l'image de l'impact. Son coupé en 0,3–0,5 s à la fin. Les 30 bruitages sont recréés par calcul, pas extraits.

## 9. Récit
1. **0–4 s** : fait étonnant, objet construit sous nos yeux. 2. **4–11 s** : le nom en géant, la preuve. 3. **jusqu'à 80 %** : étapes comptées avec **le même** rail ou cadran qui revient. 4. **vers 80 %** : « le plus fou » (nuit, projecteur, podium). 5. **Fin** : profil → Suivi ✓ → commentaires, le mot se tape → « nouveau message » et la carte. Les anciennes scènes restent en miniature en haut.

## 10. Objets
**Dans le moteur (30)** : voir `projet-json.md`. **Vus dans les références, pas encore dessinés** : broyeur à papier, bouton rotatif, mèche allumée, lampe violette à empreintes, mosaïque 3×3, graphe de branches, règle graduée, tuiles de lettres, mur de miniatures, bague d'objectif. Si le script en demande un, le dessiner dans `moteur/neon-objets.js`.

## 11. Ce qui casse le style
Un deuxième accent sans raison · une onde à chaque mot · plus de 0,6 s immobile · un texte caché par la mascotte · un objet sous la ligne de sous-titres (y scène > 640) · un chiffre inventé sans « exemple ».
