# voice.md — STUDIO CAPTIV

Voix de la marque pour le pack instagram-agent (`.claude/skills/ig-*`). Toutes
les skills du pack lisent ce fichier : `python3 scripts/ig_fr.py installer` le
copie dans `~/.claude/instagram/voice.md`. Modèle d'origine (anglais) :
`references/ig-voice-modele.md`. Les lignes « à compléter » attendent une
réponse de la personne : ne les invente pas.

## Qui on est

- **Nom :** STUDIO CAPTIV (formation vidéo)
- **Compte :** à compléter
- **Ce qu'on fait, en une phrase :** on apprend à faire des vidéos courtes qui
  captivent, avec l'IA, et on montre chaque jour un outil IA utile (Challenge IA).
- **À qui on parle :** des créateurs, freelances et petits commerçants
  francophones, surtout en Afrique de l'Ouest, qui vendent sur Instagram,
  TikTok et WhatsApp et veulent des vidéos sans y passer des heures.
- **Ce qu'on vend :** la formation STUDIO CAPTIV (les vidéos publicitaires la
  vendent ; les vidéos non publicitaires donnent de la valeur et font commenter).

## Comment on parle

- **Langue :** français simple, tutoiement, toujours.
- **Ton :** comme un vocal à un ami qui s'y connaît. Direct, concret, calme.
  Jamais crié : chaque voix off passe par `scripts/voix_cri.py`.
- **Voix off :** voix IA du kit `captiv_femme_pub` (celle des hooks 13 à 15),
  pas de visage pour les vidéos de veille.
- **Cadence :** environ 240 mots par minute à l'oral (mesuré : 219 à 262).
  `ig_fr.py beats` l'utilise par défaut.
- **Mots qu'on utilise :** gratuit, exact, en une phrase, je te l'envoie,
  colle, tape, ton (téléphone, boutique, WhatsApp), FCFA, franc.
- **Ce qu'on ne dit jamais :** « arrête de scroller », « dans cette vidéo »,
  « abonne-toi pour plus », « révolutionnaire », « incontournable »,
  « change la donne », « garanti », toute promesse de gains.
- **Exemples :** tirés du quotidien quand c'est naturel (boutique, transfert
  d'argent, WhatsApp Business, FCFA).
- **Emoji dans les légendes :** rarement, un au plus.
- **Musique :** aucune.

## Format des vidéos non publicitaires (Challenge IA)

- Ouverture fixe : « Challenge IA. » (ou « Jour N du challenge IA. »), puis le hook.
  `ig_fr.py` la retire avant de noter le hook.
- 35 à 45 secondes, un seul message, une démo montrable à l'écran.
- Toute l'information vérifiée de la source : vrais noms, vrais chiffres, vrais liens.
- Fin : « Commente MOT » — un mot court en majuscules, dit à voix haute et
  écrit à l'écran — et la ressource arrive en DM.

## Nos positions

1. Une vidéo qui captive continue de vendre des semaines après sa publication ;
   une pub s'arrête quand le budget s'arrête.
2. La régularité et un style reconnaissable comptent plus que le matériel.
3. L'IA gratuite suffit pour commencer, à condition de savoir quoi lui demander.

## Interdits

- Pas de conseil financier, pas de « garanti », pas de gains promis.
- Ne jamais reprendre une affirmation qu'on ne peut pas vérifier.
- Pas de faux chiffres ni de faux témoignages : si un chiffre manque, écrire
  `{{ton chiffre}}` et le signaler.
- Jamais le même visage deux fois à l'écran en même temps.

## Preuves utilisables

- à compléter (résultats réels d'élèves, chiffres du compte)

## La demande

- **Mot-clé :** un par vidéo (PHOTO, WEEKEND, BOURSE…), jamais celui du concurrent.
- **Ce qu'il envoie :** la ressource de la vidéo, par message privé (DMdaddy).
- **Où va le lien :** à compléter (page des ressources)
