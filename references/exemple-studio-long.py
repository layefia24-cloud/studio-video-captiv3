"""Vidéo longue 16:9 en style « studio premium » (famille K), avec voix et personne filmée. Copie ce fichier en <dossier>/<nom>/build.py, change tout,
   remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> <nom>
   voix.txt contient les phrases ci-dessous, à la suite. Réglages : studio.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F=Studio('work/words.json',format='16:9',acc='#c9643b',fond='charbon')
V=dict(video='p169.mp4',debut=0)                       # ta vidéo face caméra, dans proj/ (enlève debut= si c'est elle qui porte la voix)
F.scene('Ton client décide / en *trois secondes.*','visage',cote='gauche',**V)
F.scene('Il regarde ta vidéo, ou il passe à la suivante.','eclats',th='nuages',legende=False,items=[dict(s='Il regarde.',t='@regarde-0.2'),dict(s='Il passe.',t='@passe-0.2')])
F.scene('Voici comment préparer / une +vidéo claire,+ / en trois parties.','carrousel',th='charbon',legende=False,items=[dict(s='La couleur',image='palette-peinture',t='@Voici'),dict(s='Le texte',image='texte',t='@préparer'),dict(s='Le plan',image='bloc',t='@claire')])
F.scene('Partie une, *la couleur.*','chapitre',th='rideau',tr='lumiere',n=1,legende=True,images=['i/sac.jpg','i/rose.jpg','i/parfum.jpg','i/flacon.jpg'])
F.scene('Choisis ta couleur dans l\'image elle-même.','cible',legende=False,image='i/sac.jpg',pos='50% 78%',boite=[.12,.42,.3,.44],mot='Le cuir : ma couleur',t0='@Choisis')
F.scene('Soixante pour cent de calme, trente pour cent de ta marque, et dix pour cent d\'accent.','parts',th='charbon',legende=False,items=[dict(p='60 %',s='Du calme',t='@Soixante'),dict(p='30 %',s='Ta marque',t='@trente'),dict(p='10 %',s='L’accent',t='@dix')])
F.scene('Partie deux, *le texte.*','chapitre',th='rideau',tr='lumiere',n=2)
F.scene('Des mots fins, / et *un seul mot fort.*','titre',th='creme',aligne='escalier',x=.24,gros=1.25)
F.scene('Partie trois, *le plan.*','chapitre',th='rideau',tr='lumiere',n=3)
F.scene('Pour chaque phrase, / demande-toi / +ce qu\'on peut montrer.+','reseau',th='nuages',legende=False,coeur='bloc',entrees=['Une phrase du script'],sorties=[dict(s='Un chiffre',t='@demande'),dict(s='Un objet',t='@peut'),dict(s='Une preuve',t='@montrer')])
F.scene('Un chiffre / devient +une colonne.+','colonnes',th='charbon',items=[dict(v=1,p='1',s='Jour 1',t='@Un'),dict(v=4,p='4',s='Jour 2',t='@chiffre'),dict(v=9,p='9',s='Jour 3',t='@colonne-0.3')])
F.scene('Un prix / devient +un reçu.+','recu',th='creme',nom='Commande',items=[dict(s='Sac en cuir',p='15 000 F',t='@Un'),dict(s='Livraison',p='2 000 F',t='@prix')],total='17 000 F',totalT='@reçu-0.2')
F.scene('Une liste / devient +des étapes.+','phases',th='charbon',items=[dict(s='Écrire',t='@Une',image='texte'),dict(s='Filmer',t='@devient',image='video'),dict(s='Publier',t='@étapes',image='page')])
F.scene('Quand la phrase est simple, laisse *ton visage* parler.','visage',legende=False,video='p169.mp4',debut=3)
F.scene('Tu écris, tu prépares, tu dessines, puis tu animes.','parcours',th='rideau',legende=False,items=[dict(s='Écrire',image='texte',t='@écris'),dict(s='Préparer',image='bloc',t='@prépares'),dict(s='Dessiner',image='crayon-bois',t='@dessines'),dict(s='Animer',image='video',t='@animes')])
F.scene('+Une idée,+ / +une image,+ / *un mot fort.*','titre',th='nuages',tr='lumiere')
F.ecrire('../proj/long.json',fin=1.8)
