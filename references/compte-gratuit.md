# Compte Claude gratuit (claude.ai, sans Claude Code)

Le kit marche dans un projet claude.ai normal, avec l'exécution de code. Trois choses changent :

| | Compte gratuit | Pourquoi |
|---|---|---|
| Installation | `bash <studio>/scripts/gratuit.sh` (à la place de `setup.sh`) | Chrome, FFmpeg, FFprobe et les emojis arrivent par npm, pip ou apt |
| Voix | la sienne, une voix prête ou clonée (`voix_libre.py`), ou une voix de Google | huggingface.co est bloqué ici ; le moteur léger de Voice Studio arrive par GitHub |
| Rendu | `rendu_gratuit.py`, par morceaux | une commande trop longue est coupée |

L'usage est limité par période de quelques heures : **une vidéo par conversation, 15 à 25 s si la personne ne demande rien d'autre**, peu de messages, pas de
longues lectures. Ne lis que ce fichier, `catalogue-styles.md` et le guide du style choisi ; pour Rythme ou Mascotte : `references/dynamique.md` et la partie « Le montage » de
`.claude/skills/videos-educatives-dynamiques/SKILL.md`. Le reste (`codes.md`, `lookbook.md`…) seulement si on te le demande.

**Après l'installation, obligatoire** : quand la personne demande d'installer le kit ou le découvre, dis-lui que tout est installé et envoie `bienvenue.mp4` dans la même réponse, sans attendre qu'elle la demande.

**Les styles par leur nom** (Pub Offre, Pub Preuve, Pub Studio, Pub Histoire, Affiche, Nuit, Magazine, Bonhomme, Cinéma, Silence, Rythme, Douceur, Prestige, Papier, Mascotte, Objets, Décor, Maison 3D) : lis `catalogue-styles.md`. « Montre-moi les styles » : envoie les images `catalogue-styles-1.jpg` et `-2.jpg`. **La personne choisit librement**, n'impose rien selon son métier ; tu conseilles seulement si elle dit « aide-moi à choisir ».

## Le déroulé (3 messages de la personne, pas plus)
1. **Elle donne son sujet.** Pose les questions qui manquent en un seul message (quel style, avec les deux images du catalogue ; pour qui, quelle fin elle veut,
   photos ou logo). Envoie dans la même réponse 3 hooks notés sur 10 et le script complet avec le meilleur : 45 à 65 mots,
   **une phrase par ligne**, avec la fin qu'elle a choisie :
   WhatsApp, page à visiter, abonnement, question, phrase forte, ou « Commente mot pour recevoir … » (mot en minuscules). Aucune n'est obligatoire.
2. **Elle valide et choisit la voix** (partie « La voix »). Si c'est la sienne, demande une note vocale : endroit calme, téléphone à 20 cm, le texte exact, sans phrase
   répétée. Tous les formats passent (m4a, ogg, opus, mp3, wav). Pas de voix ? Fais la vidéo sans voix : voir plus bas.
3. **Elle regarde la vidéo** et dit ce qu'elle change, avec le moment (« à 0:08 »).

## La voix : quatre choix, laisse la personne décider
1. **Sa voix enregistrée** : une note vocale.
2. **Une voix prête du studio** (8 voix) :
   ```bash
   python3 $S/scripts/voix_libre.py --installer          # une fois par conversation, 1 à 2 min
   python3 $S/scripts/voix_libre.py --voix-pretes
   python3 $S/scripts/voix_libre.py videos/riz/voix.txt --voix homme_grave --sortie videos/riz/voix_finale.wav
   ```
   Fais écouter avant : les échantillons sont dans `voix-pretes/voicestudio/<nom>.mp3`. Les plus nettes : `captiv_femme_posee`, `homme_grave`, `femme_douce`.
3. **Sa voix clonée** : 10 à 15 s de parole au calme (note vocale), puis
   `voix_libre.py --cloner note.ogg --nom ma_voix --genre femme --accord`, puis `--voix ma_voix`.
   Seulement sa voix, ou celle d'une personne qui a donné son accord. Rien n'est gardé d'une conversation à l'autre : dis-lui de mettre
   sa note vocale dans les fichiers du projet.
4. **Une voix de Google (Gemini)** : Google n'est pas joignable d'ici. Donne-lui la page
   https://assistant-studiocaptiv.pepites.workers.dev/voix : elle y met sa propre clé gratuite, colle le script, télécharge le son et te l'envoie.
   Ne lui demande jamais sa clé dans la conversation.

`voix_libre.py` : si « RELANCE » s'affiche, relance la même commande. Écris les nombres en lettres. **Fais écouter la voix avant de
fabriquer la vidéo** ; un mot mal dit : `--reprise 1` (puis 2, 3…) refait une prise, `--pas 10` est plus fin et plus lent.
Moteur Pocket TTS (Kyutai), CC-BY-4.0 : usage commercial permis, avec « Voix : Pocket TTS, Kyutai » dans la légende.

## Fabriquer
```bash
S=<studio>; mkdir -p videos/riz/work videos/proj                      # « riz » = nom court de la vidéo
bash $S/scripts/gratuit.sh                                            # une fois par conversation, environ 1 min
ffmpeg -y -i <note vocale ou voix Google> -ac 1 -ar 48000 videos/riz/voix_finale.wav   # inutile avec voix_libre.py
python3 $S/scripts/mots_estimes.py videos/riz/voix_finale.wav videos/riz/voix.txt --out videos/riz/work/words.json
# écris videos/riz/build.py (ci-dessous) ; photos de la personne dans videos/proj/
python3 $S/scripts/rendu_gratuit.py videos riz                        # à relancer tant qu'elle affiche « RELANCE »
```
**Style premium ou vidéo longue 16:9** : `build.py` part de `references/exemple-studio-court.py` ou `references/exemple-studio-long.py` (réglages dans `studio.md`) ; `rendu_gratuit.py` reconnaît le format tout seul. Une longue se fait par parties d'une minute environ.
`voix.txt` contient exactement ce qui est dit. Si la personne a changé un mot en parlant, corrige `voix.txt`.
N'utilise pas `prepare.py --words`, `aligne.py`, `recale_fin.py`, `tts.py` ni `voix_studio.py` : ils ont besoin de Whisper ou du Voice Studio complet.

### Modèle de `build.py` (testé)
```python
import sys, os; sys.path.insert(0, '<studio>/scripts')      # chemin complet du kit
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # le dossier videos/
from dyn_lib import *
W = mots(f'{D}/riz/work/words.json'); t = T(W); mot_cta(W, t)
b = [
 B(0, 'dark', 'serieuse', [big('Tes plats', y=.2, size=13, box=True), app('📸', y=.3, size=18, bg='#c13584', label='Encore un post')]),
 B(t('jours') - .1, 'panel', 'pensive', [big('0', y=.2, size=34, col='acc'), big('commande ?', y=.4, size=9, at=t('commande'))], flash=True),
 B(t('problème') - .2, 'dark', 'bras_croises', [persona(emo='🍲', name='Ta cuisine', role='elle est bonne', r=19, y=.25)]),
 B(t('première') - .2, 'black', 'mains', [big('1', y=.18, size=36, col='acc', rays=True), big('seconde', y=.4, size=11, box=True, at=t('seconde'))], flash=True),
 B(t('Un') - .1, 'panel', 'mains', [card(1, 'VAPEUR', 'Montre la vapeur', 'le plat qui fume, tout de suite', y=.27, rays=True)], flash=True),
 B(t('assiette') - .15, 'dark', 'serieuse', [app('🍽️', y=.2, size=22, bg='#3a3a3a', label='Assiette vide'), stamp('NON', y=.4, at=t('vide'))]),
 B(t('Deux') - .1, 'panel', 'bras_croises', [card(2, 'PRIX', 'Écris le prix', 'à l’écran, en gros', y=.27, rays=True)], flash=True),
 B(t('écran') - .3, 'dark', 'pouce', [dict(k='price', label='Exemple : riz au poisson', price='1 500 FCFA', y=.27)]),
 B(t('Trois') - .1, 'panel', 'mains', [card(3, 'LIVRAISON', 'Dis où tu livres', 'ton quartier, ta ville', y=.27, rays=True)], flash=True),
 B(t('Trois', 2) - .05, 'black', 'pouce', [lst([dict(t='La vapeur', s='ça donne faim'), dict(t='Le prix', s='on sait combien'), dict(t='Le lieu', s='on sait où')], title='3 secondes, 3 réponses', y=.27, rh=10, stagger=.3)]),
]
fin, tf = fin_recompense(t, 'MENU')
b.append(B(t('commente') - .2, 'dark', 'pouce', [comment('MENU', y=.27, type=.3)]))
b.append(B(tf, 'black', 'pouce', recompense('MENU', [dict(t='10 phrases', icon='💬'), dict(t='À copier', icon='📋')], tf, y=.1, dw=.23), flash=True))
cfg = ecrire(f'{D}/proj/riz.json', 'neon', W, b, fin=fin, cles=[('commande', 1), ('seconde', 1), ('vapeur', 1), ('prix', 1), ('livres', 1), ('MENU', -1)])
bruitages(cfg, f'{D}/proj/riz_sfx.json'); print(len(W), 'mots', cfg['duration'], 's', len(b), 'scènes')
```
**Autre fin que « commente »** : enlève `mot_cta(W, t)` et les trois lignes `fin, tf`, `comment(…)` et `recompense(…)`, puis `fin=fin` et
`('MENU', -1)`. Mets à la place une dernière scène sur la phrase de fin, et laisse-la au moins 2 s :
```python
f = t('Écris') - .15      # premier mot de la phrase de fin
b.append(B(f, 'black', 'pouce', [big('WhatsApp', y=.2, size=15, box=True, rays=True), pill('77 000 00 00', y=.36, at=f + .4, size=6)], flash=True))
cfg = ecrire(f'{D}/proj/riz.json', 'neon', W, b, fin=round(max(t.last() + 1.2, f + 2.5), 2), cles=[('commande', 1)])
```
`t('mot')` est le début du mot dans la voix, `t('mot', 2)` sa 2e apparition. Une nouvelle scène toutes les 1,5 à 2 s.
**Son personnage** (facultatif) : elle le crée avec ChatGPT ou Gemini et t'envoie ses planches ; suis `references/mascotte.md`, `mascotte.py` marche ici.
Sans personnage, laisse les poses dans `B(…)` : elles sont ignorées et la mise en page se recentre.
Photos de la personne : `photo('plat.jpg', y=.2, w=.5)`. Palettes : `neon` ou `terra`.

### Sans voix
Lance `python3 $S/scripts/mots_estimes.py --sans-voix videos/riz/voix.txt --out videos/riz/work/words.json` et ne mets pas de
`voix_finale.wav` : la vidéo sort avec les sous-titres et les bruitages seulement.
Les ✗ « volume » et « silence » du contrôle sont alors normaux : ne les corrige pas.
Dis à la personne d'ajouter sa voix dans TikTok ou Instagram.

### Un code du look book (« mets du P08 »)
Cherche le code dans `references/codes.md` sans le zéro (P08 = `grep -n "| P8 |"`), écris un `config.json` court (10 s au plus) et rends-le par morceaux de 3 s :
`node $S/scripts/render.mjs --config config.json --de 0 --a 3 --out m0.mp4`, puis `--de 3 --a 6`…, et assemble avec `ffmpeg -f concat`.

## Avant d'envoyer
Regarde **toutes** les planches `videos/proj/planche_riz_*.jpg`, puis 3 images en grand (début, milieu, fin :
`ffmpeg -ss 5 -i riz.mp4 -frames:v 1 v.jpg`). Texte coupé, texte sur un visage, écran vide, sous-titre en retard : corrige et relance.
Envoie ensuite la vidéo en fichier à télécharger, avec la légende (première ligne de 125 caractères au plus, 5 hashtags au plus).
Dis simplement ce que tu as vérifié, et que tu n'as pas pu écouter le son.

## Si ça bloque
- `✗ … bloqué` : Paramètres → Capacités → autoriser l'exécution de code **et** l'accès réseau (gestionnaires de paquets), puis
  ouvrir une **nouvelle** conversation dans le projet.
- « RELANCE la même commande » : normal, relance-la.
- Limite d'utilisation atteinte : la conversation reprend à l'heure affichée ; les fichiers peuvent avoir été effacés, refais alors
  l'installation et le rendu. Garde donc `voix.txt` et `build.py` dans la conversation (fichiers à télécharger).
- Face caméra : possible (`prepare.py video.mp4` sans `--words`, puis `mots_estimes.py`), 30 Mo au plus par fichier, rendu plus long.
