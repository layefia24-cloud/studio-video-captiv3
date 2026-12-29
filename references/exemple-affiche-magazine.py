"""Style magazine (codes D45, D47, D48, D51 à D59, D72, D73), sans voix. Les six photos i/*.jpg sont à remplacer par celles du client (dans proj/i/).
   Copie ce fichier en <dossier>/affiche/build.py, change tout, remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> affiche
   Avec une voix : Affiche('work/words.json', …), les mêmes phrases sans t=, et des moments '@mot'. Réglages : affiche.md"""
import sys; sys.path.insert(0,'<studio>/scripts')
from affiche_lib import *
F=Affiche(acc='#a3341f',acc2='#1d3f66',fond='papier',police='magazine',ombre='fenetre',coin='')
F.scene('&tu ne vends pas& / un / *parfum*',t=0,tr='recul',objets=[O('flacon',y=.64,s=820,couleur=1)],y=.13)
F.scene('{ce que les gens achètent} / +un souvenir+',t=2.7,tr='flou',trait='pinceau',coin='origami',objets=[O('vase-dore',y=.62,s=760,couleur=1,de='droite')])
F.scene('&regarde& / +ton client+',k='photo',t=5.4,tr='pousse',image='i/rose.jpg',objets=[O('cadeau',x=.2,y=.8,s=380,zoom=1,couleur=1)])
F.scene('',k='echo',t=8.0,tr='flou',mot='Émotion',col='#a3341f',objets=[O('coeur',y=.72,s=520,zoom=1,couleur=1)])
F.scene('+Un détail+ / fait la différence',k='voile',t=10.4,tr='iris',image='i/parfum.jpg',y=.2)
F.scene('des marques fortes / #montrent trois choses#',k='bandeaux',t=12.8,tr='flou',images=[dict(p='i/sac.jpg',s='Le geste'),dict(p='i/flacon.jpg',s='La matière'),dict(p='i/jus.jpg',s='Le moment')])
F.scene('&avant de créer& / +sois clair+',k='croquis',t=15.7,tr='monte',dessin=['reflechir'],coin='')
F.scene('',k='mots',t=18.6,tr='flou',items=['Voici','comment','nous','faisons'],coin='asterisque')
F.scene('ta gamme / +en un regard+',k='viseur',t=20.8,tr='coupe',coin='asterisque',items=[dict(n='flacon',s='Parfum'),dict(n='vase',s='Vase'),dict(n='sac',s='Sac'),dict(n='montre',s='Montre'),dict(n='coussins',s='Coussin')])
F.scene('de zéro / +à ta marque+',t=23.6,tr='pousse',trait='fil',coin='asterisque',objets=[O('billets',y=.6,s=620,couleur=1)])
F.scene('tout / +se tient+',t=26.0,tr='flou',trait='cercle',traitY=.6,coin='',objets=[O('montre',y=.6,s=560,couleur=1)])
F.scene('&notre maison& / +t’attend+ / dès demain',k='photo',t=28.4,tr='diagonale',image='i/studio.jpg',plein='bas',ombre='',objets=[O('plante',x=.82,y=.52,s=420,couleur=1,de='droite')],y=.09)
F.scene('+merci+ / &à très vite&',t=31,tr='flou',trait='fils',y=.44,objets=[O('trophee',x=.25,y=.24,s=300,couleur=1,zoom=1),O('trophee',x=.77,y=.8,s=300,couleur=1,zoom=1)])
F.ecrire('../proj/affiche.json',fin=2.4)
