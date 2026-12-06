# Anatomie d'un module premium (et son module.json)

## Ce que voit l'élève
1. **Ouverture (0–15 s)** : la promesse du module en une phrase + ce qu'il saura faire à la fin. Module 1 seulement : un **teaser de résultats** (les plus belles vidéos faites avec la méthode, 1 à 2 s chacune, un mot par vidéo), puis « tout est parti d'un message tapé sur un téléphone ».
2. **Carte « AU PROGRAMME »** : 4 à 7 lignes qui s'allument au moment où elles sont dites.
3. **Parties** : grand repère « PARTIE 2 / 7 » au début de chaque partie, puis rappel discret en bas à gauche ; barre de progression fine en bas.
4. **Démonstrations** : l'écran enregistré (téléphone de préférence), cadré, avec zoom de lecture automatique sur ce qu'il faut lire.
5. **Exemples en écran partagé** : quand on parle d'un type de vidéo, on le MONTRE (« EXEMPLE FAIT AVEC LE STUDIO » + la vidéo verticale dans un cadre lumineux), 6 à 7 s.
6. **Messages à copier** : chaque phrase que l'élève doit taper dans Claude apparaît dans une carte « MESSAGE À COPIER » (« Mets sur pause pour le recopier »), 6 à 10 s.
7. **Listes** quand on énumère (« LES 6 OUTILS DE TON STUDIO »).
8. **À RETENIR** : 3 à 4 phrases courtes, puis **TA MISSION** : 3 à 4 actions cochables + temps estimé (« Mets sur pause et fais-la maintenant »).
9. **Fiche mémo PDF** : une page par module, avec les minutages, à retenir, messages à copier (texte sélectionnable) et mission.
10. **Sous-titres** incrustés + `.srt`.

Règles pédagogiques (Clark & Mayer, Make It Stick) : une idée par écran ; montrer en même temps que dire ; pas de texte long à l'écran pendant que la voix parle d'autre chose ; un exemple concret de la cible pour chaque notion ; une mission pratique à chaque module ; rappels du module précédent au début (« au module 1, je t'ai demandé… »).

## La voix
- **Voix de l'utilisateur** (enregistrement d'écran + micro) accélérée ×1,1 : c'est la méthode par défaut, la plus authentique.
- **Voix clonée** de l'utilisateur, avec son accord, quand il veut réécrire un passage sans se réenregistrer (outil `tts.py --ref` du studio) ; ou **voix IA** du studio si l'utilisateur le demande.
- Rythme cible : 150 à 170 mots par minute après accélération ; pas de silence de plus de 1,2 s (coupe-le dans l'enregistrement).

## module.json (un par module)
```json
{
 "numero": "02",
 "titre": "Installe ton studio et fais-le travailler pour toi",
 "source": "enregistrements/m02.mp4",
 "transcription": "travail/tr_m02.json",
 "vitesse": 1.1,
 "bibliotheque": "bibliotheque.json",
 "inserts": [[175, "02_facecam", 6.5, "Face caméra : rushs coupés"], [231, "05_motion", 7]],
 "corrections": [["\\bCloud\\b", "Claude"], ["coupe de ruche", "coupe de rush"]],
 "programme": {"ancre": "dans ce module six choses", "items": [["Comment ton studio est rangé", "comprendre comment"]], "fin": "commençons par comprendre"},
 "parties": [["Les 3 pièces de ton studio", "commençons par comprendre"], ["La boîte à outils", "ouvrant la boîte"]],
 "listes": [{"titre": "LES 6 OUTILS DE TON STUDIO", "ancre": "six outils déjà", "items": [["La coupe de rush", "la coupe de ruche"]], "fin": "on les voit un par un"}],
 "a_retenir": {"ancre": "retiens quatre choses", "items": [["Une vidéo = une session", "deux une vidéo"]]},
 "mission": {"ancre": "ta mission pour ce module", "items": [["Vérifie tes 4 coches", "ouvre une nouvelle session"]], "fin": "on se retrouve", "duree": "≈ 45 min"},
 "messages": [{"texte": "Mes vidéos sont toujours en français, avec mes couleurs.", "ancre": "mes vidéos sont toujours", "duree": 9, "label": "UNE LIGNE À AJOUTER AUX INSTRUCTIONS"}],
 "travail": "travail/m02",
 "sortie": "Module_02_premium.mp4"
}
```
- **Ancres** = 2 à 6 mots consécutifs tels que Whisper les a écrits (voir `travail/tr_mXX.txt`), en minuscules sans ponctuation. Whisper déforme parfois (« la coupe de ruche ») : l'ancre suit la transcription, le texte affiché reste juste.
- **inserts** : `[seconde dans l'enregistrement d'origine, clé de la bibliothèque, durée affichée, légende facultative]`.
- `bibliotheque.json` : `{"clé": ["chemin/video.mp4", seconde de départ, "Légende par défaut"]}` (les vidéos d'exemple de la formation).
- `charte.json` (même dossier, facultatif) : `marque`, `signature`, `accent`, `creme`, `fond`, `halo`, `nuit`, `etiquette_exemple`, `fin_fiche`. Sans fichier : charte STUDIO CAPTIV.

## Commandes (`<fab>` = dossier de ce skill)
```bash
python3 <fab>/scripts/module/transcrire.py enregistrements/m02.mp4 --out travail/tr_m02.json   # 1. transcription
python3 <fab>/scripts/module/plan_module.py module_02.json                                     # 2. ancres OK ? chevauchements ?
python3 <fab>/scripts/module/module_premium.py module_02.json --apercu 90                      # 3. aperçu à faire valider
python3 <fab>/scripts/module/module_premium.py module_02.json                                  # 4. module complet + .srt
python3 <fab>/scripts/module/fiches.py module_*.json --out Fiches_memo.pdf                     # 5. fiches mémo
```
Dépendances : ffmpeg, Python avec numpy, scipy, Pillow, soundfile, reportlab, faster-whisper (toutes installées par le `setup.sh` du studio, sauf reportlab : `pip install reportlab`). Durée de calcul : environ 1 à 2 fois la durée du module sans carte graphique.

## Vérification d'un module (avant de l'envoyer)
- Planche d'images toutes les 20 s (`python3 <studio>/scripts/planche.py Module_02_premium.mp4 --pas 20`) : rien de coupé, cartes lisibles, aucun écran noir, exemples bien choisis.
- Transcription de la vidéo finale comparée au script : rien n'est coupé.
- `python3 <studio>/scripts/qa.py Module_02_premium.mp4 --format 16:9 --rythme non` : niveau sonore, crêtes, silences.
