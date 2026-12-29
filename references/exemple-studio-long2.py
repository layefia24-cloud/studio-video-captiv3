"""Vidéo longue 16:9 en style « studio premium » avec les nouvelles scènes et les nouveaux passages (K36 à K88). Elle en montre beaucoup d'un coup : dans une vraie vidéo, garde deux sortes de passages.
   Copie ce fichier en <dossier>/<nom>/build.py, change tout, remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> <nom>
   voix.txt contient les phrases ci-dessous, à la suite ; laisse environ une seconde de silence après une scène qui explique. Réglages : studio.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F=Studio('work/words.json',format='16:9',acc='#c9643b',fond='charbon',marque=dict(nom='Studio Kalma'))
S,P,R,L,J=['i/'+x+'.jpg' for x in ('sac','parfum','rose','flacon','jus')]
F.scene('Une seule photo / peut porter / *toute ta vidéo.*','flotte',th='nuit',entree='lumiere',images=[S,P,R,L,J])
F.scene('Partie une, / *on prépare.*','arcs',th='blanc',tr='paupiere',entree='lumiere')
F.scene('Classe tes +images :+ le produit, l\'ambiance, le détail.','tableau',legende=False,rangeT='@Classe+0.5',colonnes=[dict(s='Le produit',items=[S,P,R]),dict(s='L’ambiance',items=[J,'i/studio.jpg',L]),dict(s='Le détail',items=[R,S])])
F.scene('Prends ta couleur / dans la +photo+ / elle-même.','palette',th='creme',tr='cote',legende=False,image=S,points=[[.15,.25],[.42,.55],[.75,.62]],noms=['Le fond','Le texte','La lumière'])
F.scene('Puis éclaire mieux / +la même image.+','avantapres',th='nuit',avant=P,terne=1,pos='50% 70%',passeT='@éclaire')
F.scene('Partie deux, / *on écrit.*','arcs',th='blanc',tr='paupiere',entree='lumiere')
F.scene('Dis simplement / +ce que tu veux voir.+','demande',th='creme',texte='Une vidéo de 20 secondes pour ce sac, fond calme, une seule couleur.',piece=dict(image=S,s='sac.jpg'),ecritT='@Dis')
F.scene('Coupe les mots en trop, et garde la phrase / +qui compte.+','corrige',tr='store',legende=False,texte='~Bonjour à tous,~ ~aujourd’hui~ je vais vous montrer ~un petit peu~ *le sac qui tient toute la semaine.*',barreT='@Coupe',surligneT='@garde')
F.scene('Une photo, ta voix, / et voilà +une vidéo.+','equation',th='nuages',tr='rayons',legende=False,items=[dict(image=S,s='Une photo',t='@photo-0.2'),dict(n='micro-studio',s='Ta voix',t='@voix-0.2')],resultat=dict(n='camera-film',s='Une vidéo',t='@vidéo-0.2'))
F.scene('Partie trois, / *on monte.*','arcs',th='blanc',tr='paupiere',entree='lumiere')
F.scene('Pose chaque plan / à +sa place :+ le problème, le produit, le détail, le prix.','frise',th='creme',legende=False,items=[dict(s='Le problème',image='i/studio.jpg',t=.25),dict(s='Le produit',image=S,t='@produit-0.2'),dict(s='Le détail',image=P,t='@détail-0.2'),dict(s='Le prix',image='etiquette',t='@prix-0.2')])
F.scene('Les images, la voix, les bruits, / tout avance +ensemble.+','pistes',tr='degrade',legende=False,images=[S,P,R,L],items=['Images','Voix','Bruits'])
F.scene('Tu compares deux versions, / et tu gardes / +la plus claire.+','compare',legende=False,th='nuit',gagnantT='@gardes',items=[dict(s='Version 1',image='i/studio.jpg',points=['Le produit se cache','Pas de prix']),dict(s='Version 2',image=S,points=['Le produit d’abord','Le prix visible'])])
F.scene('Ensuite, publie / +trois fois par semaine.+','calendrier',th='brume',tr='cote',mois='Ton mois',nb=30,jours=[1,3,5,8,10,12,15,17,19,22,24,26,29],joursT='@publie')
F.scene('Puis range tout / +au même endroit.+','aspire',th='nuages',images=[S,P,R,L,J,'i/studio.jpg'],nom='Tes modèles',aspireT='@range')
F.scene('Choisis, écris, monte, / puis +publie.+','rampe',th='nuit',legende=False,tr='cercle',items=[dict(n='appareil-photo',s='Choisir',t='@Choisis'),dict(n='bloc',s='Écrire',t='@écris'),dict(n='ciseaux',s='Monter',t='@monte'),dict(n='megaphone',s='Publier',t='@publie-0.1')])
F.scene('Ton regard / *fait le reste.*','titre',th='rideau',tr='rayons',gros=1.2,poussiere=1,entree='lumiere')
F.ecrire('../proj/long2.json',fin=1.8)
