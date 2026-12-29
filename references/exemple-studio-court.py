"""Vidéo courte 9:16 en style « studio premium » (famille K), avec voix et personne filmée. Copie ce fichier en <dossier>/<nom>/build.py, change tout,
   remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> <nom>
   voix.txt contient les phrases ci-dessous, à la suite. Réglages : studio.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F=Studio('work/words.json',format='9:16',acc='#b8863b',fond='creme')
F.scene('Ton prix / *fait peur ?*','visage',video='p916.mp4',debut=0)          # ta vidéo face caméra, dans proj/ (enlève debut= si c'est elle qui porte la voix)
F.scene('Le problème, / ce n\'est pas +le prix.+','collage',th='blanc',sujet='femme-telephone',mot='PRIX',motT='@problème')
F.scene('C\'est / *ce que tu montres* / avant.','mur',th='nuages',images=['i/sac.jpg','i/parfum.jpg','i/rose.jpg','i/flacon.jpg'])
F.scene('Montre d\'abord / +ton produit de près.+','schema',image='i/sac.jpg',items=[dict(s='le cuir',vers=[.75,.8],xy=[.8,.85],t='@abord'),dict(s='la couture',vers=[.62,.55],xy=[.8,.255],t='@produit'),dict(s='la poignée',vers=[.3,.2],t='@près',xy=[.2,.255])])
F.scene('Puis / +tout ce que le client+ / reçoit.','jetons',th='blanc',items=[dict(n='sac-main',s='Le sac',t='@Puis'),dict(n='boite-carton',s='La boîte',t='@client-0.2'),dict(n='scooter',s='La livraison',t='@reçoit-0.1')])
F.scene('Ajoute une preuve / et +une garantie.+','seuil',seuil='Il a confiance',items=[dict(n='appareil-photo',s='Photo',t='@Ajoute+0.3'),dict(n='bulle',s='Avis',t='@preuve'),dict(n='bouclier',s='Garantie',t='@garantie')])
F.scene('Et seulement après, / donne +ton prix.+','prix',th='plein',tr='lumiere',image='sac-main',prix='15 000 F',prixT='@seulement+0.2',pastille='Livraison comprise')
F.scene('Montrer, rassurer, vendre.','eclats',th='nuages',legende=False,items=[dict(s='Montrer',t='@Montrer-0.1'),dict(s='Rassurer',t='@rassurer-0.1'),dict(s='Vendre',t='@vendre-0.1')])
F.scene('Garde cette vidéo / pour ta / *prochaine annonce.*','titre',th='creme',tr='lumiere',y=.42,objets=[O('telephone',x=.5,y=.72,s=520,t='@Garde+0.2')])
F.ecrire('../proj/court.json',fin=1.8)
