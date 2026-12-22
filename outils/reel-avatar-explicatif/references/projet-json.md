# Écrire un projet (`projet.json`)
Modèle complet : `exemples/demo.json`. Tous les temps sont en secondes **depuis le début de la vidéo** ; sur une grille de 1/30 s.

```json
{"duree": 18, "accent": "bleu", "dit": "gris", "phrases": "phrases.json",
 "avatar": {"entree": 0.1, "x": 380, "ressort": true, "poses": [[0.1,"choc"],[2.3,"explique"]], "gros": [[11.7,13.9,1.2]], "sorties": [[17,17.9]]},
 "halos": [{"t":0,"couleur":"rouge","force":0.24}],
 "plans": [{"t":0, "transition":"balayage", "decor":"bureau", "camera":[{"t":0.6,"z":1.4,"x":250,"y":300,"d":0.5}], "objets":[ … ]}],
 "effets": [{"type":"anneau","t":3.4,"x":655,"y":520}], "sons": [[4.2,"ding",-3]], "marque": {"texte":"@moncompte","places":[[0,560,190]]}}
```
- `accent` : bleu, corail, violet, or, vert… ou `#rrggbb`. `dit` : `gris` ou `blanc`. `plein: true` : décor plein cadre.
- `phrases` : fichier fait par `caler.py`, ou liste `[{"mots":[["Ton",0.03],["Wi-Fi",0.4,1]],"fin":1.1}]` (le `1` encadre le mot).
- `poses` : voir `mascotte.md`. `gros` : [début, fin, agrandissement, x facultatif].

**Plans** : `t`, `transition` (`balayage recul zoom reflet fouette bascule emboite fondu coupe`), `decor` (`bureau ville tiroir studio`, ce dernier avec `teinte`), `camera` (clés `t z x y d`), `objets`.
**Coordonnées** : objets dans la fenêtre 720×650 (centre 360, 325). Effets et curseur dans l'écran entier 720×1280 (y écran = y fenêtre + 330).

**Tout objet** : `type x y t e(échelle) rot z entree sortie fin`, plus `vers2 {t,d,x,y,e,rot}` (se déplace), `tremble [de,à]`, `grise t`, `derive 0` (immobile).
Entrées : `ressort montee tampon chute gauche droite bascule fondu aucune`. Sorties : `fondu recul monte gauche droite chute bascule`.

| Type | Réglages propres |
|---|---|
| `telephone` | `ecran` : `tableau` (`titre`, `lignes [[nom,valeur]]`), `discussion` (`lignes [["moi","…"]]`, `lien`), `video`, `appel` |
| `terminal`, `ordinateur` | `texte`, `cles` (surlignées), `vitesse` (28 signes/s), `attente` |
| `navigateur` | `url`, `titre`, `texte` avec `*surligné*` |
| `carte`, `icone` | `icone` (wifi coche etoile cadenas eclair serveur dossier coeur argent horloge), `titre`, `sous`, `couleur` |
| `badge` | `titre`, `avant` (le chiffre roule) |
| `compteur`, `jauge` | `de`, `a`, `unite`, `sous` / `titre`, `duree` |
| `barres`, `courbe` | `valeurs` (en %), `couleur` |
| `interrupteur`, `boutons` | `titre`, `clic` (délai) / `choix`, `choisi` |
| `tampon`, `interdit`, `croix`, `coche`, `bulle`, `enveloppe` | `titre`, `couleur`, `w` |
| `etiquette` | `titre`, `vers [dx,dy]` |
| `cable` | `d` (tracé SVG ; mettre `x:0,y:0,derive:0,entree:"aucune"`) |
| `radar`, `loupe`, `serveur`, `boite` (`etat:"panne"`) | |
| `eclate` | `referme` (délai) |
| `mur`, `eventail` (`titres`), `brique` (`casse`) | |
| `publication` | `mot` : tape le mot et publie (CTA) |
| `photo` | `src` (chemin depuis le projet), `credit`, `w`, `h` |
| `main`, `mascotte` (`pose`, `h`) | |

**Effets** : `anneau (r) · flash · reflet · confettis (n) · etincelles · bris · fissure · particules (w) · secousse (force) · arc (x2,y2) · curseur (chemin [[x,y,arrivée,durée]], clics [délais], fin)`.
Les bruitages sont **déduits** de tout cela ; `sons` sert à en ajouter.

# Le style « néon citron »
Modèle complet : `exemples/demo_neon.json`. Même format, avec `"look":"neon","mascotte":"neutre"`. Scène 720×650 posée de y = 125 à 775 (**y écran = y scène + 125**). Garde les objets entre y 20 et 640.

- **Transitions** : `tessons tombe glisse lavage iris pousse gel` (`cx`, `cy` : centre à l'écran pour `iris` et `tessons`).
- **Entrées en plus** : `surgit frappe`. **Tout objet** accepte `allume t`, `eteint_a t`, `alerte t`, `battement` (temps absolus).
- **Humeurs** : `"humeurs":[[début,fin,"choc|gouttes|dodo|fete|rayons|projecteur"]]`. **Bains** : `"bains":[{"t":12,"type":"nuit"},{"t":15,"type":"aube"},{"t":18,"type":""}]`.
- **Effets** (x, y à l'écran) : `onde (x y r force couleur) · scan · vitesse · paillettes (n) · pieces (n, w, duree) · eclats (r) · pointeur (chemin, clics, nom)`.
- **Couleurs** : `citron rouge_neon dore nuit violet orange corail bleu vert` ou `#rrggbb`. **Icônes** : `document video loupe lien micro calendrier personne message cloche robot crayon ciseaux feu graphe cerveau image panier` + celles du premier style.

| Type | Réglages propres (les délais comme `valide` comptent depuis l'arrivée de l'objet) |
|---|---|
| `liste` | `titre pastille lignes [[texte,droite]] valide pas numeros barre garde` |
| `page` | `url titre sous lignes pastille` |
| `pastille`, `tampon_neon` | `titre style icone taille` / `titre sous plein couleur taille` |
| `suspendu` | `titre sous fil balance couleur` |
| `rouleau` | `de a duree unite titre sous nu centre w` |
| `cadran`, `rail` | `etapes [[nom,icone]] titre actif de` / `etapes [nom] valide [délais]` |
| `iso`, `ruche` | `couches [[nom,couleur]] referme` / `anneaux r icone allume_onde` |
| `roue`, `orbite` | `items [[nom,icone]] centre couleur duree tourne` / `mots icone couleur w h` |
| `cartes` | `cartes [[texte,icone,couleur]] angle valide` (5 cartes : `angle` ≤ 12,5) |
| `flux` | `lignes` de 3 nœuds `[nom,icone]`, `marche` |
| `viseur`, `lasso`, `tranche`, `fil` | `w h titre valide couleur` / `w h couleur duree` / `w h croix monte` / `d duree couleur` avec `x:0,y:0` |
| `ticket`, `aiguille` | `titre lignes total duree surligne` / `de a gauche droite` |
| `course`, `entonnoir`, `progression` | `lignes [[nom,%,couleur,texte]]` / `titre etages [[nom,nombre]] pas` / `titre bascule` |
| `semaine` | `titre cases {"0":"texte"…"6"} h` |
| `invite`, `voix`, `touches` | `texte cles vitesse attente` / `titre qui parle couleur` / `touches appui` |
| `application`, `podium`, `horloge`, `papier` | `icone couleur w` / `icone couleur titre` / `heures duree` / `titre scan` |
| `profil`, `commentaires`, `message` | `nom pseudo clic` / `mot attente` / `mot texte titre sous icone mascotte` (les trois temps du CTA) |

Tous les objets du premier style restent utilisables.
