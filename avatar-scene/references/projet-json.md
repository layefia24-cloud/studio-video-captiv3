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
- `poses` : voir `avatar.md`. `gros` : [début, fin, agrandissement, x facultatif].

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
| `main`, `personnage` (`pose`, `h`) | |

**Effets** : `anneau (r) · flash · reflet · confettis (n) · etincelles · bris · fissure · particules (w) · secousse (force) · arc (x2,y2) · curseur (chemin [[x,y,arrivée,durée]], clics [délais], fin)`.
Les bruitages sont **déduits** de tout cela ; `sons` sert à en ajouter.
