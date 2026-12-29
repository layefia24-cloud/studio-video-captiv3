"""Les 5 plans, relevés au pixel sur les images d'origine (murs, ouvertures, meubles) + la visite."""
import meubles as M, numpy as np
FEN=(.9,2.25)
def P(o,c,a,b,g='a',v=1,**k): return dict(t='p',o=o,c=c,a=a,b=b,z=(0,2.12),g=g,v=v,**k)
def Fe(o,c,a,b,rid=None,z=FEN,**k): return dict(t='f',o=o,c=c,a=a,b=b,z=z,rid=rid,**k)
def B(o,c,a,b,rid=None,z=(0,2.4),**k): return dict(t='b',o=o,c=c,a=a,b=b,z=z,rid=rid,**k)
def O(o,c,a,b,h=2.4,**k): return dict(t='o',o=o,c=c,a=a,b=b,z=(0,h),**k)
def R(nom,r,sol='parquet',mur='blanc_mur',**k): return dict(nom=nom,r=r,sol=sol,mur=mur,**k)
# ---------- dehors
def jardin(s,emprise,allee=None,mur=(9,8,7),portail=None,sol='herbe'):
    """emprise maison en m (x0,y0,x1,y1) ; mur = marges gauche-droite, fond, devant"""
    x0,y0,x1,y1=emprise; F=s.F('jardin'); mx,mf,mv=mur; X0,X1,Y0,Y1=x0-mx,x1+mx,y0-mv,y1+mf
    F.quad([(-45,-45,-.14),(45,-45,-.14),(45,45,-.14),(-45,45,-.14)],sol,uv=((-45,-45),(45,-45),(45,45),(-45,45)))
    for (ax,ay,bx,by) in (allee or []):
        F.boite((ax+bx)/2,(ay+by)/2,-.16,abs(bx-ax),abs(by-ay),.05,'pave',sauf='-z')
    for x in (X0,X1): F.boite(x,(Y0+Y1)/2,-.14,.18,Y1-Y0,1.9,'mur_ext',sauf='-z')
    F.boite((X0+X1)/2,Y1,-.14,X1-X0,.18,1.9,'mur_ext',sauf='-z')
    quartier(s,x0,y0,x1,y1); V=s.F('ext_plantes'); r=np.random.default_rng(3)
    with V.push(0,Y1-.7,-.14): M.haie(V,X1-X0-1,1.5,.7)
    for i in range(9):
        a=(i%3-1)*9+r.uniform(-2,2); 
        with V.push(a,Y1+2.5+(i//3)*3,-.14,rz=i*40): M.arbre(V,r.uniform(5,7.5))
    for sx,X in ((-1,X0),(1,X1)):
        for k in range(3):
            with V.push(X+sx*2.5,Y0+3+k*6,-.14,rz=k*70): (M.palmier if k==1 else M.arbre)(V,r.uniform(5,6.5))
def quartier(s,x0,y0,x1,y1):
    """maisons voisines et arbres au loin, pour l'horizon"""
    F=s.F('ext_loin'); V=s.F('ext_loinv'); r=np.random.default_rng(11); cx,cy=(x0+x1)/2,(y0+y1)/2
    for a in np.arange(0,360,24):
        if 262<a<278: continue
        R=r.uniform(27,33); x,y=cx+R*np.cos(np.radians(a)),cy+R*np.sin(np.radians(a)); w,d,h=r.uniform(7,11),r.uniform(6,9),r.choice([3,3.2,6])
        with F.push(x,y,-.14,rz=a+90):
            F.boite(0,0,0,w,d,h,str(r.choice(['mur_ext','mur_ext2','mur_ext','mur_ext3'])),sauf='-z'); F.boite(0,0,h,w+.8,d+.8,.25,'parapet')
            for k in range(3):
                for z in ([1] if h<4 else [1,4]):
                    for q in (-1,1): F.boite((k-1)*w*.3,q*d/2,z,1.3,.06,1.2,'noir_br')
    for k in range(34):
        a=k*10.6+r.uniform(-4,4); R=r.uniform(19,25) if 1 else 0
        if 240<a%360<300: R+=5
        with V.push(cx+R*np.cos(np.radians(a)),cy+R*np.sin(np.radians(a)),-.14,rz=k*50): M.arbre(V,r.uniform(4.5,7),110,.5)
def bosquet(s,L):
    V=s.F('ext_plantes')
    for x,y,k,*a in L:
        with V.push(x,y,-.14):
            if k=='b': M.buisson(V,*(a or [.45]))
            if k=='h': M.haie(V,*a)
            if k=='p': M.palmier(V,*(a or [4]))
            if k=='a': M.arbre(V,*(a or [5]))
            if k=='pl': M.plante(V,*(a or [1.3]))
def dalle(s,x0,y0,x1,y1,z,e=.22,mat='mur_ext',bord=0,mb='parapet',nom='toit'):
    F=s.F(nom); F.boite((x0+x1)/2,(y0+y1)/2,z,x1-x0,y1-y0,e,mat)
    if bord:
        for (a,b,c,d) in ((x0,y0,x1,y0+.18),(x0,y1-.18,x1,y1),(x0,y0+.18,x0+.18,y1-.18),(x1-.18,y0+.18,x1,y1-.18)): F.boite((a+c)/2,(b+d)/2,z+e,c-a,d-b,bord,mat,sauf='-z'); F.boite((a+c)/2,(b+d)/2,z+e+bord,c-a+.05,d-b+.05,.05,mb)
def toit4(s,x0,y0,x1,y1,z,pente=.42,deb=.65,nom='toit'):
    F=s.F(nom); a,b,c,d=x0-deb,y0-deb,x1+deb,y1+deb; w=min(c-a,d-b)/2; h=w*pente; k=(1+pente**2)**.5
    if c-a>=d-b: f1,f2=(a+w,(b+d)/2,z+h),(c-w,(b+d)/2,z+h); A=(a,b,z);Bq=(c,b,z);C=(c,d,z);D=(a,d,z); T=[([A,Bq,f2,f1],0),([Bq,C,f2],1),([C,D,f1,f2],0),([D,A,f1],1)]
    else: f1,f2=((a+c)/2,b+w,z+h),((a+c)/2,d-w,z+h); A=(a,b,z);Bq=(c,b,z);C=(c,d,z);D=(a,d,z); T=[([A,Bq,f1],0),([Bq,C,f2,f1],1),([C,D,f2],0),([D,A,f1,f2],1)]
    for q,ax in T:
        uv=[(p[1 if ax else 0],(p[2]-z)*k/pente) for p in q]; F.faces(q,[tuple(range(len(q)))],'tuile',False,uv)
        F.tube([q[1],q[2]],.07,'parapet',8)
    F.tube([f1,f2],.08,'parapet',8); F.boite((a+c)/2,(b+d)/2,z-.2,c-a,d-b,.2,'parapet'); F.boite((a+c)/2,(b+d)/2,z-.215,c-a-.1,d-b-.1,.012,'blanc')
def colonne(s,x,y,h=2.75,e=.34,mat='mur_ext',base='mur_ext3',nom='ext'):
    F=s.F(nom); F.boite(x,y,-.14,e,e,h+.14,mat); F.boite(x,y,-.14,e+.1,e+.1,.75,base); F.boite(x,y,.61,e+.16,e+.16,.06,'blanc')
def applique(s,x,y,z=1.9,nom='ext'): F=s.F(nom); F.boite(x,y,z,.1,.09,.3,'noir'); F.boite(x,y-.02,z-.015,.07,.06,.012,'ampoule')
def marche(s,x0,y0,x1,y1,n=1): 
    for i in range(n): s.F('ext').boite((x0+x1)/2,(y0+y1)/2-i*.3/2,-.14,x1-x0,y1-y0+i*.3,.14-i*.07,'dalle',sauf='-z')
# ---------- A : 3 chambres, véranda
def dehorsA(s):
    x0,y1=s.xy(54,110); x1,y0=s.xy(648,1012); a,b=s.xy(55,975); c,d=s.xy(338,814); jardin(s,(x0,y0,x1,y1),[(c-1.6,b-7,c-.1,b)],(5,5,6))
    dalle(s,x0-.35,y0-.35,x1+.35,y1+.35,3.2,.2,'mur_ext',.35); dalle(s,a-.2,b-.2,c,d-.4,2.72,.2,'mur_ext',0)
    s.F('toit').boite((a+c)/2-.1,(b+d)/2-.35,2.92,c-a+.3,d-b+.1,.05,'parapet')
    for px in (63,197): colonne(s,*s.xy(px,966),2.72)
    marche(s,a+.2,b-.35,c-.3,b); V=s.xy(110,900)
    with s.F('ext').push(*V,0,rz=20): M.fauteuil(s.F('ext'),'vert')
    with s.F('ext').push(V[0]+1.3,V[1]+.1,0,rz=-25): M.fauteuil(s.F('ext'),'vert')
    bosquet(s,[(a+.4,b-.7,'b'),(a+1.3,b-.6,'b',.38),(a+2,b-.8,'b',.3),(x1-1,y0-.6,'b'),(x1-2,y0-.6,'b',.35),(x1-3.2,y0-.7,'b',.42),(a-1.8,b+1,'p',4.2)]); applique(s,*(np.array(s.xy(245,820))-[0,.06]))
A=dict(nom='A',titre='Maison 3 chambres',s=72,c=(350,560),H=3.15,cadre='cadre',image='bab53974-image.jpg',
 niveaux=[(339,309,660,1020,.45),(302,100,376,309,.45),(376,100,660,309,.45)],
 pieces=[R('cuisine',(60,116,302,312),'carr_clair',w=6),R('salle',(60,312,339,575),'carr_clair'),R('salon',(60,575,339,814),'carr_clair','mur_creme'),R('sdb1',(302,116,376,309),'carr_gris','mur_sdb',w=9),R('ch1',(376,116,643,383),'parquet','mur_sauge'),R('ch1',(339,309,376,383),'parquet','mur_sauge',w=0),R('hall',(339,383,421,783),'parquet',w=8),R('ch2',(421,383,643,605),'parquet','mur_bleu_c'),R('ch2',(480,605,643,650),'parquet','mur_bleu_c',w=0),R('sdb2',(421,605,480,652),'carr_gris','mur_sdb',w=0),R('sdb2',(421,652,643,783),'carr_gris','mur_sdb',w=8),R('ch3',(340,783,643,1007),'parquet','mur_terre'),R('veranda',(55,814,340,975),'terrasse',dehors=1)],
 murs=[('h',116,54,649,12),('v',60,110,820,12),('h',814,54,340,12),('v',643,110,1013,12),('v',340,778,1013,12),('h',1007,334,649,12),('v',302,116,314,8),('h',309,298,380,8),('v',376,116,313,8),('v',339,309,388,8),('h',383,339,643,8),('v',421,383,787,8),('h',605,421,484,8),('v',480,605,650,8),('h',650,480,643,8),('h',783,340,643,8),('v',339,388,440,5,0,1.4,'chene'),('v',339,545,778,5,0,1.4,'chene')],
 ouv=[P('h',383,346,410,'a',-1),P('v',421,540,600,'b',1),P('v',421,688,748,'a',1),P('h',783,350,412,'a',1),P('h',814,258,328,'b',-1,mat='noyer'),P('h',116,228,288,'b',-1,mat='noyer'),P('v',376,178,226,vantail=False),
  Fe('h',116,122,210,z=(1.15,2.2)),Fe('h',116,320,358,z=(1.5,2.2)),Fe('h',116,457,560,1),Fe('v',643,203,305,-1),Fe('v',643,443,547,-1,rc='lin'),Fe('v',643,695,740,z=(1.5,2.2)),Fe('v',643,838,943,-1),Fe('h',1007,438,543,-1),Fe('v',60,413,517,1),Fe('v',60,627,732,1),Fe('h',814,108,215,-1)],
 meubles=[('cuisine',145,144,'D',2.2,dict(evier=.3,haut=(-1.1,-.72))),('cuisine',88,222,'R',1.55,dict(plaque=-.05,haut=(-.78,.78))),('cuisine',117,296,'U',1.45,dict(haut=False,credence=False)),('tabouret',112,332,'D'),('tabouret',149,332,'D'),('frigo',310,345,'L'),
  ('table_manger',149,472,90,1.8,.95,6),('suspension',149,440,'D'),('suspension',149,505,'D'),('tapis',185,665,'D',2.6,2.0,'tapis1'),('canape',105,665,'R',2.5,.95,'gris'),('canape',178,771,'U',1.75,.95,'gris',2,('terre','creme')),('table_basse',192,650,90,1.1,.6),('meuble_tv',321,660,'L',1.5,1.2),('plante',90,785,'D',1.4),('tableau',69,565,'R',.7,.9,1.35,'art0'),('plante',318,560,'D',1.2),
  ('wc',338,152,'D'),('douche',341,266,'D',.86,.95,'+y'),
  ('lit',548,199,'D',1.45,2.0,'lin','terre','beige'),('chevet',476,140,'D'),('chevet',620,140,'D'),('dressing',550,356,'U',2.5),('tapis',548,262,'D',2.4,1.3,'tapis1'),
  ('lit',532,463,'D',1.4,2.0,'creme','bleu','bleu'),('chevet',462,404,'D'),('chevet',603,404,'D'),('dressing',561,628,'U',2.0,2.3,.55),('tapis',532,520,'D',2.2,1.2,'tapis3'),('tableau',532,389,'D',.9,.6,1.6,'art2'),
  ('wc',529,680,'D'),('vasque',500,762,'U',.8),('baignoire',612,718,90,1.65,.72),
  ('lit',528,872,'D',1.95,2.05,'lin','ocre','terre'),('chevet',434,804,'D'),('chevet',622,804,'D'),('dressing',368,942,'R',1.55),('tapis',528,945,'D',2.8,1.3,'tapis2'),('tableau',528,789,'D',1.1,.65,1.6,'art0'),
  (lambda F:[F.boite(-.31*i,0,.0,.31,1.42,.15*i,'chene',.008) for i in (1,2,3)] and [F.boite(-.31*k-.155+.31*0-.0,0,0,.31,1.42,.45-.15*k,'chene',.008) for k in ()],0,0,'D') if 0 else ('marches',335,492,'D')],
 dehors=dehorsA,
 facade=((210,1500,1.9),(270,1180,1.65),(240,700,1.7)),
 visite=[('Entrée',5.4,[(262,1330,1.7),(268,1130,1.6),(293,900,1.6),(292,775,1.55),(275,735,1.55)],[(270,800,1.6),(285,700,1.5),(200,560,1.3),(150,470,1.15)]),
  ('Salon',3.4,[(300,590,1.5),(262,560,1.5)],[(120,740,.75),(130,700,.75)]),('Salle à manger',3.0,[(255,620,1.55),(275,560,1.5)],[(130,440,.95),(120,440,1.0)]),('Cuisine',3.0,[(265,400,1.55),(230,350,1.55)],[(140,170,1.15),(120,190,1.15)]),
  ('Couloir',2.8,[(205,575,1.6),(215,545,1.62)],[(345,488,1.0),(352,480,1.05)]),
  ('Chambre 1',3.2,[(365,345,2.0),(405,320,2.0)],[(560,210,1.05),(570,180,1.1)]),('Salle d’eau',2.4,[(364,232,2.0),(352,236,2.0)],[(330,140,1.1),(340,140,1.2)]),('Chambre 2',3.2,[(440,585,2.0),(455,560,2.0)],[(560,440,1.05),(570,420,1.05)]),('Salle de bain',2.8,[(436,720,2.0),(462,700,2.0)],[(590,735,1.0),(580,745,1.05)]),('Chambre 3',3.4,[(402,985,2.0),(412,965,2.0)],[(545,850,1.0),(550,845,1.0)])])
def marches(F):
    for i in range(3): F.boite(-.31*(2.5-i),0,0,.31,1.42,.15*(i+1)-.03,'blanc_mur'); F.boite(-.31*(2.5-i)-.01,0,.15*(i+1)-.03,.33,1.42,.03,'chene',.006)
M.marches=marches
# ---------- B : 4 chambres, grand séjour
def cage(F,S=39.8,H=2.95):
    F.boite(106/S,-97/S,5.1,212/S+.1,194/S+.2,.06,'plafond')
    for vx,vy,l,a in ((212/S/2,.1,212/S+.2,0),(212/S/2,-194/S-.1,212/S+.2,0),(-.06,-97/S,194/S+.2,90),(212/S+.06,-97/S,194/S+.2,90)):
        with F.push(vx,vy,H,rz=a): F.boite(0,0,.02,l,.08,2.15,'blanc_mur')
def dehorsB(s):
    with s.F('toit').push(*s.xy(54,450),0): cage(s.F('toit'))
    x0,y1=s.xy(50,219); x1,y0=s.xy(677,867); a,b=s.xy(283,862); c,d=s.xy(450,726); jardin(s,(x0,y0,x1,y1),[(a+.3,b-8,c-.3,b)],(4.5,5,7))
    dalle(s,x0-.3,y0-.3,x1+.3,y1+.3,3.0,.22,'mur_ext',.5); s.F('toit').boite((a+c)/2,b-.55,2.98,c-a+.6,.9,.3,'mur_ext2')
    for px in (289,444): colonne(s,*s.xy(px,880),2.98,.4,'mur_ext2','pierre')
    f=s.xy(0,866)[1]; marche(s,a+.1,f-.35,c-.1,f); applique(s,s.xy(300,0)[0],d-.16); bosquet(s,[(x0+.8+i*.95,y0-.65,'b',.42-.05*(i%2)) for i in range(5)]+[(x1-.8-i*.95,y0-.65,'b',.42-.05*(i%2)) for i in range(5)]+[(x0-2,y0-1,'p',4.5),(x1+2,y0-2,'p',5)])
    for q in (a+.5,c-.5):
        with s.F('ext').push(q,b+1.0,0): M.plante(s.F('ext'),1.5)
Bp=dict(nom='B',titre='Villa 4 chambres',s=39.8,c=(364,543),H=2.95,image='acf0200e-image.jpg',
 pieces=[R('ch1',(54,223,278,445),'parquet','mur_bleu_c'),R('patio',(278,223,455,278),'terrasse',dehors=1),R('cuisine',(278,278,455,445),'carr_clair',w=6),R('ch2',(455,223,673,445),'parquet','mur_sauge'),R('escalier',(54,445,266,644),'carr_clair',vide=1,w=0),R('salon',(266,445,530,644),'carr_clair','mur_creme',w=5.5),R('entree',(278,644,454,726),'carr_clair',w=6),R('sdb1',(530,445,673,543),'carr_gris','mur_sdb',w=8),R('sdb2',(530,543,673,644),'carr_gris','mur_bleu',w=9),R('ch3',(54,644,278,862),'parquet','mur_terre'),R('ch4',(454,644,673,862),'parquet','mur_creme'),R('porche',(278,726,454,866),'terrasse',dehors=1)],
 murs=[('h',223,50,677),('v',54,219,867),('v',673,219,867),('h',862,50,283),('h',862,450,677),('v',278,223,449),('h',278,278,455),('v',455,223,449),('h',445,50,677),('v',530,445,644),('h',543,530,673),('h',644,50,283),('h',644,443,677),('v',278,640,867),('v',454,640,867),('h',726,278,454)],
 ouv=[P('h',445,200,236,'b',-1),P('h',445,290,325,'a',-1),P('h',445,469,505,'a',-1),O('h',445,238,274) if 0 else P('v',530,463,491,'a',1),P('h',644,625,653,'b',-1),P('v',278,658,692,'b',-1),P('v',454,660,692,'b',1),B('h',726,350,443,n=3,ouvert=[1],z=(0,2.45)),B('h',726,284,342,z=(0,2.45),n=2),
  Fe('v',54,292,366,1),Fe('v',673,307,366,-1),Fe('h',278,376,435,z=(1.1,2.2)),Fe('v',673,481,510,z=(1.5,2.2)),Fe('v',673,583,612,z=(1.5,2.2)),Fe('v',673,740,800,-1),Fe('v',54,712,792,1),Fe('h',862,125,205,-1),Fe('h',862,520,602,-1),Fe('v',54,515,575,None,z=(.6,2.4))],
 meubles=[('lit',123,334,'R',1.9,2.05,'creme','bleu','bleu'),('chevet',74,270,'R'),('chevet',74,398,'R'),('tapis',150,334,90,3.0,2.4,'tapis3'),('dressing',245,300,'L',2.8),('fauteuil',95,245,30,'bleu'),
  ('cuisine',362,294,'D',3.9,dict(evier=-.05,haut=(-1.95,-.2))),('cuisine',438,378,'L',3.0,dict(plaque=.35,haut=(-1.5,1.5))),('frigo',297,330,'R'),('ilot',352,385,'D'),
  ('lit',606,334,'L',1.9,2.05,'lin','vert','vert'),('chevet',652,271,'L'),('chevet',652,398,'L'),('tapis',580,334,90,3.0,2.4,'tapis1'),('dressing',560,245,'D',2.9),('plante',475,245,'D',1.5),
  ('esc_u',54,450,'D'),('canape',366,489,'D',2.4,.95,'beige',3,('terre','creme')),('canape',318,557,'R',2.1,.95,'beige',2,('vert','creme')),('fauteuil',418,552,-80,'terre'),('table_basse',363,552,'D',1.1,.6,True),('tapis',366,545,'D',3.4,2.7,'tapis1'),('meuble_tv',516,596,'L',1.9,1.5),('plante',513,650-24,'D',.01) if 0 else ('plante',510,525,'D',1.5),('suspension',363,552,'D',.38,'noir'),('console',430,644-0,'D') if 0 else ('console',296,700,'R'),
  ('baignoire',648,497,90,1.75,.8),('vasque',545,520,'R',.8),('wc',597,520,'U'),('baignoire',558,594,90,1.75,.8),('vasque',599,628,'U',.8),('wc',652,582,'L'),
  ('lit',166,802,'U',1.9,2.05,'lin','ocre','terre'),('chevet',102,843,'U'),('chevet',230,843,'U'),('tapis',166,768,'D',3.0,2.4,'tapis2'),('dressing',140,662,'D',3.4),('bureau',74,705,'R') if 0 else ('plante',252,845,'D',1.4),
  ('lit',604,759,'L',1.9,2.05,'creme','terre','gris'),('chevet',652,695,'L'),('chevet',652,824,'L'),('tapis',575,759,90,3.0,2.4,'tapis1'),('dressing',545,661,'D',2.4) if 0 else ('commode',560,656,'D'),('tableau',560,650,'D',1.1,.7,1.45,'art2'),('fauteuil',480,835,150,'ocre'),('tableau',284,600-20,'R',.01,.01,0,'art1') if 0 else ('tableau',524,640-60+0,'L',.01,.01,3.2,'art1')],
 dehors=dehorsB, facade=((330,1330,1.8),(364,1080,1.65),(366,640,1.75)),
 visite=[('Entrée',5.4,[(364,1240,1.75),(376,1060,1.65),(396,830,1.6),(397,715,1.55),(390,690,1.55)],[(380,760,1.6),(390,640,1.4),(370,560,1.1),(360,540,.95)]),
  ('Salon',3.6,[(440,625,1.55),(415,632,1.55)],[(345,520,.7),(330,530,.7)]),('Séjour',2.8,[(290,610,1.55),(300,625,1.55)],[(480,560,.9),(500,570,.9)]),('Escalier',2.6,[(330,625,1.55),(300,610,1.6)],[(150,540,1.6),(130,530,1.7)]),('Cuisine',3.2,[(302,432,1.55),(310,405,1.55)],[(400,330,1.05),(410,340,1.05)]),
  ('Chambre 1',3.0,[(228,425,1.55),(222,400,1.55)],[(110,320,.75),(100,330,.8)]),('Chambre 2',3.0,[(480,425,1.55),(490,400,1.55)],[(620,325,.75),(625,335,.8)]),('Salle de bain 1',2.4,[(543,470,1.6),(560,470,1.6)],[(645,510,.6),(620,520,.7)]),('Salle de bain 2',2.4,[(640,628,1.6),(628,610,1.6)],[(560,585,.7),(560,600,.7)]),('Chambre 3',3.0,[(255,668,1.55),(235,685,1.55)],[(150,815,.75),(140,800,.75)]),('Chambre 4',3.0,[(478,672,1.55),(498,690,1.55)],[(625,780,.75),(620,770,.8)])])
def ilot(F):
    F.boite(0,0,0,1.7,.75,.86,'placard'); F.boite(0,0,.86,1.95,1.0,.045,'marbre',.006); F.tour(.45,.1,.905,[(0,0),(.12,0),(.17,.07),(.16,.07),(.1,.015),(0,.012)],'terre_c',22)
    for i in (-1,0,1):
        with F.push(i*.55,-.72): M.tabouret(F)
    for i in (-1,1):
        with F.push(i*.5,0): M.suspension(F,2.95,.2)
def commode(F):
    F.boite(0,0,.14,1.5,.45,.7,'noyer',.01); [F.boite((i-.5)*.74,-.23,.16+k*.22,.72,.015,.205,'chene',.004) for i in (0,1) for k in range(3)]; [F.cyl(i*.68,j*.17,0,.018,.14,'laiton',8) for i in (-1,1) for j in (-1,1)]; F.tour(.45,0,.84,[(0,0),(.08,0),(.1,.1),(.05,.26),(.06,.3)],'ceram',18); M.feuilles(F,.45,0,1.1,.34,10,'feuille2')
def esc_u(F):
    # volée 1 : de x=212 px vers la gauche (bas du plan), palier, volée 2 vers la droite
    S=39.8; g=135/S/9; y1=-(603-450)/S; dz=.172
    for i in range(9): x=(266-54-0)/S-g*(i+.5); F.boite(x,y1,0,g+.02,1.75,dz*(i+1)-.03,'blanc_mur'); F.boite(x+.01,y1,dz*(i+1)-.03,g+.03,1.78,.03,'chene',.006)
    z=dz*10; F.boite(77/S/2,-(545-450)/S,0,77/S,190/S,z-.03,'blanc_mur'); F.boite(77/S/2,-(545-450)/S,z-.03,77/S,190/S,.03,'chene')
    for i in range(7): x=77/S+g*(i+.5); F.boite(x,-34/S,z+dz*i,g+.02,1.7,dz-.03,'blanc_mur'); F.boite(x-.01,-34/S,z+dz*(i+1)-.03,g+.03,1.72,.03,'chene',.006)
    y=y1+.86; F.tube([(212/S-.05,y,dz+.9),(77/S,y,z+.9)],.022,'noir',8); [F.boite(212/S-g*(i+.5),y,dz*(i+1),.014,.014,.9,'noir') for i in range(9)]
    y=-34/S-.84; F.tube([(77/S,y,z+.9),(77/S+7*g,y,z+7*dz+.9)],.022,'noir',8); [F.boite(77/S+g*(i+.5),y,z+dz*(i+1),.014,.014,.88,'noir') for i in range(7)]
M.ilot,M.commode,M.esc_u=ilot,commode,esc_u
# ---------- C : toit 4 pentes, garage ouvert
def dehorsC(s):
    x0,y1=s.xy(79,478); x1,y0=s.xy(655,952); g0,h0=s.xy(83,1020); g1,_=s.xy(243,795); jardin(s,(x0,y0,x1,y1),[(g0,h0-7,g1,h0),(*np.array(s.xy(262,1036))-[0,6.6],s.xy(400,0)[0],s.xy(0,1036)[1])],(3.5,4.5,7))
    a,b=s.xy(243,948); c,d=s.xy(610,486); toit4(s,a,b-.0,c,d,3.0,.45); toit4(s,g0,h0+.4,g1+.6,s.xy(0,637)[1],3.09,.45); e,f=s.xy(243,1030); toit4(s,e+.2,f,s.xy(414,0)[0]+.1,b+2,3.09,.45,.35)
    for px,py in ((90,1008),(243,1024),(416,1024)): colonne(s,*s.xy(px,py),2.8,.38,'mur_ext3','mur_ext3')
    u,v=s.xy(245,1034); marche(s,u+.5,v-.35,s.xy(424,0)[0]-.5,v)
    with s.F('ext').push(*s.xy(163,915),-.02): M.voiture(s.F('ext'),'car')
    bosquet(s,[(s.xy(440+i*24,0)[0],b-.55,'b',.4-.06*(i%2)) for i in range(7)]+[(x1+1.6,y0+.5,'p',4),(x0-1.6,y0+2,'p',5),(x1+1.5,y1-2,'a',5)])
    applique(s,s.xy(266,0)[0],b-.16)
C=dict(nom='C',titre='Maison avec garage',s=42,c=(368,755),H=2.85,image='2c104063-image.jpg',ext=lambda o,c,m,g,n:'mur_ext3',
 pieces=[R('buanderie',(83,545,243,637),'terrasse',dehors=1),R('cuisine',(83,637,243,795),'carr_clair',w=6.5),R('garage',(83,795,243,1020),'pave',dehors=1),R('ch1',(243,490,418,632),'parquet_clair','mur_sauge'),R('ch2',(418,490,610,632),'parquet_clair','mur_bleu_c'),R('salle',(243,632,418,775),'carr_clair','mur_creme',w=5.5),R('hall',(418,632,478,747),'carr_clair',w=6),R('sdb',(478,632,655,747),'carr_gris','mur_sdb',w=7),R('salon',(243,775,418,948),'carr_clair','mur_creme',w=5),R('ch3',(418,747,610,948),'parquet_clair','mur_terre'),R('terrasse',(243,948,424,1034),'terrasse',dehors=1)],
 murs=[('v',243,482,952),('h',490,239,614),('v',610,486,636),('v',610,743,952),('v',418,486,632),('h',632,243,659),('v',478,632,747),('v',655,628,751),('h',747,418,659),('v',418,747,952),('h',948,239,614),('v',83,633,799),('h',637,79,243),('h',795,79,243),('v',83,545,633,5,0,1.0,'mur_ext3'),('h',547,81,243,5,0,1.0,'mur_ext3'),('v',597,632,747,4,0,2.1,'verre_f') if 0 else ('v',83,795,850,7)],
 ouv=[P('h',632,375,410,'b',-1),P('h',632,430,464,'a',-1),P('v',478,645,680,'a',1),P('h',747,433,466,'b',1),P('v',243,672,715,vantail=False),P('h',637,102,133,'b',-1,mat='noyer'),P('h',795,202,234,'b',-1,mat='noyer'),Fe('h',637,150,210,z=(1.1,2.2)),Fe('h',795,132,168,z=(1.1,2.2)),B('h',948,287,375,-1,n=3,ouvert=[1],z=(0,2.4)),
  Fe('h',490,289,355,1),Fe('h',490,476,562,1),Fe('v',655,650,680,z=(1.5,2.2)),Fe('v',655,700,728,z=(1.5,2.2)),Fe('h',948,487,565,-1,z=(.35,2.4),n=3)],
 meubles=[('cuisine',148,782,'U',2.9,dict(plaque=.7,haut=(-.1,1.45))),('cuisine',99,710,'R',2.6,dict(evier=.3,haut=False)),('frigo',104,662,'R') if 0 else ('frigo',222,776,'U'),('ilot2',185,712,'D'),
  ('lit',323,543,'D',1.6,2.0,'lin','vert','beige'),('chevet',271,512,'D'),('chevet',374,512,'D'),('tapis',323,575,'D',2.8,1.7,'tapis1'),('dressing',258,590,'R',1.6),
  ('lit',520,543,'D',1.6,2.0,'creme','bleu','bleu'),('chevet',468,512,'D'),('chevet',571,512,'D'),('tapis',520,575,'D',2.8,1.7,'tapis3'),('dressing',594,582,'L',2.0),
  ('biblio',290,644,'D',1.8,.95),('table_manger',303,727,90,1.55,.85,6),('suspension',303,727,'D',.34),('fauteuil',325,800,0,'terre'),('canape',268,872,'R',2.2,.95,'gris',3,('terre','creme')),('table_basse',325,870,90,1.05,.6),('tapis',322,868,90,2.7,2.0,'tapis2'),('meuble_tv',404,868,'L',1.7,1.35),('plante',400,930,'D',1.4),('tableau',250,870,'R',1.2,.7,1.45,'art0'),
  ('vasque',518,733,'U',.95),('wc',561,730,'U'),('douche',626,661,'D',1.2,1.15,'-x -y'),('douche',626,718,'U',1.2,1.15,'+x') if 0 else ('machine',632,725,'L'),
  ('lit',553,850,'L',1.65,2.05,'lin','ocre','terre'),('chevet',594,798,'L'),('chevet',594,903,'L'),('tapis',530,850,90,2.7,1.9,'tapis1'),('dressing',545,766,'D',2.3),('plante',440,925,'D',1.3) ,('commode',430,850,'R'),('tableau',423,850,'R',1.0,.7,1.4,'art2'),
  ('machine',105,563,'D'),('machine',122,563,'D') if 0 else ('plante',225,565,'D',1.2)],
 dehors=dehorsC, facade=((300,1390,1.9),(330,1230,1.7),(350,800,2.0)),
 visite=[('Entrée',5.4,[(350,1360,1.8),(342,1190,1.65),(332,1000,1.6),(331,930,1.55),(336,905,1.55)],[(330,900,1.6),(330,800,1.4),(310,740,1.1),(300,720,1.0)]),('Salon',3.4,[(398,795,1.5),(385,788,1.5)],[(290,890,.7),(280,880,.7)]),('Salle à manger',2.8,[(385,790,1.55),(375,770,1.55)],[(300,700,.9),(295,690,.95)]),('Cuisine',3.0,[(234,694,1.6),(222,664,1.6)],[(130,755,.95),(120,745,1.0)]),
  ('Chambre 1',3.0,[(394,618,1.55),(385,606,1.55)],[(310,530,.75),(300,530,.8)]),('Chambre 2',3.0,[(446,616,1.55),(456,606,1.55)],[(540,530,.75),(550,535,.8)]),('Salle de bain',2.6,[(492,660,1.6),(505,655,1.6)],[(572,748,.9),(590,735,.95)]),('Chambre 3',3.2,[(462,788,1.55),(458,800,1.55)],[(565,870,.75),(560,860,.8)])])
def ilot2(F): F.boite(0,0,0,1.1,.6,.86,'placard'); F.boite(0,0,.86,1.25,.75,.045,'marbre',.006); [ (F.push(i*.3,-.55),M.tabouret(F),F.pop()) for i in (-1,1)]; F.push(0,0); M.suspension(F,2.85,.22); F.pop()
M.ilot2=ilot2
# ---------- D : maison à étage
def dehorsD(s):
    x0,y1=s.xy(57,486); x1,y0=s.xy(340,912); jardin(s,(x0,y0,x1,y1),[(s.xy(205,0)[0],y0-4.2,x1,y0),(-30,y0-12,30,y0-4.4)],(1.6,3.5,4.2))
    F=s.F('ext'); a=s.xy(205,0)[0]; b=s.xy(0,880)[1]; Z=3.05
    # auvent et cadre beige de la façade
    T=s.F('toit'); dalle(s,x0-.1,y0-.1,x1+.1,y1+.1,2*Z-.08,.25,'mur_ext',.35); dalle(s,a-.1,y0-1.0,x1+.35,b+.5,2*Z-.12,.28,'mur_ext'); T.boite(x1+.24,(y0-1+b)/2,Z-.35,.22,b-y0+1.0,Z+.25,'mur_ext2') 
    s.F('ext').boite((a+x1)/2,y0-.35+.0,Z-.3,x1-a+.2,1.3,.22,'mur_ext')
    F.boite(a+.18,y0-.1,-.14,.42,.35,Z-.15,'pierre'); 
    for px,w in ((133,2.3),): 
        for z in (2.42,Z+2.42): F.boite(s.xy(px,0)[0],y0-.28,z,w,.55,.12,'mur_ext')
    # mur de rue + portail
    Y=y0-4.2; F.boite((x0-1.6+a)/2+.2,Y,-.14,a-x0+1.2,.2,1.35,'mur_ext',sauf='-z'); F.boite((x0-1.6+a)/2+.2,Y-.12,.2,a-x0-.6,.06,.75,'pierre'); F.boite(x1+.95,Y,-.14,1.4,.2,1.35,'mur_ext',sauf='-z')
    for q in (a+.35,x1+.2): F.boite(q,Y,-.14,.28,.3,1.75,'mur_ext')
    bosquet(s,[(x0-.2,Y-.6,'h',1.6,.5,.5),(x0+1.8,Y-.6,'h',1.8,.5,.5),(x0+1.2,y0-1.0,'b',.4),(x0+2.2,y0-1,'b',.35),(x0+3.2,y0-1,'b',.4),(x0-.9,y0-1.5,'p',3.6)]); 
    # garde-corps du balcon
    n=1; bx0,by0=s.xy(553,862,1); bx1,_=s.xy(680,862,1); G=s.F('murs1'); z=Z+.12
    for k in range(5): G.tube([(bx0,by0,z+.2+k*.2),(bx1,by0,z+.2+k*.2),(bx1,s.xy(0,790,1)[1],z+.2+k*.2)],.016,'inox_c',6)
    for q in np.linspace(bx0,bx1,5): G.boite(q,by0,z-.1,.04,.04,1.12,'inox_c')
    G.boite((bx0+bx1)/2,by0,z-.2,bx1-bx0+.1,.1,.28,'mur_ext')
extD=lambda o,c,m,g,n:'mur_ext2' if (o=='h' and g==1 and m-(340 if n else 0)<200) else 'mur_ext'
D=dict(nom='D',titre='Villa à étage',s=33.5,c=(198.5,699),H=2.85,etage=3.05,image='1e2c1f83-image.jpg',dec={1:(340,0)},ext=extD,
 pieces=[R('ch1',(61,490,211,660),'parquet','mur_sauge'),R('buanderie',(211,490,336,550),'terrasse',dehors=1,lampe=1),R('cuisine',(211,550,336,660),'carr_clair',w=7),R('escalier',(61,660,166,743),'carr_clair',vide=1,w=0),R('salle',(166,660,336,743),'carr_clair','mur_creme',w=6),R('ch2',(61,743,202,908),'parquet','mur_terre'),R('salon',(202,743,336,880),'carr_clair','mur_creme',w=6),R('porche',(202,880,340,912),'terrasse',dehors=1),
  R('sdbA',(401,490,501,547),'carr_gris','mur_sdb',niv=1,w=9),R('sdbB',(501,490,549,547),'carr_gris','mur_bleu',niv=1,w=10),R('ch3',(401,547,549,660),'parquet_clair','mur_bleu_c',niv=1),R('ch4',(549,538,676,660),'parquet_clair','mur_sauge',niv=1),R('escalier',(401,660,506,743),'parquet_clair',niv=1,trou=1,w=5),R('palier',(506,660,551,743),'parquet_clair',niv=1,w=6),R('family',(551,660,676,788),'parquet_clair','mur_creme',niv=1,w=5.5),R('master',(401,743,547,908),'parquet_clair','mur_terre',niv=1),R('balcon',(551,788,680,862),'terrasse',niv=1,dehors=1)],
 murs=[('v',61,486,912,8),('h',490,57,211,8),('h',490,211,340,8),('v',336,486,884,8),('h',550,211,336,8),('v',211,490,660,8),('h',660,61,211,8),('h',660,246,336,8,0,1.0,'placard') if 0 else ('h',743,61,206,8),('v',202,743,912,8),('h',880,202,340,8),('h',908,57,206,8),
  ('v',401,486,912,8,1),('h',490,397,553,8,1),('v',549,486,660,8,1),('h',538,549,680,8,1),('v',676,534,792,8,1),('h',547,401,549,8,1),('v',501,490,547,8,1),('h',660,401,676,8,1),('h',743,401,551,8,1),('v',547,743,912,8,1),('h',788,547,680,8,1),('h',908,397,551,8,1)],
 ouv=[P('v',211,513,543,'a',1),P('h',660,172,204,'b',-1),P('h',743,167,198,'b',1),P('h',880,212,243,'a',-1,mat='noyer'),Fe('h',880,258,306,-1,z=(.6,2.3)),Fe('h',490,109,155,1),Fe('h',490,232,322,z=(1.0,2.5),n=3),Fe('h',550,274,318,z=(1.1,2.1)),Fe('v',61,530,580,1),Fe('v',61,682,722,z=(1.2,2.4)),Fe('v',61,807,865,1),Fe('h',908,100,167,-1),Fe('v',336,690,735,z=(1.1,2.2)),
  P('h',547,472,496,'b',1,niv=1),P('h',547,512,536,'b',1,niv=1),P('h',660,510,541,'b',-1,niv=1),P('h',660,553,583,'a',-1,niv=1),P('h',743,509,540,'b',1,niv=1),B('h',788,590,650,niv=1,n=2,ouvert=[1]),Fe('v',401,585,630,1,niv=1),Fe('h',490,438,456,z=(1.5,2.2),niv=1),Fe('h',538,583,637,1,niv=1),Fe('v',401,682,722,z=(1.0,2.3),niv=1),Fe('v',401,807,865,1,niv=1),Fe('h',908,437,505,-1,niv=1),Fe('v',676,680,735,-1,niv=1),O('v',551,664,740,2.85,niv=1)],
 meubles=[('lit',101,576,'R',1.7,2.0,'lin','vert','beige'),('chevet',77,535,'R'),('chevet',77,618,'R'),('bureau',140,510,'D'),('dressing',107,646,'U',2.4,2.3,.5),('tapis',125,576,90,2.6,1.7,'tapis1'),('tv_mur',206,585,'L'),
  ('cuisine',286,566,'D',2.7,dict(evier=.1,haut=False)),('cuisine',319,617,'L',2.3,dict(plaque=.2,haut=(-1.1,1.1))),('frigo',227,568,'D'),('ilot3',270,646,'U'),
  ('table_manger',278,709,'D',1.75,.85,6),('suspension',263,709,'D'),('suspension',293,709,'D'),('esc_d',61,664,'D'),
  ('lit',101,836,'R',1.7,2.0,'creme','terre','terre'),('chevet',77,795,'R'),('chevet',77,878,'R'),('tapis',125,836,90,2.6,1.7,'tapis2'),('dressing',110,758,'D',2.6,2.3,.55),('tv_mur',197,836,'L'),
  ('canape',278,765,'D',1.6,.85,'gris',2,('terre','creme')),('canape',318,820,'L',2.0,.9,'gris',3,('ocre','creme')),('table_basse',270,815,90,.9,.5),('tapis',270,815,'D',2.6,2.2,'tapis1'),('meuble_tv',214,812,'R',1.4,1.2),('plante',322,866,'D',1.2),
  ('machine',(1-1,318),507,'D'),('plante',(0,228),507,'D',1.0),
  ('vasque',(1,447),503,'D',.8),('wc',(1,416),522,'R'),('douche',(1,484),507,'D',.85,.85,'-x'),('vasque',(1,520),505,'D',.6),('wc',(1,538),520,'L'),
  ('lit',(1,441),606,'R',1.4,2.0,'creme','bleu','bleu'),('chevet',(1,417),572,'R'),('tapis',(1,465),606,90,2.2,1.5,'tapis3'),('dressing',(1,470),650,'U',2.2,2.3,.5),('tv_mur',(1,544),595,'L'),
  ('lit',(1,641),600,'L',1.6,2.0,'lin','ocre','beige'),('chevet',(1,664),560,'L'),('chevet',(1,664),640,'L'),('tapis',(1,620),600,90,2.4,1.6,'tapis1'),('dressing',(1,563),598,'R',1.7,2.3,.55),
  ('canape',(1,660),712,'L',2.0,.9,'beige',3,('vert','creme')),('table_basse',(1,618),715,90,.9,.5,True),('tapis',(1,620),715,'D',2.4,2.2,'tapis2'),('biblio',(1,630),670,'D',1.9,1.9),('plante',(1,662),772,'D',1.4),
  ('lit',(1,441),836,'R',1.85,2.05,'lin','rose','terre'),('chevet',(1,417),793,'R'),('chevet',(1,417),880,'R'),('tapis',(1,465),836,90,2.9,1.8,'tapis2'),('dressing',(1,450),758,'D',2.6,2.3,.55),('tv_mur',(1,542),825,'L'),('esc_garde',(1,401),664,'D'),
  ('fauteuil',(1,590),830,15,'vert'),('fauteuil',(1,645),830,-15,'vert')],
 dehors=dehorsD, facade=((330,1240,2.4),(300,1130,2.0),(205,850,3.3)),
 visite=[('Entrée',5.4,[(262,1240,1.8),(243,1050,1.65),(228,915,1.6),(228,868,1.55),(236,850,1.55)],[(230,860,1.55),(240,790,1.4),(280,760,1.0),(285,745,1.0)]),('Salon',3.0,[(236,752,1.5),(230,757,1.5)],[(300,840,.7),(305,850,.7)]),('Salle à manger',2.6,[(222,755,1.55),(226,735,1.55)],[(290,700,.95),(295,695,.95)]),('Cuisine',3.0,[(224,665,1.55),(228,640,1.55)],[(300,580,1.05),(305,595,1.05)]),('Chambre 1',2.8,[(190,645,1.55),(186,625,1.55)],[(95,555,.75),(90,560,.75)]),('Chambre 2',2.8,[(182,757,1.55),(180,775,1.55)],[(95,855,.75),(90,850,.75)]),
  ('Escalier',4.6,[(205,723,1.55),(170,723,1.72),(125,723,2.55),(88,716,3.15),(80,694,3.2),(118,683,3.9),(165,683,4.6),(182,686,4.62)],[(120,723,1.7),(85,722,2.3),(72,712,3.0),(80,680,3.3),(130,682,3.7),(190,683,4.4),(240,692,4.4),(290,715,3.9)]),
  ('Salon familial',3.0,[(218,672,4.6),(224,680,4.6)],[(300,735,3.7),(300,725,3.75)]),('Suite parentale',3.0,[(186,758,4.6),(184,775,4.6)],[(100,855,3.8),(95,848,3.8)]),('Chambre 3',2.6,[(186,648,4.6),(182,632,4.6)],[(105,590,3.8),(100,590,3.8)]),('Chambre 4',2.6,[(228,646,4.6),(232,630,4.6)],[(305,590,3.8),(300,590,3.8)]),('Balcon',2.8,[(280,742,4.6),(280,780,4.6)],[(279,860,3.75),(275,885,3.9)])])
def tv_mur(F): h=.68; F.boite(0,0,1.05,1.2,.05,h,'noir',.008); F.quad([(-.588,-.028,1.062),(.588,-.028,1.062),(.588,-.028,1.04+h),(-.588,-.028,1.04+h)],'ecran'); F.boite(0,-.05,.45,1.3,.28,.24,'noyer',.01)
def ilot3(F): F.boite(0,0,0,1.6,.42,1.0,'placard'); F.boite(0,-.08,1.0,1.75,.62,.045,'marbre',.006)
def esc_d(F):
    S=33.5; g=65/S/8; dz=3.05/17; w=38/S-.02
    for i in range(8): x=101/S-g*(i+.0)-g/2; F.boite(x,-59/S,0,g+.02,w,dz*(i+1)-.03,'blanc_mur'); F.boite(x+.01,-59/S,dz*(i+1)-.03,g+.03,w,.03,'chene',.006)
    z=dz*9; F.boite(36/S/2,-39.5/S,0,36/S,79/S,z-.03,'blanc_mur'); F.boite(36/S/2,-39.5/S,z-.03,36/S,79/S,.03,'chene')
    for i in range(8): x=36/S+g*(i+.5); F.boite(x,-20/S,z+dz*i,g+.02,w,dz-.03,'blanc_mur'); F.boite(x-.01,-20/S,z+dz*(i+1)-.03,g+.03,w,.03,'chene',.006)
    y=-41.5/S; F.tube([(100/S,y,dz+.88),(36/S,y,z+.88)],.02,'noir',8); [F.boite(101/S-g*(i+.5),y,dz*(i+1),.012,.012,.86,'noir') for i in range(8)]
    y=-37.5/S; F.tube([(36/S,y,z+.88),(100/S,y,z+8*dz+.88)],.02,'noir',8); [F.boite(36/S+g*(i+.5),y,z+dz*(i+1),.012,.012,.86,'noir') for i in range(8)]
def esc_garde(F): S=33.5; x=101/S; F.tube([(x,-79/S,.95),(x,-41/S,.95)],.02,'noir',8); [F.boite(x,-41/S-k*.14,0,.012,.012,.95,'noir') for k in range(9)]
M.tv_mur,M.ilot3,M.esc_d,M.esc_garde=tv_mur,ilot3,esc_d,esc_garde
# ---------- E : plain-pied moderne
def dehorsE(s):
    x0,y1=s.xy(84,553); x1,y0=s.xy(647,911); g0,h0=s.xy(504,977); jardin(s,(x0,y0,x1,y1),[(s.xy(262,0)[0]-.2,h0-6.5,x1+.2,h0-.0),(s.xy(262,0)[0]-.2,h0-.2,g0,y0-.0)],(2.6,4,6.5))
    a=s.xy(262,0)[0]; b=s.xy(388,0)[0]; m=s.xy(500,0)[0]; dalle(s,x0-.15,y0-.3,s.xy(300,0)[0],y1+.15,3.25,.3,'mur_ext',.3); dalle(s,s.xy(300,0)[0],y0+1,x1+.1,y1+.15,2.95,.25,'mur_ext',.3); dalle(s,s.xy(250,0)[0],h0-.35,x1+.4,y0+1.0,2.72,.34,'mur_ext')
    F=s.F('ext'); F.boite(x0-.02,y0-.12,-.14,.3,.3,3.4,'mur_ext'); F.boite(x0/2+s.xy(300,0)[0]/2-.1,y0-.02,2.7,s.xy(300,0)[0]-x0,.14,.56,'mur_ext')
    F.boite(s.xy(240,0)[0],y0-.13,-.14,1.15,.14,2.87,'pierre')
    F.boite((g0+x1)/2,h0+.35,2.35,x1-g0-.2,.12,.4,'garage')
    for i in range(3): F.boite((g0+x1)/2,h0+.28,2.36+i*.13,x1-g0-.2,.02,.11,'garage')
    u=(a+m)/2; f=s.xy(0,975)[1]; marche(s,a+.2,f-.35,s.xy(388,0)[0]-.2,f); s.F('ext').boite((s.xy(388,0)[0]+m)/2-.05,y0-.78,-.14,m-s.xy(388,0)[0]-.1,1.5,.06,'pave'); applique(s,s.xy(222,0)[0],y0-.24); applique(s,s.xy(390,0)[0],y0-.16); applique(s,g0-.0,h0-.06); applique(s,x1-.1,h0-.06)
    with F.push(*s.xy(572,868),-.0): M.voiture(F,'car2')
    for px in (296,362):
        with F.push(*s.xy(px,925),0): M.plante(F,1.45)
    bosquet(s,[(x0+1.9,y0-.75,'h',4.2,.55,.7),(x0+1.9,y0-1.6,'h',4.0,.4,.5)]+[(x0+.4+i*.6,y0-2.3,'b',.27) for i in range(6)]+[(x0-1.4,y0+1,'a',5),(x1+1.4,y0+3,'a',5.5)])
E=dict(nom='E',titre='Villa moderne',s=41,c=(366,760),H=2.85,image='21bf050b-image.jpg',
 pieces=[R('ch2',(88,557,265,678),'parquet_clair','mur_bleu_c'),R('cuisine',(265,557,421,678),'parquet_clair',w=6.5),R('ch1',(421,557,643,678),'parquet_clair','mur_sauge'),R('sdb',(88,678,219,757),'carr_gris','mur_sdb',w=8),R('salle',(219,678,502,770),'parquet_clair',w=5),R('suite',(502,678,643,750),'carr_gris','mur_bleu',w=8),R('ch3',(88,757,217,911),'parquet_clair','mur_terre'),R('linge',(217,770,257,911),'carr_clair',w=9),R('salon',(257,770,502,911),'parquet_clair','mur_creme',w=5),R('garage',(502,750,643,977),'dalle','mur_gris',lampe=1,w=4),R('porche',(262,911,388,975),'terrasse',dehors=1)],
 murs=[('v',88,553,915,8),('h',557,84,647,8),('v',643,553,977,8),('h',911,84,504,8),('v',502,678,977,8),('h',750,502,643,8),('v',265,557,678,8),('v',421,557,678,8),('h',678,88,265,8),('h',678,413,643,8),('v',219,678,761,8),('h',757,88,221,8),('v',217,757,911,8),('v',257,770,911,8),('h',770,217,257,8),('v',413,722,750,8),('h',750,413,502,8),('h',722,413,502,8)],
 ouv=[P('h',678,226,260,'b',-1),P('h',678,432,464,'a',-1),P('v',219,720,752,'b',-1),P('v',502,683,714,'a',1),P('v',217,764,795,'a',-1),P('h',770,222,252,'a',1),P('h',911,309,345,'b',-1,mat='noir',ang=88),B('h',911,284,308,n=1),B('h',911,346,372,n=1),Fe('h',911,402,480,-1,z=(.3,2.4),n=2),Fe('h',911,128,200,-1,z=(.15,2.45),n=2),Fe('h',557,140,203,1),Fe('h',557,300,377,z=(1.1,2.2)),Fe('h',557,477,545,1),Fe('v',88,716,742,z=(1.5,2.2)),Fe('v',643,712,736,z=(1.5,2.2))],
 meubles=[('lit',134,618,'R',1.5,2.0,'creme','bleu','bleu'),('chevet',104,573,'R'),('chevet',104,663,'R'),('tapis',160,618,90,2.3,1.8,'tapis3'),('dressing',249,600,'L',1.9),
  ('cuisine',340,575,'D',3.5,dict(evier=-.2,haut=(-1.75,-1.0))),('cuisine',282,632,'R',1.9,dict(plaque=.0,haut=(-.95,.95))),('frigo',404,576,'D'),('ilot2',355,640,'U') if 0 else ('plante',404,655,'D',1.1),
  ('lit',535,605,'D',1.6,2.0,'lin','vert','beige'),('chevet',484,574,'D'),('chevet',586,574,'D'),('tapis',535,635,'D',2.8,1.6,'tapis1'),('dressing',626,622,'L',2.4),
  ('vasque',118,694,'D',.8),('wc',160,698,'D'),('baignoire',130,738,'D',1.7,.72),
  ('vasque',540,694,'D',.9),('wc',580,698,'D'),('douche',620,702,'D',.95,1.0,'-x'),
  ('lit',134,850,'R',1.5,2.0,'lin','ocre','terre'),('chevet',104,804,'R'),('chevet',104,896,'R'),('tapis',160,850,90,2.3,1.7,'tapis2'),('dressing',140,774,'D',1.9,2.3,.55),
  ('machine',238,890,'U'),
  ('canape',282,840,'R',2.4,.95,'creme',3,('bleu','gris')),('table_basse',345,840,90,1.05,.6),('tapis',340,840,90,2.8,2.1,'tapis1'),('table_manger',436,838,90,1.65,.88,6),('suspension',436,818,'D'),('suspension',436,858,'D'),('meuble_tv',457,712,'U',.01,.01) if 0 else ('console',457,712,'U',1.4),('tableau',457,717,'U',1.1,.65,1.35,'art2'),('tableau',263,840,'R',1.2,.75,1.4,'art0'),('plante',485,895,'D',1.4),('plante',275,900,'D',1.2) if 0 else ('plante',484,768,'D',1.3)],
 dehors=dehorsE, facade=((330,1330,1.75),(340,1170,1.65),(355,850,1.75)),
 visite=[('Entrée',5.4,[(345,1350,1.75),(332,1130,1.65),(328,960,1.6),(327,890,1.55),(340,770,1.55)],[(328,900,1.6),(335,780,1.4),(345,700,1.2),(345,610,1.1)]),('Salon',3.4,[(400,775,1.5),(385,768,1.5)],[(300,870,.7),(292,860,.7)]),('Salle à manger',2.8,[(335,775,1.55),(350,770,1.55)],[(450,860,.9),(455,855,.9)]),('Cuisine',3.0,[(375,715,1.55),(365,690,1.55)],[(310,580,1.1),(305,590,1.1)]),
  ('Chambre 1',3.0,[(450,664,1.55),(458,655,1.55)],[(560,590,.75),(570,592,.75)]),('Salle d’eau',2.4,[(512,738,1.6),(522,738,1.6)],[(590,690,.95),(600,690,1.0)]),('Chambre 2',2.8,[(238,662,1.55),(230,652,1.55)],[(130,600,.75),(125,605,.75)]),('Salle de bain',2.4,[(208,740,1.6),(202,728,1.6)],[(120,705,.8),(125,710,.8)]),('Chambre 3',3.0,[(203,786,1.55),(200,798,1.55)],[(125,870,.75),(120,865,.75)])])
PLANS={p['nom']:p for p in (A,Bp,C,D,E)}
for _p in PLANS.values():
    for _r in _p['pieces']: _r.setdefault('niv',0)
