# Checklist avant livraison

**Tu as regardé toi-même la vidéo finale en entier (planche + passages douteux image par image), mesuré son son, et corrigé tout ce qui pouvait l'être, avant que la personne ne la voie.** Sinon, ne l'envoie pas. Vaut pour chaque version, retouches comprises.

- [ ] Chaque point du récapitulatif validé (ce qu'elle aime, ce qu'elle ne veut pas) est respecté.

## Image
- [ ] La 1re image bouge (mot qui claque, carte qui arrive, zoom) : pas d'image fixe.
- [ ] Aucun texte coupé sur les bords, aucun mot sur le visage.
- [ ] Rien d'important dans les 12 % du bas (boutons de l'application).
- [ ] Un seul mot fort à l'écran à la fois ; il apparaît en même temps que la voix (±0,1 s).
- [ ] Pas plus de 4 s sans nouveauté visuelle.
- [ ] Couleurs de marque cohérentes du début à la fin.
- [ ] Les sous-titres déjà incrustés dans la vidéo source sont cachés (`hideY`) ou évités.
- [ ] Scène de fin avec le @compte ou l'action à faire (WhatsApp, lien).

## Son
- [ ] `audio.py` passé : -14 LUFS (réseaux) ou -16 LUFS (YouTube), crête ≤ -1 dBTP, mono et stéréo au même niveau.
- [ ] Bruitages sur des événements visibles seulement ; aucun clic aux coupes.
- [ ] Si musique : 20 dB sous la voix, fondu de fin de 2 s.

## Contrôle automatique
- [ ] `rythme.py config.json` passé avant le rendu : un changement visible toutes les 0,5 à 1 s, aucun trou de plus de 1 s (sauf style calme demandé).
- [ ] Revue finale faite sur la vidéo **finie** (planche de toute la vidéo regardée image par image), défauts corrigés et rendu refait avant l'envoi.
- [ ] `qa.py` : tous les ✓ (rythme mesuré sur la vidéo, format, yuv420p + bt709, images noires ou figées, silences, volume, voix conforme au script).
- [ ] Démo d'écran : aucun e-mail, numéro ou nom de client visible.
- [ ] `zones_sures.py video.mp4` : aucun texte à lire sous l'interface de Reels, TikTok ou Shorts (planche regardée ; la détection n'est qu'un repère).

## Contenu
- [ ] Orthographe et accents vérifiés (noms, prix, FCFA avec une espace : « 6 500 FCFA »).
- [ ] Les chiffres d'exemple sont marqués « exemple ».
- [ ] Les personnes et les photos ont l'accord de leurs propriétaires.
- [ ] Aucune promesse garantie (vues, ventes, revenus).

## Fichiers
- [ ] 9:16 1080×1920 pour TikTok/Reels/Shorts ; si besoin 4:5 (1080×1350) pour le fil Facebook/Instagram.
- [ ] Moins de 60 s pour un Reel, moins de 3 min pour TikTok.
- [ ] Nom de fichier clair : `client_sujet_v1.mp4`.
- [ ] `livrer.py` : tous les formats de `marque.json`, aperçus de `_revue/` regardés (rien de coupé dans les cadres), `.srt` présent, couverture lisible.
- [ ] Couleurs, logo, @compte et voix pris dans `marque.json` (pas redemandés) ; pour un client, une ligne ajoutée à `historique.md`.
