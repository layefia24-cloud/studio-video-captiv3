"""Pub racontée par une voix (codes C1 à C24). Copie ce fichier en <dossier>/film/build.py et change tout : texte, images, marque.
   À côté de lui : voix.txt, voix_finale.wav et work/words.json (la voix transcrite). Images dans <dossier>/proj/i/ (rose, sac, parfum…, en .jpg).
   Remplace <studio> par le dossier du kit. Tout faire d'un coup : python3 <studio>/scripts/rendu_gratuit.py <dossier> film
   Réglages : cinema.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from cine_lib import *
F=Film('work/words.json')
I=lambda n:f'i/{n}.jpg'
site=dict(nom='ROSE',menu='Boutique Contact',titre='Un parfum\nqui se remarque',sous='Livraison dans toute la ville',bouton='Commander',apres='C’est commandé ✓',img=I('rose'),cartes=[[I('parfum'),'Brume','Exemple'],[I('flacon'),'Sérum','Exemple']])
prod=[I(n) for n in ('parfum','rose','sac','jus','flacon')]
looks=[I(f'm{i:02}') for i in (0,3,4,5,6,7,10,17,21,24,25,27,29)]+prod+[I('studio')]
F.scene('Ton produit est vraiment bon. Alors, pourquoi personne n’achète ?','code',legende=False,lignes=['b[<produit>]',dict(s='Ton produit',i=1),dict(s='est vraiment',i=1),dict(s='o[bon.]',i=1),'b[</produit>]','',dict(s='Alors, pourquoi',i=0),dict(s='personne',i=0),dict(s='o[n’achète ?]',i=0),'','b[<acheter>]'])
F.scene('Ton client fait défiler *vidéo après vidéo.*','espace',mots=['Vidéo 1','Vidéo 2','Vidéo 3','Vidéo 4','Vidéo 5','Vidéo 6'],arrive='@vidéo~2')
F.scene('Toutes les vidéos *se ressemblent.*| Sauf *la tienne,*| évidemment.','armee',a=dict(g='▶',bg='#fff'),b=dict(img=I('rose'),plein=1,bg='#f5761a'),flip='@Sauf-0.1',arrive='@ressemblent+0.2')
F.scene('Avant, un beau montage prenait *des semaines.*','viseur',img=I('sac'),mur=prod+[I('verre')],clic='@beau',recul='@montage+0.1',serif=True)
F.scene('Aujourd’hui, tu écris *une phrase,*| et Claude s’occupe *du montage.*','demande',app='Claude',texte='Fais-moi une vidéo pour mon parfum Rose',clic='@phrase+0.25',presse='@montage+0.1',site=site,bouton='#d97757')
F.scene('Mais sans méthode,| tout *s’écroule.*','chute',texte='Mais sans méthode,',mots=[[w] for w in ()],tombe='@tout',legende=False)
F.S[-1]['mots']=[[w[0].replace("'",'’'),w[1],w[2]] for w in F.S[-1]['_w'][:3]]
F.S[-1]['mots'][0][1]=round(F.S[-1]['t']+.06,2)
F.S[-1]['caps']=[dict(p=[['tout',*F.S[-1]['_w'][3][1:]]],g=[['s’écroule',*F.S[-1]['_w'][4][1:]]],y=.52)]
F.scene('Il te faut les bases.','ligne',legende=False,mots=[dict(s='les bases',t='@les')])
F.S[-1]['caps']=[dict(p=[list(w) for w in F.S[-1]['_w'][:3]],g=[],y=.27)]
F.scene('*La lumière,*| et','lampe',img=I('studio'),allume='@La-0.02',lx=.75,col='#ffd27a')
F.scene('*Le cadrage*| de tes images.','cadre',img=I('flacon'),boite=[.26,.42,.46,.36],serre='@cadrage+0.05')
F.scene('Derrière une belle vidéo, il y a *un plan.*','retourne',site=site,flip='@vidéo',plonge='@plan>+0.02',code=['b[<vidéo>]','  g[// 0 à 3 s]','  accroche(o["Rose"])','','  g[// 3 à 10 s]','  montre(o[parfum])','  zoom(c[1.4])','','  g[// 10 à 15 s]','  prix(o[exemple])','  bouton(v["Commander"])','','  g[// bruitages]','  son(c[clic])','  son(c[caisse])','b[</vidéo>]'])
F.scene('Tu dessines ton idée,| et Claude *travaille pour toi.*','plan',site=site,dessine='@idée>',remplit='@Claude+0.05',aides=['Claude','Image','Texte'])
F.scene('Tu repères l’erreur, tu la corriges.','code',legende=False,num=20,regard=2,lignes=[dict(s='v[// Tu repères l’erreur,]',dit=True),dict(s='v[// tu la corriges.]',dit=True),'',dict(s='b[<]r[buton]b[>]',i=0,fixe=1,faute=dict(x=1,n=5,vers='<button>',t='@corriges+0.05')),dict(s='Commander',i=1,fixe=1),dict(s='b[</button>]',fixe=1)])
F.scene('Pour *une pub,*| *un tuto,*| *une boutique,*| *partout.*','ordi',ecrans=[dict(img=I('rose'),pos='50% 45%'),dict(img=I('m03'),t='@tuto-0.1'),dict(img=I('sac'),t='@boutique-0.1')],recul='@partout-0.15')
F.scene('Et ton téléphone *suffit.*','photo',film=[f'i/v2_{i:02}.jpg' for i in range(1,30)],ips=15,flash='@suffit')
F.scene('On part de zéro, et en cinq jours,','code',legende=False,oy=.36,lignes=[dict(s='v[// on part de]',dit=True),dict(s='c[niveau] =',dit=False),dict(s='x[0]',t0='@zéro',t1='@zéro+0.1'),dict(s='v[// et en cinq jours,]',dit=True)],cases=dict(n=5,t0='@cinq',t1='@jours>'))
F.scene('ta boutique est *en ligne.*','appli',url='ta-boutique',titre='Ma boutique',sous='Aujourd’hui (exemple)',label='Commandes du jour',valeur=47,plein='@ligne+0.3',col='#0b4fe0',lignes=[['Parfum Rose','12 en stock',I('rose')],['Sac cuir','8 en stock',I('sac')],['Jus frais','20 en stock',I('jus')]])
F.scene('Tu choisis parmi *plus de cent cinquante*| looks.','mosaique',texte='150',imgs=looks,y=.5,cols=30,arrive='@cent+0.1')
F.S[-1]['caps']=[dict(p=[list(w) for w in F.S[-1]['_w'][:5]],g=[],y=.27),dict(p=[],g=[list(F.S[-1]['_w'][-1])],y=.66)]
F.scene('Une idée, une phrase, *une vidéo.*','egal',items=[dict(g='💡',t='@idée'),dict(g='✍️',t='@phrase'),dict(g='🎬',t='@vidéo',bg='#f5761a')],signe='',taille=270)
F.scene('Et c’est toi *le réalisateur.*','badge',capY=.68,g='🎬',nom='TOI',sous='Réalisateur',pied='Studio Vidéo')
F.scene('Dans la foule, on ne voit *plus que toi.*','seul',img=I('foule'),masque='i/foule_m.png',isole='@voit',col='#ffb14d')
F.scene('Tout commence avec ta première phrase.','fiche',legende=False,g='🎬',lignes=['Tout commence avec',dict(s='ta première phrase',gros=1,apres=60),dict(s='Studio Vidéo · Look C',col='acc')])
F.ecrire('../proj/film.json',fin=1.3)
