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

## Installer

**Windows, ou si tu veux l'interface** : installe l'application depuis la page des versions (github.com/debpalash/VoiceStudio/releases), fichier `VoiceStudio-<version>-…exe`. Sur Mac Apple Silicon : `brew tap debpalash/tap && brew install --cask debpalash/tap/voicestudio`. Dans l'application, ouvre le catalogue des modèles (Model Catalogue), installe **VoxCPM2** et choisis-le comme moteur. L'application écoute sur `http://127.0.0.1:3900`, comme la version sans interface.

**Linux ou Mac, sans interface** (ce que Claude utilise dans une session) :
```bash
bash <studio>/outils/voicestudio/installer.sh     # une fois : git, bun, uv et ffmpeg requis
bash <studio>/outils/voicestudio/demarrer.sh &    # à chaque session
python3 <studio>/scripts/voix_studio.py --sante    # doit répondre {"status": "ok" …}
```
L'installation prend plusieurs Go (PyTorch). La première voix télécharge le modèle VoxCPM2 (plusieurs Go) depuis Hugging Face. Sans carte graphique, ça marche mais c'est lent : environ 7 s de calcul par seconde de voix (mesuré : 30 s pour une phrase de 4,5 s), soit 3 à 4 min pour 30 s de voix.

Dans une session Claude en ligne, le réseau doit laisser passer `download.pytorch.org`, `download-r2.pytorch.org` et Hugging Face.

## Voix prêtes du kit (le plus simple)

Deux voix de femme déjà choisies, rangées dans `voix-pretes/voicestudio/` (référence `.wav`, échantillon `.mp3` à écouter, fiche `voix.json`) :

| Nom | Ton |
|---|---|
| `captiv_femme_pub` | publicitaire, dynamique, souriant |
| `captiv_femme_posee` | posé, naturel, confiant |

```bash
python3 <studio>/scripts/voix_studio.py --voix-pretes                       # la liste
python3 <studio>/scripts/voix_studio.py voix.txt --voix-prete captiv_femme_pub --sortie work/voix_ia.wav
```
La première fois, le script enregistre la voix dans VoiceStudio à partir de sa référence, puis s'en sert : c'est la même voix d'une vidéo à l'autre, et d'une installation à l'autre.

## Créer une nouvelle voix

1. **Trouver la voix** : fais 2 ou 3 essais sur la première phrase avec des descriptions différentes, envoie-les, fais choisir.
   ```bash
   python3 <studio>/scripts/voix_studio.py voix.txt --essai --sortie voix/essai_a.wav \
     --decrire "jeune femme africaine, voix chaleureuse et souriante, ton publicitaire, débit dynamique"
   ```
   La description s'écrit en anglais ou en français ; précise âge, genre, timbre, émotion, débit. **Attention : relancer la même description, même avec le même `--seed`, donne une voix un peu différente** (VoxCPM2 n'est pas reproductible). L'essai choisi est donc LA voix : garde son fichier.
2. **Figer la voix** : ajoute l'essai choisi aux voix prêtes. Copie-le dans `voix-pretes/voicestudio/<nom>.wav` et ajoute une entrée dans `voix.json` (nom, genre, ton, référence, **texte exact dit dans l'essai**, description). Ensuite `--voix-prete <nom>`. (Autre façon : dans l'application, Voice Clone → Add a new voice, puis `--voix "Nom"` ; `--liste-voix` affiche les voix enregistrées.)
3. **Toute la voix off** avec cette voix : `--voix-prete <nom>`. Un long texte est découpé en phrases entières puis recollé, sans changer de voix.
4. **Contrôle** : `python3 <studio>/scripts/voix_cri.py work/voix_ia.wav` (la voix ne doit pas crier), puis la suite habituelle (`prepare.py work/voix_ia.wav --audio-only --words`).

Options utiles : `--style "calme et posé"` (consigne de ton), `--vitesse 1.1`, `--langue fr`. Les mots mal dits se corrigent dans `voix-pretes/prononciation.json`, comme pour `tts.py`.

## Si ça ne marche pas

- `VoiceStudio ne répond pas` : il n'est pas lancé (`demarrer.sh`, ou l'application ouverte), ou il est ailleurs (`VOICESTUDIO_URL=http://adresse:3900`).
- `403 … licence` : le modèle demande d'accepter sa licence dans l'application avant le premier usage.
- Une erreur sur le modèle : il n'est pas encore téléchargé ou pas installé ; ouvre le catalogue des modèles de l'application, ou regarde le journal du terminal de `demarrer.sh`.
- Protégé par une clé : `VOICESTUDIO_TOKEN=…` (ne l'écris jamais dans un fichier du projet).
