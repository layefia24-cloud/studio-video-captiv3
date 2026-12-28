# Voix off de qualité avec VoiceStudio

VoiceStudio (github.com/debpalash/VoiceStudio, licence AGPL-3.0) est une application libre qui fait tourner des moteurs de voix IA sur ta propre machine : voix décrite en mots, clonage d'une voix autorisée, doublage, transcription. Le kit ne contient pas VoiceStudio, il s'en sert :
- `outils/voicestudio/installer.sh` le télécharge depuis son dépôt officiel et l'installe ;
- `outils/voicestudio/demarrer.sh` le lance sans interface ;
- `scripts/voix_studio.py` lui envoie le texte de la voix off et récupère `work/voix_ia.wav`.

## Licences : quel moteur pour quelle vidéo

| Moteur (`--moteur`) | Français | Créer une voix en la décrivant | Clonage | Licence des poids | Pub, vidéo qui vend |
|---|---|---|---|---|---|
| **`voxcpm2`** (défaut du kit) | ✅ | ✅ | ✅ | Apache-2.0 | ✅ |
| `pockettts` (Kyutai) | ✅ | — | ✅ | CC-BY-4.0 (citer Kyutai) | ✅ avec la mention |
| `moss-tts-nano` | ✅ | — | ✅ | Apache-2.0 | ✅ |
| `omnivoice` (défaut de VoiceStudio, et de `tts.py`) | ✅ | — | ✅ | **CC-BY-NC** | ❌ non commercial |

Le code d'OmniVoice est en Apache-2.0, mais ses **poids** sont en CC-BY-NC (fiche du modèle k2-fsa/OmniVoice sur Hugging Face). Pour toute vidéo qui vend, utilise `voxcpm2`. `voix_studio.py` affiche un avertissement si un moteur non commercial est choisi.

On ne clone que **sa propre voix ou une voix dont on a l'accord écrit**.

**Sans carte graphique, ou sans accès à Hugging Face (compte Claude gratuit)** : `scripts/voix_libre.py` utilise seulement le moteur Pocket TTS, avec les mêmes voix prêtes et le clonage. Voir `references/compte-gratuit.md`, partie « La voix ».

## Installer

**Windows, ou si tu veux l'interface** : installe l'application depuis la page des versions (github.com/debpalash/VoiceStudio/releases), fichier `VoiceStudio-<version>-…exe`. Sur Mac Apple Silicon : `brew tap debpalash/tap && brew install --cask debpalash/tap/voicestudio`. Dans l'application, ouvre le catalogue des modèles (Model Catalogue), installe **VoxCPM2** et choisis-le comme moteur. L'application écoute sur `http://127.0.0.1:3900`, comme la version sans interface.

**Linux ou Mac, sans interface** (ce que Claude utilise dans une session) — une seule commande, seulement quand on veut des voix IA :
```bash
bash <studio>/outils/voicestudio/preparer.sh
```
Elle installe VoiceStudio s'il n'est pas là, le lance s'il ne tourne pas et attend qu'il réponde. On peut la relancer sans risque. (Pour faire étape par étape : `installer.sh` une fois, puis `demarrer.sh &` à chaque session, puis `voix_studio.py --sante`.)
L'installation prend plusieurs Go (PyTorch). La première voix télécharge le modèle VoxCPM2 (plusieurs Go) depuis Hugging Face. Sans carte graphique, ça marche mais c'est lent : environ 7 s de calcul par seconde de voix (mesuré : 30 s pour une phrase de 4,5 s), soit 3 à 4 min pour 30 s de voix.

Dans une session Claude en ligne, le réseau doit laisser passer `download.pytorch.org`, `download-r2.pytorch.org` et Hugging Face.

## Voix prêtes du kit (le plus simple)

Huit voix déjà choisies, rangées dans `voix-pretes/voicestudio/` : pour chacune une référence `.wav`, un échantillon `.mp3` sur la même phrase (« Avec Studio Captive, tu crées des vidéos qui arrêtent le scroll… ») pour comparer, et une fiche dans `voix.json`.

| Nom | Ton |
|---|---|
| `captiv_femme_pub` ★ | publicitaire, dynamique, souriant — **à proposer en premier** ; exemple de pub complète : `captiv_femme_pub_exemple_pub.mp3` |
| `captiv_femme_posee` | posé, naturel, confiant |
| `femme_energique` | pétillant, enthousiaste |
| `femme_douce` | doux, intime, confidence (témoignage) |
| `femme_formatrice` | net, assuré (tutos, modules) |
| `homme_pub` | chaleureux, énergique, publicitaire |
| `homme_grave` | grave, calme, narrateur |
| `homme_decontracte` | décontracté, comme entre amis |

```bash
python3 <studio>/scripts/voix_studio.py --voix-pretes                       # la liste
python3 <studio>/scripts/voix_studio.py voix.txt --voix-prete homme_grave --sortie work/voix_ia.wav
```
La première fois, le script enregistre la voix dans VoiceStudio à partir de sa référence, puis s'en sert : c'est la même voix d'une vidéo à l'autre, et d'une installation à l'autre. Chaque morceau est contrôlé (`voix_cri.py`) et régénéré s'il crie (jusqu'à 3 fois, `--essais-cri`).

## Cloner une voix

Seulement **ta propre voix, ou une voix dont tu as l'accord écrit**.

1. Enregistre 10 à 20 s de parole naturelle au téléphone : une seule personne, au calme, sans musique. Une note vocale WhatsApp (`.ogg`), un `.m4a`, `.mp3` ou `.wav` conviennent. Au-delà de 20 s, le script garde les 20 premières secondes environ, coupées sur un silence.
2. ```bash
   python3 <studio>/scripts/voix_studio.py --cloner ma_note.ogg --nom ma_voix --genre femme --accord
   ```
   Le script nettoie l'enregistrement, le transcrit (faster-whisper ; ou donne le texte exact avec `--texte-ref`), l'ajoute aux voix prêtes et crée un échantillon `voix-pretes/voicestudio/ma_voix.mp3` à écouter.
3. Ensuite : `voix_studio.py voix.txt --voix-prete ma_voix`. Pour refaire le clone avec un meilleur enregistrement : même commande avec `--remplacer`.

## Créer une nouvelle voix

1. **Trouver la voix** : fais 2 ou 3 essais sur la première phrase avec des descriptions différentes, envoie-les, fais choisir.
   ```bash
   python3 <studio>/scripts/voix_studio.py voix.txt --essai --sortie voix/essai_a.wav \
     --decrire "jeune femme africaine, voix chaleureuse et souriante, ton publicitaire, débit dynamique"
   ```
   La description s'écrit en français ou en anglais (pour une voix d'homme, l'anglais marche mieux : « A young African man with a warm male voice… ») ; précise âge, genre, timbre, émotion, débit. **Attention : relancer la même description, même avec le même `--seed`, donne une voix un peu différente** (VoxCPM2 n'est pas reproductible). L'essai choisi est donc LA voix : garde son fichier.
2. **Figer la voix** : `python3 <studio>/scripts/voix_studio.py --figer voix/essai_a.wav --nom ma_voix_pub --genre femme --ton "…" --decrire "<la même description>"` l'ajoute aux voix prêtes (référence, texte, fiche, échantillon). L'essai doit durer au moins 3 s : écris une phrase assez longue. Ensuite `--voix-prete <nom>`. (Autre façon : dans l'application, Voice Clone → Add a new voice, puis `--voix "Nom"` ; `--liste-voix` affiche les voix enregistrées.)
3. **Toute la voix off** avec cette voix : `--voix-prete <nom>`. Un long texte est découpé en phrases entières puis recollé, sans changer de voix.
4. **Contrôle** : le script vérifie déjà que la voix ne crie pas ; écoute quand même, puis la suite habituelle (`prepare.py work/voix_ia.wav --audio-only --words`).

Options utiles : `--style "calme et posé"` (consigne de ton), `--vitesse 1.1`, `--langue fr`. Les mots mal dits se corrigent dans `voix-pretes/prononciation.json`, comme pour `tts.py`.

## Si ça ne marche pas

- `VoiceStudio ne répond pas` : il n'est pas lancé (`demarrer.sh`, ou l'application ouverte), ou il est ailleurs (`VOICESTUDIO_URL=http://adresse:3900`).
- `403 … licence` : le modèle demande d'accepter sa licence dans l'application avant le premier usage.
- Une erreur sur le modèle : il n'est pas encore téléchargé ou pas installé ; ouvre le catalogue des modèles de l'application, ou regarde le journal du terminal de `demarrer.sh`.
- Protégé par une clé : `VOICESTUDIO_TOKEN=…` (ne l'écris jamais dans un fichier du projet).
