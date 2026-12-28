# Moteur de voix du studio (français)

Fichiers du modèle **Pocket TTS** de Kyutai, au format ONNX, utilisés par `scripts/voix_libre.py` du kit
(`python3 scripts/voix_libre.py --installer` les télécharge et les vérifie). Rien à installer à la main.

- Modèle : Kyutai, [kyutai/pocket-tts](https://huggingface.co/kyutai/pocket-tts), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Conversion ONNX : KevinAHM, [pocket-tts-onnx](https://huggingface.co/KevinAHM/pocket-tts-onnx), CC BY 4.0.
- Version pour sherpa-onnx : haex-space, [pocket-tts-sherpa-onnx](https://huggingface.co/haex-space/pocket-tts-sherpa-onnx), dossier `fr`, CC BY 4.0.
- Changement fait ici : `lm_main.int8.onnx` est coupé en 4 morceaux (`.part00` à `.part03`), à recoller dans l'ordre.

Ne clone que ta propre voix, ou celle d'une personne qui a donné son accord. Pas d'imitation de quelqu'un à son insu.
