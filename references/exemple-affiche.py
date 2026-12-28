"""Style papier (codes D1 à D13, D27, D30, D35 et passages), sans voix : phrases à lire et bruitages. La marque « Kalma » est inventée.
   Copie ce fichier en <dossier>/affiche/build.py, change tout, remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> affiche
   Avec une voix : Affiche('work/words.json'), les mêmes phrases sans t=, et des moments '@mot'. Réglages : affiche.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from affiche_lib import *
F=Affiche(coin='etoile',marque=dict(nom='Kalma',site='www.kalma.exemple'))
S=lambda t,k,p='',**r: F.scene(p,k,t=t,**r)
S(0,'affiche','Ta marque / a besoin / *d’histoire* / +pas de bruit+',objets=[O('megaphone',y=.66,s=820,r=-8,de='gauche',couleur=1)],attend=0)
S(3.0,'teles',items=[dict(p='Elle doit',s='Parler',t=3.55),dict(p='Elle doit',s='Montrer',t=4.25),dict(p='Elle doit',s='Rester',t=4.95)],tr='monte')
S(6.0,'faisceau','Avant / de crier / =plus fort=',tr='fouet')
S(8.6,'autour',objet=O('ampoule',s=620,r=8,couleur=1),items=[dict(s='À qui ?',t=9.1),dict(s='Pourquoi ?',t=9.6),dict(s='Où ?',t=10.1),dict(s='Quand ?',t=10.6)],tr='vrille')
S(11.7,'marches','On va / +par étapes+',items=[dict(s='L’idée',t=12.1),dict(s='L’image',t=12.7),dict(s='La vente',t=13.3)],tr='pousse')
S(14.7,'loupe','Regarde / *le détail* / +qui bloque+',tr='monte',passe=[[14.9,1.35,.5],[15.6,.28,.36],[16.8,.66,.42]])
S(17.4,'affiche','Trop / ~compliqué~',y=.2,objets=[O('ordi',y=.62,s=820,de='bas')],tr='bande')
S(20.0,'bandes','+3 questions+ / à te poser',items=[dict(s='Que veut mon client ?',t=20.9),dict(s='Que voit-il en premier ?',t=21.6),dict(s='Que doit-il faire ?',t=22.3,accent=1)],tr='fouet')
S(23.6,'bascule','Une bonne idée / +pèse plus lourd+',gauche=dict(s='Dix pubs',objet='poste'),droite=dict(s='Une idée',objet=O('ampoule',couleur=1)),penche=25.0,tr='pousse')
S(26.9,'voyage',tr='flou',etapes=[dict(phrase='Tout part / +du client+',objets=[O('loupe',y=.56,s=700,r=20)]),
 dict(phrase='+Il voit+ / [ta photo]',t=28.7,objets=[O('appareil-photo',y=.6,s=780,couleur=1)]),
 dict(phrase='+Il lit+ / #ton message#',t=30.6,objets=[O('enveloppe',y=.6,s=700,couleur=1)]),
 dict(phrase='+Il reçoit+ / *son colis*',t=32.5,objets=[O('colis',y=.62,s=700,couleur=1,tour=1)])])
S(34.9,'accolade',items=[dict(s='Une photo',t=35.1),dict(s='Un prix',t=35.5),dict(s='Une preuve',t=35.9)],bout=dict(p='et tu as',s='La confiance',t=36.9),tr='monte')
S(38.4,'fleche','Tout ça mène / +à un seul mot+',mot='Vendre',trace=39.4,tr='fouet')
S(41.2,'contact',nom='Kalma',petit='Avant de payer une pub,',slogan='soigne ton histoire',bouton='Écris-nous',items=['www.kalma.exemple','WhatsApp : 00 000 00 00'],tr='pellicule')
F.ecrire('../proj/affiche.json',fin=3.6)
