"""Lancement d'une application, bruitages seulement (codes C24 à C31). L'application « Kalma » et ses chiffres sont inventés.
   Copie ce fichier en <dossier>/appli/build.py, change tout, et mets tes images dans <dossier>/proj/i/ (rose, sac, parfum, flacon, jus en .jpg).
   Remplace <studio> par le dossier du kit. Tout faire d'un coup : python3 <studio>/scripts/rendu_gratuit.py <dossier> appli
   Réglages : cinema.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from cine_lib import *
F=Film(acc='#0b4fe0'); I=lambda n:f'i/{n}.jpg'
OR,BL,JA,VI='#f5761a','#0b4fe0','#ffd02e','#6b3df0'
A=lambda t,k,**r: F.scene('',k,t=t,**r)
notif=dict(k='ligne',t='Kalma',s='Nouvelle commande : 12 500 F',g='🛍️',bg='#fff')
accueil=dict(fond='#fff',blocs=[dict(k='texte',s='Bonjour Awa 👋',t=40,w=800),dict(k='carte',t='Ventes du jour (exemple)',v='48 500 F',compte=0,t0=3.75,t1=4.7,s='12 commandes',bg='#141517',col='#fff',g='✨'),dict(k='actions',bg=BL,items=[['＋','Produit'],['📦','Colis'],['💬','Clients'],['📈','Ventes']]),dict(k='ligne',t='Parfum Rose',s='2 vendus',v='25 000 F',img=I('rose')),dict(k='ligne',t='Sac cuir',s='1 vendu',v='15 000 F',img=I('sac')),dict(k='ligne',t='Jus frais',s='9 vendus',v='8 500 F',img=I('jus')),dict(k='ligne',t='Sérum',s='En stock',v='7',img=I('flacon'))])
q=lambda f,c,g,t,ch,col='#fff': dict(fond=f,col=col,blocs=[dict(k='grand',g=g,h=300),dict(k='texte',s=t,t=46,w=800,col=c)]+[dict(k='choix',t=x,on=(i==1),bg='rgba(255,255,255,.94)',col='#15171c') for i,x in enumerate(ch)])
A(0,'logo',nom='Kalma',g='🛍️',sous='Ta boutique dans ta poche',col=BL)
A(1.9,'sort',tr='fouet',fond=OR,ecran=dict(fond='#ffe2c9',blocs=[dict(k='texte',s='9:41',t=150,w=800,al='center'),dict(k='grand',g='🌅',h=300),notif]),bloc=2,sort=2.5,range=None,y=.55)
A(3.4,'sort',tr='coupe',ecran=accueil,bloc=1,sort=3.7,range=4.9,y=.52)
A(5.7,'pop',lignes=['Vends','partout'],ecrans=[dict(t=5.7,ecran=q(OR,'#fff','📸','Ajoute une photo\nde ton produit',['Prendre une photo','Choisir dans la galerie','Plus tard'])),dict(t=6.5,ecran=q(BL,'#fff','🏷️','Fixe ton prix\nen une seconde',['5 000 F','12 500 F','Autre prix']),couleur=OR),dict(t=7.2,ecran=q('#141517','#fff','🛵','Choisis\nta livraison',['Retrait','À domicile','Point relais']),couleur=JA),dict(t=7.9,ecran=q(JA,'#111','🎉','Ta boutique\nest prête',['Partager le lien','Voir ma boutique','Fermer'],'#111'),couleur=VI)])
A(8.8,'pile',tr='fouet',items=[dict(s='Pour commencer',t='Vitrine',g='🪟',bg=JA),dict(s='Pour vendre plus',t='Promo',g='🔥',bg=OR),dict(s='Pour fidéliser',t='Club',g='💙',bg=BL),dict(s='Pour les grandes',t='Équipe',g='🤝',bg=VI)],choisi=dict(i=1,t=10.4))
A(11.3,'pastilles',tr='zoom',tombe=11.7,ecran=dict(fond='#141517',col='#fff',blocs=[dict(k='titre',s='Que vends-tu ?',bg=OR),dict(k='texte',s='Choisis tout ce qui te ressemble.',t=26,w=600,col='#a8acb6'),dict(k='btn',s='Continuer',bg=OR,bas=1)]),items=[dict(s=a,g=b,**({'bg':c} if c else {})) for a,b,c in [('Mode','👗',''),('Bijoux','💍',''),('Beauté','🧴',''),('Repas','🍛','#fff'),('Jus','🧃',''),('Sacs','👜',''),('Tissus','🧵','#fff'),('Déco','🪴',''),('Montres','⌚',''),('Livres','📚',''),('Jouets','🧸','#fff'),('Chaussures','👟','')]])
liste=dict(blocs=[dict(k='titre',s='Mes produits'),dict(k='carte',t='Ton conseil du jour',v='1 belle photo',h=150,bg=VI,g='📸')]+[dict(k='ligne',t=a,s=b,v=c,img=I(d)) for a,b,c,d in [('Parfum Rose','12 en stock','12 500 F','rose'),('Sac cuir','8 en stock','15 000 F','sac'),('Brume','5 en stock','9 000 F','parfum'),('Sérum','7 en stock','11 000 F','flacon'),('Jus frais','20 en stock','1 000 F','jus')]])
fiche=dict(blocs=[dict(k='titre',s='Nouvelle vente'),dict(k='grand',img=I('rose'),h=300),dict(k='champ',t='Quantité',v='2',t0=17.0,t1=17.15,s='pièces'),dict(k='champ',t='Total',v='25 000',t0=17.4,t1=18.0,s='F CFA'),dict(k='choix',t='Livraison à domicile',on=18.35),dict(k='btn',s='Encaisser',charge=19.4,fini=20.6,bas=1)])
fini=dict(fond=BL,col='#fff',blocs=[dict(k='texte',s=' ',t=90),dict(k='grand',g='✅',h=360),dict(k='texte',s='C’est payé !',t=70,w=800,al='center'),dict(k='texte',s='Le reçu part au client.',t=32,al='center'),dict(k='btn',s='Voir ma journée',bg='#fff',col='#0b4fe0',bas=1)])
A(14.3,'demoapp',ecrans=[liste,fiche,fini],gestes=[dict(t=15.9,sur=2,vers=1),dict(t=18.35,sur=4),dict(t=19.4,sur=5),dict(t=20.95,vers=2,effet='monte')],zooms=[dict(t=15.2,sur=2,z=1.45),dict(t=16.1,sur=2,z=1),dict(t=16.8,sur=3,z=1.5),dict(t=18.8,sur=5,z=1.5),dict(t=20.7,sur=5,z=1)])
A(22.4,'duo',ecrans=[liste,dict(accueil,blocs=[dict(b,t0=None) if isinstance(b,dict) else b for b in accueil['blocs']])])
A(24.4,'fiche',fond=OR,tr='flash',g='🛍️',y=.32,lignes=[dict(s='Kalma',gros=1,taille=170,col='#fff'),dict(s='Ta boutique dans ta poche',col='#fff')])
F.S[1].pop('range')
F.ecrire('../proj/appli.json',fin=2.2)
