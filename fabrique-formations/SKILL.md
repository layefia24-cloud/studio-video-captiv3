---
name: fabrique-formations
description: Fabrique complète de formations vidéo au niveau de STUDIO CAPTIV (ou mieux) avec une équipe de 8 agents. Elle crée l'offre et le programme, les scripts, les modules premium 16:9 détaillés étape par étape (cadre, zooms de lecture, exemples en écran partagé, cartes au programme / à retenir / ta mission, messages à copier, parties, sous-titres, musique), les fiches mémo PDF, les pubs 9:16 de lancement et la page de vente (modèle STUDIO CAPTIV, paiement Chariow, pixel Facebook, zip Cloudflare). À utiliser dès que l'utilisateur prépare une nouvelle formation, ou en veut les modules, les pubs ou la page de vente.
---

# Fabrique de formations

Une équipe d'agents qui reproduit la façon de travailler de l'utilisateur sur STUDIO CAPTIV, du brief à la page en ligne.

**Lis d'abord `references/methode-maison.md`** : public, ton, mots à éviter, points de validation, ce qu'on ne fait jamais.

## L'équipe (`agents/`)
| Agent | Rôle | Livrable |
|---|---|---|
| `chef-de-projet-formation` | brief, ordre de travail, validations, suivi | `projet/brief.md`, `projet/suivi.md` |
| `architecte-pedagogique` | offre (promesse, prix FCFA, bonus, garantie) et programme | `projet/offre.md`, `projet/programme.md` |
| `scenariste-formation` | scripts des modules, hooks, `module_XX.json` | `projet/scripts/`, `module_XX.json` |
| `realisateur-modules` | modules premium, `.srt`, fiches mémo, teaser, images de modules | `<FORMATION>_Module_XX_premium.mp4`, PDF |
| `realisateur-pubs` | 3 à 5 pubs 9:16 avec le studio | `<FORMATION>_Pub_X.mp4` + textes d'annonce |
| `redacteur-page` | texte de la page, section par section | `projet/page/texte.md` |
| `integrateur-page` | page depuis le modèle, médias, paiement, pixel, relecture, zip | lien privé + `<Formation>_page_cloudflare.zip` |
| `critique-formation` | revue de chaque livrable avant envoi | « OK » ou corrections adressées |

Commence toujours par le **chef de projet** : « Utilise le chef-de-projet-formation pour ma nouvelle formation sur … ». Pour une seule partie : « … seulement la page de vente » ou « … seulement les pubs ».

## Les outils (`scripts/`)
- `scripts/module/transcrire.py` : transcription mot à mot d'un enregistrement (faster-whisper).
- `scripts/module/plan_module.py` : cale l'habillage sur la voix et vérifie les ancres.
- `scripts/module/module_premium.py` : fabrique le module premium (aperçu `--apercu 90`, puis complet + `.srt`).
- `scripts/module/fiches.py` : fiches mémo PDF.
- `scripts/page/captures_mobile.mjs` : captures téléphone de la page, erreurs JavaScript, débordements.
- `scripts/page/page_cloudflare.py` : contrôles de vente (paiement, pixel, fichiers) et zip Cloudflare.
Références : `references/anatomie-module.md` (module et `module.json`), `references/pubs-formation.md`, `references/page-vente.md`. Modèle de page : `modeles/page-vente-studio-captiv.html`. Exemples : `exemples/` (module, bibliothèque, charte).

## Ce dont la fabrique a besoin
- **Le studio STUDIO CAPTIV** (`<studio>`, le dossier qui contient le `SKILL.md` du kit vidéo) pour les voix, les pubs, les contrôles (`qa.py`, `planche.py`, `audio.py`) et l'équipe d'illustrations. Si ce skill est rangé dans le kit, `<studio>` est le dossier parent ; sinon, demande son emplacement (ou mets-le dans la variable `STUDIO`).
- ffmpeg, Node avec Playwright (captures de page), Python avec numpy, scipy, Pillow, soundfile, faster-whisper (installés par `<studio>/scripts/setup.sh`) et reportlab (`pip install reportlab`).

## Installer
- **Claude Code** : copie ce dossier dans `~/.claude/skills/fabrique-formations/` et les agents dans `~/.claude/agents/` (`cp agents/*.md ~/.claude/agents/`).
- **claude.ai (téléphone ou navigateur)** : envoie le zip du dossier dans Paramètres → Capacités → Skills. Sans sous-agents, Claude joue les 8 rôles l'un après l'autre en lisant chaque fichier de `agents/` : même méthode, même exigence. La fabrication des modules demande un ordinateur ou une session Claude Code (calcul vidéo long).

`<fab>` = ce dossier dans toutes les commandes.
