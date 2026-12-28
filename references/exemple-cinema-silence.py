"""Effets forts et passages (codes C32 à C45), sans voix : phrases à lire et bruitages. La boutique « Kalma » et ses chiffres sont inventés.
   Copie ce fichier en <dossier>/silence/build.py, change tout, et mets tes images dans <dossier>/proj/i/ (rose, sac, parfum, flacon, jus, studio en .jpg).
   Remplace <studio> par le dossier du kit. Tout faire d'un coup : python3 <studio>/scripts/rendu_gratuit.py <dossier> silence
   La dernière image est la même que la première : la vidéo tourne en boucle. Réglages : cinema.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from cine_lib import *
F=Film(acc='#f5761a'); I=lambda n:f'i/{n}.jpg'
OR,BL,JA,VI='#f5761a','#0b4fe0','#ffd02e','#6b3df0'
S=lambda t,k,p='',**r: F.scene(p,k,t=t,**r)
liste=dict(blocs=[dict(k='titre',s='Mes produits'),dict(k='carte',t='Ventes du jour (exemple)',v='48 500 F',s='12 commandes',bg=BL,g='✨')]+[dict(k='ligne',t=a,s=b,v=c,img=I(d)) for a,b,c,d in [('Parfum Rose','12 en stock','12 500 F','rose'),('Sac cuir','8 en stock','15 000 F','sac'),('Brume','5 en stock','9 000 F','parfum'),('Sérum','7 en stock','11 000 F','flacon'),('Jus frais','20 en stock','1 000 F','jus')]])
detail=dict(blocs=[dict(k='ligne',t='Sac cuir',s='8 en stock',v='15 000 F',img=I('sac')),dict(k='grand',img=I('sac'),h=420),dict(k='texte',s='Cuir souple, fait main.\nLivré chez toi.',t=34),dict(k='choix',t='Livraison à domicile',on=True),dict(k='btn',s='Commander',bas=1)])
merci=dict(fond=OR,col='#fff',blocs=[dict(k='texte',s=' ',t=120),dict(k='grand',g='✅',h=340),dict(k='texte',s='C’est commandé !',t=56,w=800,al='center'),dict(k='texte',s='On te livre demain.',t=32,al='center')])
S(0,'duo',ecrans=[liste,detail],pose=1,part=.75)
S(1.15,'mot',texte='Regarde.',balaye=['#f5761a','#ffd02e'],tr='zoom')
S(2.4,'annees','Tu vends toute la semaine, même',legende=True,mots=['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi'],grand='Dimanche',arrive=4.6)
S(6.0,'code',lignes=[dict(s='g[// ta boutique]',dit=False),dict(s='c[vends](o[partout])',t0=6.15,t1=6.8),dict(s='',t0=6.8,t1=6.82),dict(s='g[// Claude écrit]',t0=6.95,t1=7.15,ok=7.7),dict(s='c[site] = c[créer](',t0=7.1,t1=7.35,ok=7.8),dict(s='v["Kalma"]',i=1,t0=7.3,t1=7.5,ok=7.9),dict(s=')',t0=7.45,t1=7.55,ok=8.0)],recul=8.5)
S(9.9,'armee','Tes clients sont *déjà là*',tr='flash',a=[dict(g='🛍️',bg='#fff'),dict(g='💬',bg=OR),dict(g='📦',bg='#fff')],avance=1,eteint=12.0,entree='tombe')
S(12.35,'passe',fonds=[OR,BL],ecrans=[dict(fond='#ffe2c9',blocs=[dict(k='texte',s='9:41',t=150,w=800,al='center'),dict(k='grand',g='🌅',h=300),dict(k='ligne',t='Kalma',s='Nouvelle commande',g='🛍️',v='12 500 F')]),dict(blocs=[dict(k='titre',s='Ma journée'),dict(k='carte',t='Reçu aujourd’hui (exemple)',v='12 500 F',compte=0,t0=14.2,t1=15,s='1 commande',bg='#141517',g='💰'),dict(k='ligne',t='Parfum Rose',s='À préparer',v='1',img=I('rose')),dict(k='ligne',t='Livraison',s='Demain matin',g='🛵'),dict(k='ligne',t='Cliente',s='Elle a payé',g='💛'),dict(k='btn',s='Préparer le colis',bas=1)])],de=2,a=1,sort=13.1,passe=13.8,pose=14.9)
S(16.0,'rentre',seul='#ffd02e',fond2=VI,ecran=dict(blocs=[dict(k='titre',s='Nouveautés'),dict(k='grand',g='👜',h=430,bg=JA),dict(k='texte',s='Sac',t=64,w=800),dict(k='ligne',t='En stock',s='Livré en 24 h',g='🛵'),dict(k='btn',s='Ajouter',bas=1)]),bloc=1,nomBloc=2,rentre=16.8,suite=[dict(g='👗',bg='#cfe3ff',t=17.9,s='Robe'),dict(g='⌚',bg='#ffd9c2',t=18.5,s='Montre')])
S(19.3,'pastilles',tr='cote',flotte=1,tombe=20.7,fond='#ffe9d6',ecran=dict(fond='#141517',col='#fff',blocs=[dict(k='titre',s='Que vends-tu ?',bg=OR),dict(k='texte',s='Choisis tout ce qui te ressemble.',t=26,w=600,col='#a8acb6'),dict(k='btn',s='Continuer',bg=OR,bas=1)]),items=[dict(s=a,g=b,**({'bg':c} if c else {})) for a,b,c in [('Mode','👗',''),('Bijoux','💍','#fff'),('Beauté','🧴',''),('Repas','🍛',''),('Sacs','👜',''),('Tissus','🧵','#fff'),('Déco','🪴',''),('Livres','📚','')]])
S(22.4,'discute','Tu demandes, *il répond*',app='Claude',entree='arc',messages=[dict(moi=1,s='Fais-moi une affiche pour mon sac',t=22.9),dict(s='Voilà ! Je change le fond ?',img=I('sac'),t=24.2),dict(moi=1,s='Non, elle est parfaite 😍',t=25.4)])
S(26.6,'photo','Tes photos *brillent*',img=I('rose'),flash=[27.3,27.62,27.94],entree='flou')
S(28.9,'page',img=I('studio'),nom='Kalma',menu='Sacs Bijoux Contact',sur='Nouvelle collection',titre='Le beau,\nfait main',champs=[['Taille','Moyenne'],['Livraison','Demain']],bouton='Choisir',chiffres=[['24 h','Livraison'],['100 %','Fait main'],['7 j/7','Conseil']],defile=30.7,bas=dict(titre='Quatre idées\nà offrir',cartes=[[I('sac'),'Le sac','15 000 F'],[I('rose'),'Le parfum','12 500 F'],[I('flacon'),'Le sérum','11 000 F'],[I('jus'),'Les jus','1 000 F']]))
S(33.2,'signe','Le client signe, *c’est réglé*',titre='Bon de livraison',montant='15 000 F',sous='Exemple · commande n° 12',nom='Kalma',note='Signature du client',signe=33.9,fini=35.0,entree='serre',bg=VI,y=.42)
S(36.4,'demoapp',ecrans=[liste,detail,merci],gestes=[dict(t=37.4,sur=3,vers=1,effet='garde',de=3,a=0),dict(t=39.2,sur=4,vers=2,effet='plein')])
S(41.2,'mosaique','Il manque *une place*',texte='100',imgs=[I(x) for x in ('rose','sac','parfum','flacon','jus','studio')],toi='Toi',arrive=42.3,plonge=43.6,entree='colle')
S(44.3,'mot',texte='pro',tr='coupe',th='pop',fond=OR,col='#fff',plonge=45.1,taille=480)
S(45.75,'logo',tr='coupe',cache=1,fond='#fff',nom='Kalma',g='🛍️',tuile=OR,sous='Ta boutique dans ta poche')
S(47.9,'duo',tr='flou',ecrans=[liste,detail],boucle=1)
F.ecrire('../proj/silence.json',fin=1.2)
