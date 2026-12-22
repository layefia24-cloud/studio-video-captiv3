# Look book : le reel « avatar + scène » (5 références mesurées)

Étude de 5 vidéos (237,7 s, **7 131 images**, toutes mesurées par programme). Regardées à l'œil : une planche à 2 images/s sur la totalité, et 174 passages de 12 images consécutives autour des mouvements. `v1`…`v5` renvoient à `chronologies.md`.
**Finesse** : une vidéo à 30 i/s ne contient rien entre deux images. Le plus fin à l'image est donc **33,3 ms** ; le son est mesuré à la milliseconde.
**Règle** : on reprend le *langage* (règles, durées, courbes). Jamais la marque, le logo, le pseudo, l'avatar, les images ni le texte des créateurs étudiés.

## 1. L'idée en une phrase
Un petit présentateur dessiné, en bas, **réagit** ; au-dessus, une scène sombre **montre chaque mot important** ; en haut, le mot prononcé s'affiche à l'instant où il est dit. Rien ne reste immobile et presque rien n'est coupé : tout se **transforme**.

## 2. Mise en page (720×1280)
| Zone | y | Règle |
|---|---|---|
| Marge haute | 0–195 | vide (interface de l'appli) |
| Sous-titres | 195–300 | centrés, 1 à 2 lignes |
| Scène | 330–980 | bords haut et bas fondus dans le noir, comme une fenêtre |
| Avatar | 960–1280 | buste coupé par le bas de l'écran ; tête ~85–100 px ; il passe **devant** la scène |

- Fond `#101010` avec grille de 40 px à peine visible (v1, v3, v5). Variantes : ville de nuit continue `#03060b` (v2) ; décor **plein cadre** bureau + tiroir (v4, `"plein": true`) ; bain violet pour un chapitre (v5, 13–25 s).
- Avatar centré (v1, v2) ou décalé à droite x≈490 (v3–v5) pour qu'il montre du doigt vers la gauche.
- **La lumière suit l'histoire** : halo rouge = problème, orange = en cours / attention, bleu = information, vert = réussi. Le sujet est la seule chose claire.
- Photos réelles : dans une carte arrondie, crédit en petit (« Photo : auteur, licence »).

## 3. Sous-titres mot à mot
Figtree 50 px, interligne 55, interlettrage −1,5 %. Mot en cours : **700, blanc**. Mots déjà dits : **400**, blanc (v1, v2) ou gris `#7d7d7d` (v3–v5). 3,3 à 3,7 mots/s ; 5 mots et 2 lignes au plus ; seuls les mots déjà dits sont à l'écran et la ligne se recentre d'un coup.

| Image | Ce qui se passe |
|---|---|
| −1 | le mot précédent passe en léger |
| 0 | le mot apparaît flou (~5 px), opacité ~55 %, 5 px trop bas |
| 1 | presque net, 85 % |
| 3 | net, en place (100 ms) |
| dernière | le groupe tombe à 50 %, puis disparaît ; 1 à 3 images vides |

**Mot clé = cadre de sélection** (comme dans un logiciel de design), un toutes les 1 à 2 s : +2 images, 2 poignées rondes (haut-gauche, bas-droite) grandissent ; +3/4, traits haut et bas tracés depuis le centre ; +5, côtés ; +6, cadre fermé et fond teinté à 24 %. Total 200 ms. **Le mot encadré reste gras et blanc** jusqu'à la fin du groupe. Bleu `#2d7aee`, ou corail `#e07655` (v2).

## 4. Avatar
- **Entrée** par le bas : `easeOutCubic` 367 ms (v1, v2, dès 0,1 s) ou **ressort** raideur 108 / amortissement 14, dépasse de 5 %, calme à ~700 ms (v3–v5). Hook sans avatar dans v3 (2,05 s), v4 (3,7 s) et v5 (4,07 s) : l'image d'abord.
- **Changement de pose : coupe sèche** d'une image, puis rebond de 6 à 10 px éteint en ~7 images. Toutes les 0,5 à 1,2 s, sur le sens du mot, pas au hasard.
- Bouche : nouvelle forme toutes les ~3 images pendant la parole ; clignements.
- **Gros plan** ×1,7 sur la phrase pivot (v2 : 24,0–28,6 s et 46,3–49,9 s), départ en ~8 images.
- Sortie/retour : quitte l'écran quand la scène a besoin de place (v5 : 17,0→17,9 s).

| Sens | Pose | Pose de la mascotte |
|---|---|---|
| promesse, présentation | main ouverte | `explique` |
| un point, une étape | doigt levé, 1/2/3/4 doigts | `pointe` + badge numéroté |
| surprise, chiffre fou | mains sur les joues ou la tête, deux doigts en l'air | `choc`, `victoire` |
| problème, interdit | mains sur les hanches, paume « stop » | `colere`, `serieux` |
| échec | main sur le visage, tête basse | `triste` |
| doute, réserve | main au menton, haussement d'épaules | `reflechi`, `doute` |
| réussite, « c'est facile » | pouce levé, lunettes de soleil | `ok`, `joie`, `bras_croises` |
| outil, action | accessoire tenu (pop-corn, télécommande, chronomètre) | `telephone`, `touche`, `appel`, `ordinateur`, `the` |

## 5. Transitions
Coupes franches quasi absentes : 3 détectées en 238 s. Le milieu de la transition tombe sur le premier mot de la nouvelle idée.

| Nom (moteur) | Images | Description | Vu dans |
|---|---|---|---|
| `balayage` | 5–8 | tout part vers le haut avec flou **vertical**, le nouveau monte | v1 5,57 · 8,97 · 16,33 · 26,13 ; v5 40,0 · 44,27 · 46,1 |
| `recul` | 6–8 | l'ancien rétrécit, monte, s'efface ; le nouveau monte flou | v1 19,8 · 22,17 · 23,33 · 31,17 |
| `zoom` | 9–10 | on entre dans l'objet (écran, fenêtre) qui devient la scène | v1 7,13 ; v3 2,3 ; retour v3 33,3 |
| `reflet` | 4–5 | un trait de lumière gauche→droite dévoile le suivant | v1 8,7 ; v3 4,2 ; v5 43,1 |
| `fouette` | 6–8 | caméra jetée sur le côté, flou horizontal | v3 15,7 · 17,2 ; v5 3,83 |
| `bascule` | 5–6 | le panneau tourne en 3D (axe horizontal) et montre l'autre face | v2 9,43 |
| `emboite` | 7–9 | la scène entière devient l'image d'un téléphone (CTA) | v3 36,7 ; v4 53,9 ; v5 47,8 |
| `fondu` | 4 | secours, rare | — |

**Transformations d'objet** (la signature du style) : téléphone vidéo → appel en attente (v1 1,1–1,23) puis retour (2,6) ; fiche → enveloppe → enveloppe portée par l'oiseau (v2 18,4) ; badge central → coin haut gauche (v2 28,5 · 34,8 · 41,2) ; téléphone qui se retourne, s'**éclate** en couches étiquetées, se recompose (v4 0,43–2,6) ; panneau de brique → débris qui tombent (v2 28–28,8). Dans le moteur : `vers2`, `sortie` + `entree` au même instant, `eclate`, `brique`.
**Fil conducteur** : un câble lumineux que la caméra suit d'une scène à l'autre (v3 8,43–9,8) → `cable` + `camera`.

## 6. Caméra et mouvement
- Courbe unique : **`easeInOutCubic`, 450 à 670 ms**. Zooms mesurés ×1,45 (entrer dans un écran), ×1,9 (rue → boutique), ×2,4 (carte → détail). Petit panoramique : `easeInOutSine` ~390 ms.
- **Jamais figé** : dérive lente permanente (quelques px, <1° , zoom +0,8 %/s) et parallaxe. Images figées : 0 à 4 %. Plus longue scène calme : 0,6 à 1,4 s.
- **Rythme** : un grand mouvement toutes les 1,0 à 1,4 s ; quelque chose bouge dans 98 à 100 % des secondes.
- Profondeur de champ : l'avant-plan ou le décor flou quand un seul objet compte.

## 7. Entrées et sorties d'objets
| Moteur | Mesure | Usage |
|---|---|---|
| `ressort` | ~250 ms, léger dépassement | carte, badge, icône |
| `montee` | 8–9 images, flou vertical | carte d'interface |
| `tampon` | énorme → taille finale en **3 images** (v1 25,63 ; v2 35,2) | verdict, interdiction |
| `chute` | tombe en tournant, ressort (v2 6,37 · 46,23) | cartes, panneaux |
| `gauche` / `droite` | 6–9 images, flou horizontal (v4 18,93 · 23,17 · 40,4 · 49,1) | fenêtre de navigateur |
| `bascule` | ~8 images, rotateX | retournement |
| sorties `recul`, `monte`, `gauche`, `droite`, `chute`, `fondu` | 5–7 images, accélérées | |

## 8. Effets
| Effet | Mesure | Moteur |
|---|---|---|
| Anneau de choc | cercle fin qui s'ouvre en 5–8 images | `anneau` |
| Éclair blanc doux | 3–5 images, jamais plein blanc | `flash` |
| Halo d'état | s'installe en ~300 ms, respire | `halos` |
| Croix rouge | 2 traits de 2 images chacun (v1 1,9) | objet `croix` |
| Tampon « par défaut », sens interdit | 3 images + micro-rebond | objets `tampon`, `interdit` |
| Badge numéroté | grossit au centre, le chiffre **roule**, va se ranger en haut à gauche | `badge` + `vers2` / `avant` |
| Compteur | 0→5 356 (v2), 37 670→43 475 puis reflet doré (v3), 4 781→7 205 (v5) ; ralentit à la fin | `compteur` |
| Frappe au clavier | curseur bloc, mots clés surlignés (bleu, rouge) | `terminal`, `ordinateur` |
| Surlignage dans une vraie page | trait de couleur en ~350 ms | `navigateur` (`*texte*`) |
| Curseur + clic | trajet souple, s'enfonce, anneau de 7 images | `curseur` |
| Interrupteur, boutons Oui/Non | bascule ressort ; le bouton choisi s'allume | `interrupteur`, `boutons` |
| Jauge avant/après, courbe, barres | se remplit en ~800 ms, change de couleur | `jauge`, `courbe`, `barres` |
| Radar, loupe, étiquettes reliées | balayage continu ; loupe qui passe sur l'objet ; trait tracé en 270 ms | `radar`, `loupe`, `etiquette` |
| Confettis carrés en 3D | v5 22,87 : explosion, freinage, chute ~2 s | `confettis` |
| Étincelles / bris de verre / fissures | v3 10–12 ; v5 45,8 ; v5 10,2 · v2 28,1 | `etincelles`, `bris`, `fissure` |
| Écran dévoré en particules | v4 4,5 | `particules` |
| Arc lumineux entre deux objets | v4 18,5 · 29,5 · 34 · 38 | `arc` |
| Reflet diagonal sur un écran | ~300 ms | `reflet` |
| Mur 3D de tuiles, éventail de cartes | v5 14,5–16 ; v5 16,8 | `mur`, `eventail` |
| Vue éclatée | v4 0,43–2,6 ; 44,2 | `eclate` |
| Secousse | téléphone qui vibre (v5 30,3, ondes de chaque côté) | `secousse`, `tremble` |
| Désaturation | les choix écartés deviennent gris (v2 47,9–49,4) | `grise` |

## 9. Son
- Mixage final **−14,1 LUFS** (les 4 vidéos avec son) ; crêtes −2,2 à +0,9 dBTP : viser **−1,5**. Dynamique serrée (LRA 1,8 à 3,3).
- **Voix au centre, tout le reste large** : bruitages et nappe vivent sur les côtés, où ils sont audibles sans gêner la voix. Côtés : −30 à −39 dB.
- 1,0 à 1,6 bruit large par seconde. v3 et v5 : souffles nombreux et riches ; v2 et v4 : plus discrets, tics et clics sur nappe grave (<3 kHz).
- **Souffle** : monte en 40–200 ms, +15 à +24 dB au pic, retombe en ~100 ms (jusqu'à 400 pour les longs), centre de gravité 1,8–3,5 kHz.
- **Calage** : pic du souffle au **milieu** du mouvement. Honnêteté : ce lien est net dans v3 et v5 (p ≈ 0,02) ; dans v2 et v4 les mesures ne le montrent pas (nappe et tics couvrent tout).
- v1 est arrivée **sans piste son** : rien à en dire.
- Les 20 bruitages sont fabriqués par `scripts/sons.py` (aucun fichier récupéré dans les vidéos).

| Événement | Bruit |
|---|---|
| balayage, fouetté | `souffle_haut` · zoom/caméra : `souffle_long` · carte : `souffle` |
| badge, icône | `pop` · objet posé : `pose` · tampon : `impact` |
| frappe `touche`, compteur `tic`, bouton `clic`, croix `trait`, réussite `ding` | |
| anneau `onde`, reflet/éclair `eclat`, câble/arc `courant` | |
| confettis `explosion`, `etincelle`, `verre`, mur `fracas`, particules `poussiere`, retournement `bascule` | |

## 10. Structure du récit
| Temps | Rôle | Exemples |
|---|---|---|
| 0–2,5 s | **Hook** : problème ou question, image forte tout de suite | « Ton Wi-Fi rame » ; « What if the whole internet went down? » |
| 2,5–9 s | **Preuve** : ce que c'est, gratuit, combien d'étoiles, la licence | compteur qui grimpe |
| 9 s → 75 % | **Démonstration** en étapes comptées, 1 idée visuelle par mot clé | « Job one… five » ; « Un / Deux / Trois » |
| ~80 % | **Réserve honnête** : la limite, le piège | « One catch » ; « Mais attends » ; « The catch? » |
| 5 à 7 dernières s | **CTA montré** : la scène devient un téléphone, on tape le MOT, publier, le message avec le lien arrive | « Commente CLIENTS et je t'envoie… » |

Un **fil rouge visuel** du début à la fin (box, hirondelle, câble, téléphone sur socle, tiroir) et un objet du hook qui **revient** à la fin (v5 : le tiroir).

## 11. À éviter
Coupe franche entre deux idées ; phrase entière affichée d'un coup ; avatar qui glisse d'une pose à l'autre ; deux idées visuelles en même temps ; décor plus clair que le sujet ; bruitage sur chaque mot ; scène calme plus de 1,5 s ; chiffre ou preuve inventés.

## 12. Limites de l'étude
Texte lu dans les sous-titres incrustés, pas transcrit de la voix. Outils des créateurs : inconnus (le ressort et les courbes ressemblent aux réglages courants de bibliothèques de motion, simple déduction). Police : Figtree arrive première sur 20 polices testées, dans les deux graisses ; ce n'est pas une certitude absolue. Tailles et couleurs lues sur des vidéos compressées (± 1 px, ± quelques niveaux).
