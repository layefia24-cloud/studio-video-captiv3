"""Une histoire racontée par les personnages (code D60) : une pose par phrase, sans voix. Photo i/photo.jpg à mettre (dans proj/i/).
   Copie ce fichier en <dossier>/affiche/build.py, change tout, remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> affiche
   Avec une voix : Affiche('work/words.json', …), les mêmes phrases sans t=. Poses et réglages : affiche.md"""
import sys; sys.path.insert(0,'<studio>/scripts')
from affiche_lib import *
F=Affiche(fond='papier',coin='')
P=[('inquiet','Tu ne sais pas / +quoi publier ?+',{}),('decourage','Zéro vue, / *zéro vente*',{}),('porte','Tu portes / +tout seul+',dict(mot='STRESS')),('pense','Et si tu / +changeais+ / de méthode ?',{}),('idee','Une idée / #claire#',{}),('explique','Un plan / +simple+',dict(mot='1. Écris / 2. Filme / 3. Vends')),('bureau','Tu prépares / +ta vidéo+',{}),('filme','Tu la / *filmes*',{}),('touche-ecran','Tu la / +publies+',dict(image='i/photo.jpg')),('annonce','Tu le / #dis fort#',{}),('court','Les clients / +arrivent+',{}),('livre','Tu livres / +sa commande+',dict(mot='COLIS')),('billets','Tu / *encaisses*',{}),('bravo','Et tu / #recommences#',{})]
t=0
for i,(p,s,k) in enumerate(P):
    F.scene(s,k='bonhomme',t=t,pose=p,y=.1,tr=['pousse','flou','fouet','monte'][i%4],**k);t+=2.3
F.scene('Chaque client / +compte+',k='bonhomme',t=t,y=.1,tr='flou',qui=[dict(pose='sacs',femme=1,x=.27,s=860),dict(pose='salue',x=.73,s=900,de='droite')]);t+=2.6
F.scene('Pose / +ta pancarte+',k='bonhomme',t=t,y=.1,tr='pousse',pose='panneau',femme=1,mot='OUVERT');t+=2.4
F.scene('On travaille / +ensemble+',k='bonhomme',t=t,y=.12,tr='flou',pose='serre',femme=1,tetes=['TOI','MOI'])
F.ecrire('../proj/affiche.json',fin=2.6)
