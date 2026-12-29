"""Le mobilier. Chaque meuble : origine au sol, dos vers +y, façade vers -y."""
import numpy as np
from math import *
rng=np.random.default_rng(7)
def lit(F,l=1.6,L=2.0,c='lin',plaid='terre',tete='beige',bois='chene'):
    F.boite(0,L/2-.02,.0,l+.16,.1,1.12,tete,.045)
    for i in range(4): F.boite((i-1.5)*(l+.1)/4,L/2-.09,.5,(l+.1)/4-.012,.07,.6,tete,.03)
    F.boite(0,-.03,.1,l+.06,L-.02,.2,bois,.02); 
    for i in (-1,1):
        for j in (-1,1): F.boite(i*(l/2-.08),j*(L/2-.14),0,.07,.07,.11,'noir')
    F.boite(0,-.02,.29,l,L-.06,.24,'creme',.07)
    n,m=34,46; u=np.linspace(-1,1,n); v=np.linspace(0,1,m); U,V=np.meshgrid(u,v,indexing='ij'); W=l/2+.07; Lc=L*.72
    s=np.abs(U)*(W+.26); x=np.where(s<W,s,W+.018*np.sin(V*30)*np.clip((s-W)*6,0,1)); z=np.where(s<W-.07,.575,.575-np.clip(s-W+.07,0,1)*1.0)
    y=-L/2-.03+V*Lc; ed=np.clip((.07-V*Lc)/.07,0,1); z-=ed**2*.1
    z+=.010*np.sin(U*7+V*5)+.008*np.sin(U*13-V*17)+.006*np.sin(V*31+U*3)
    F.grille(np.stack([np.sign(U)*x,y,z],-1),c,True,np.stack([U*W,y],-1),inv=True)
    F.grille(np.stack([U*(W+.004),np.full_like(U,-L/2-.034)-.007*np.sin(U*20)*V,.52-V*.30],-1),c)
    F.boite(0,-L/2+Lc-.12,.53,2*W+.02,.34,.075,'creme',.035)
    F.boite(0,-L/2+.42,.545,2*W+.05,.5,.055,plaid,.027); 
    for i in (-1,1): F.boite(i*(W+.012),-L/2+.42,.26,.03,.5,.32,plaid,.014)
    for i in (-1,1):
        with F.push(i*l*.25,L/2-.3,.52,rx=38): F.coussin(0,0,-.03,l*.46,.48,.2,'creme')
        with F.push(i*l*.21,L/2-.46,.54,rx=48): F.coussin(0,0,-.02,.46,.44,.17,c if i<0 else plaid)
def chevet(F,lampe=True,bois='chene'):
    F.boite(0,0,.12,.46,.38,.38,bois,.012); F.boite(0,-.195,.32,.42,.012,.155,'blanc',.004); F.boite(0,-.195,.145,.42,.012,.155,'blanc',.004)
    for z in (.4,.225): F.boite(0,-.207,z,.12,.014,.012,'laiton')
    for i in (-1,1):
        for j in (-1,1): F.cyl(i*.18,j*.14,0,.013,.12,'laiton',8)
    if lampe:
        F.tour(0,.03,.5,[(0,0),(.07,0),(.085,.04),(.06,.13),(.02,.19),(.012,.25)],'ceram',18); F.tour(0,.03,.72,[(.15,0),(.105,.2),(.10,.2),(.145,0)],'abat',22)
    F.boite(-.13,-.08,.5,.13,.18,.025,'bleu',.004)
def dressing(F,l=2.4,h=2.3,p=.6,mat='blanc',n=None):
    F.boite(0,0,.06,l,p,h-.06,mat); F.boite(0,.02,0,l-.04,p-.06,.06,'noir'); n=n or max(2,round(l/.55)); w=l/n
    for i in range(n):
        x=-l/2+w*(i+.5); m='chene' if mat=='blanc' and i in(n//2,) and n>2 else mat
        F.boite(x,-p/2-.01,.075,w-.012,.02,h-.09,m,.003); F.boite(x+(w/2-.05)*(1 if i%2==0 else -1),-p/2-.032,1.0,.014,.022,.36,'laiton')
def canape(F,l=2.2,p=.92,c='gris',n=3,cs=('ocre','creme')):
    F.boite(0,0,.1,l,p,.24,c,.05); b=.17
    for i in (-1,1): F.boite(i*(l/2-b/2),0,.1,b,p,.52,c,.065)
    F.boite(0,p/2-.11,.12,l-.1,.22,.68,c,.085); w=(l-2*b)/n
    for i in range(n):
        x=-l/2+b+w*(i+.5); F.boite(x,-.1,.33,w-.012,p-.24,.17,c,.06)
        with F.push(x,p/2-.27,.47,rx=-13): F.boite(0,0,0,w-.02,.19,.42,c,.085)
    for i in (-1,1):
        for j in (-1,1): F.cyl(i*(l/2-.1),j*(p/2-.1),0,.02,.11,'noyer',8)
    for i,q in ((-1,cs[0]),(1,cs[1])):
        with F.push(i*(l/2-b-.22),.0,.5,rz=-i*14,rx=66): F.coussin(0,0.16,-.06,.44,.44,.15,q)
def meridienne(F,l=2.9,p=.95,q=2.1,c='gris',cote=1):
    canape(F,l,p,c,3)
    x=cote*(l/2-.5); F.boite(x,-p/2-(q-p)/2+.02,.1,1.0,q-p+.04,.24,c,.05); F.boite(x,-p/2-(q-p)/2+.05,.33,.98,q-p+.1,.17,c,.06)
def fauteuil(F,c='terre'):
    F.boite(0,0,.17,.78,.74,.17,c,.06); F.boite(0,-.05,.31,.56,.6,.15,c,.06)
    with F.push(0,.29,.22,rx=-10): F.boite(0,0,0,.78,.18,.62,c,.085)
    for i in (-1,1): F.boite(i*.33,-.03,.2,.13,.64,.38,c,.06)
    for i in (-1,1):
        for j in (-1,1): F.cyl(i*.3,j*.28,0,.017,.18,'noyer',8)
    with F.push(0,.05,.45,rx=68): F.coussin(0,.12,-.05,.4,.36,.13,'creme')
def table_basse(F,l=1.1,p=.6,rond=False):
    if rond:
        F.cyl(0,0,.34,l/2,.045,'marbre',36); F.cyl(0,0,0,.2,.02,'laiton',24); F.cyl(0,0,0,.035,.35,'laiton',12); F.cyl(l*.36,-l*.42,.0,l*.27,.28,'noyer',28)
    else:
        F.boite(0,0,.36,l,p,.04,'noyer',.012); F.boite(0,0,.14,l-.1,p-.1,.025,'noyer',.008)
        for i in (-1,1):
            for j in (-1,1): F.boite(i*(l/2-.05),j*(p/2-.05),0,.03,.03,.37,'noir')
    F.tour(.16,.08,.39,[(0,0),(.05,0),(.075,.06),(.06,.14),(.03,.19),(.038,.21),(.03,.2)],'ceram',18); feuilles(F,.16,.08,.58,.26,9,'feuille2')
    F.boite(-.2,-.05,.392,.26,.19,.03,'bleu',.004); F.boite(-.19,-.05,.422,.22,.16,.025,'creme',.004)
def tapis(F,l,p,t='tapis1'): F.boite(0,0,.0,l,p,.014,t); F.uv[-5]=[(0,0),(1,0),(1,1),(0,1)]
def meuble_tv(F,l=1.8,tv=1.35):
    F.boite(0,0,.18,l,.4,.32,'noyer',.01)
    for i in range(3): F.boite((i-1)*l/3,-.205,.2,l/3-.014,.014,.28,'chene' if i!=1 else 'noir',.004)
    h=tv*.5625; F.boite(0,.12,.62,tv,.045,h,'noir',.008); F.quad([(-tv/2+.012,.095,.634),(tv/2-.012,.095,.634),(tv/2-.012,.095,.608+h),(-tv/2+.012,.095,.608+h)],'ecran'); F.boite(0,.12,.5,.34,.2,.02,'noir'); F.boite(0,.14,.5,.06,.04,.14,'noir')
    F.tour(-l/2+.17,0,.5,[(0,0),(.06,0),(.05,.2),(.03,.28),(.025,.27)],'terre_c',16); feuilles(F,-l/2+.17,0,.75,.3,8,'feuille2')
    F.boite(l/2-.22,0,.5,.2,.15,.03,'ocre',.003); F.boite(l/2-.22,0,.53,.17,.13,.03,'creme',.003)
def chaise(F,c='creme',bois='chene'):
    F.boite(0,-.01,.42,.45,.44,.07,c,.03)
    for i in (-1,1):
        F.tube([(i*.19,-.18,0),(i*.18,-.17,.43)],.016,bois,8); F.tube([(i*.2,.22,0),(i*.185,.19,.45),(i*.18,.23,.84)],.016,bois,8)
    with F.push(0,.215,.56,rx=-7): F.boite(0,0,0,.42,.05,.27,c,.024)
def table_manger(F,l=1.8,p=.9,n=6,c='creme',rot=False):
    """table le long de x ; n chaises (2 en bout si impair de côté)"""
    F.boite(0,0,.71,l,p,.045,'chene',.014)
    for i in (-1,1): F.boite(i*(l/2-.3),0,0,.07,p*.62,.71,'chene',.01); F.boite(i*(l/2-.3),0,0,.1,p*.76,.05,'chene',.01)
    b={4:(2,0),6:(2,1),8:(3,1)}[n]; 
    for k in range(b[0]):
        x=(k-(b[0]-1)/2)*(l/(b[0]+.35))
        with F.push(x,p/2+.17): chaise(F,c)
        with F.push(x,-p/2-.17,rz=180): chaise(F,c)
    if b[1]:
        with F.push(l/2+.2,0,rz=-90): chaise(F,c)
        with F.push(-l/2-.2,0,rz=90): chaise(F,c)
    F.tour(0,0,.755,[(0,0),(.07,0),(.1,.05),(.075,.17),(.04,.24),(.05,.27),(.04,.26)],'ceram',20); feuilles(F,0,0,.98,.36,14,'feuille2')
    for k in range(b[0]):
        x=(k-(b[0]-1)/2)*(l/(b[0]+.35))
        for q in (-1,1): F.cyl(x,q*(p/2-.2),.755,.13,.012,'blanc',24); F.cyl(x+.19,q*(p/2-.3),.755,.032,.08,'tasse',14)
def suspension(F,h,r=.24,m='noir'):
    """h : hauteur du plafond"""
    b=1.62 if r<.3 else 1.75; F.cyl(0,0,h-.03,.05,.03,m,16); F.cyl(0,0,b+.2,.005,h-b-.22,m,6); F.tour(0,0,b,[(r,0),(r*.92,.08),(r*.5,.19),(.03,.23),(0,.23)],m,28); F.tour(0,0,b+.002,[(r*.97,0),(r*.88,.075),(r*.45,.17),(0,.18)],'laiton',28); F.coussin(0,0,b+.03,.12,.12,.12,'ampoule',1,8)
def plafonnier(F,h): F.cyl(0,0,h-.07,.2,.07,'laiton',28); F.cyl(0,0,h-.085,.18,.03,'ampoule',28)
def cuisine(F,l,p=.62,h=.9,bas='placard',plan='marbre',haut=True,evier=None,plaque=None,credence=True,hot=True):
    """linéaire le long de x, dos +y"""
    F.boite(0,.02,0,l-.02,p-.1,.1,'noir'); F.boite(0,.01,.1,l,p-.04,h-.14,bas); F.boite(0,-.005,h-.04,l+.01,p+.02,.04,plan,.006); n=max(1,round(l/.58)); w=l/n
    for i in range(n):
        x=-l/2+w*(i+.5)
        if plaque is not None and abs(x-plaque)<=w/2+1e-6: F.boite(x,-p/2+.012,.12,w-.02,.022,.6,'noir_br',.004); F.boite(x,-p/2-.012,.66,w-.14,.02,.018,'inox')
        else: F.boite(x,-p/2+.012,.12,w-.01,.022,h-.18,bas,.003); F.boite(x,-p/2-.004,h-.12,w*.45,.014,.012,'laiton')
    if credence: F.boite(0,p/2-.012,h,l,.012,.55,'credence')
    if evier is not None:
        F.boite(evier,-.02,h-.012,.6,.42,.016,'inox',.006); F.boite(evier,-.02,h-.002,.52,.34,.008,'evier_f'); F.tube([(evier,.2,h),(evier,.2,h+.27),(evier,.17,h+.33),(evier,.1,h+.34),(evier,.05,h+.3),(evier,.05,h+.25)],.013,'inox',10)
    if plaque is not None:
        F.boite(plaque,-.01,h+.001,.58,.5,.008,'noir_br',.003)
        for i in (-1,1):
            for j in (-1,1): F.cyl(plaque+i*.14,-.01+j*.12,h+.009,.085,.002,'plaque_c',24)
        F.cyl(plaque+.14,.11,h+.012,.1,.12,'inox',24); F.boite(plaque+.14,-.02,h+.09,.03,.17,.02,'noir')
        if hot: F.boite(plaque,p/2-.24,1.62,.6,.46,.06,'inox',.01); F.boite(plaque,p/2-.14,1.68,.24,.24,.85,'inox')
    if haut:
        a,b=haut if isinstance(haut,tuple) else (-l/2,l/2); L=b-a; n=max(1,round(L/.55)); w=L/n
        for i in range(n):
            x=a+w*(i+.5)
            if plaque is not None and hot and abs(x-plaque)<.31+w/2-.05: continue
            F.boite(x,p/2-.17,1.5,w-.004,.34,.72,'placard_h'); F.boite(x,p/2-.35,1.505,w-.012,.018,.71,'placard_h',.003); F.boite(x,p/2-.17,1.492,w-.1,.03,.008,'ampoule')
    F.cyl(-l/2+.2,.1,h,.05,.16,'ceram',16)
    for k in range(4): F.tube([(-l/2+.2,.1,h+.1),(-l/2+.2+.03*cos(k*1.7),.1+.03*sin(k*1.7),h+.3)],.007,'chene',6)
def frigo(F): F.boite(0,0,.03,.7,.68,1.85,'inox_c',.015); F.boite(0,-.342,.68,.69,.006,.008,'noir'); F.boite(-.29,-.36,.8,.02,.03,.7,'inox'); F.boite(-.29,-.36,.3,.02,.03,.32,'inox')
def tabouret(F,h=.66): F.cyl(0,0,h,.18,.06,'creme',24); [F.tube([(.17*cos(a),.17*sin(a),0),(.09*cos(a),.09*sin(a),h)],.012,'laiton',8) for a in (pi/4,3*pi/4,5*pi/4,7*pi/4)]; F.tour(0,0,.22,[(.145,0),(.157,.008),(.145,.016)],'laiton',20)
def wc(F):
    F.boite(0,.27,.38,.38,.16,.4,'ceram',.03); F.boite(0,.27,.78,.4,.18,.03,'ceram',.012); F.cyl(0,.27,.81,.02,.008,'inox',12)
    F.tour(0,-.04,0,[(0,0),(.12,0),(.125,.1),(.16,.28),(.195,.38),(.2,.4)],'ceram',28,.95,1.3); F.tour(0,-.04,.4,[(.205,0),(.21,.018),(.19,.03),(0,.034)],'ceram',28,.95,1.28); F.boite(0,.15,.02,.24,.2,.38,'ceram',.03)
def vasque(F,l=.9,miroir=True):
    F.boite(0,.02,.32,l,.46,.42,'chene',.008); F.boite(0,-.215,.53,l-.02,.014,.2,'chene',.003); F.boite(0,-.215,.33,l-.02,.014,.19,'chene',.003); F.boite(0,0,.74,l+.02,.5,.035,'marbre',.006)
    F.tour(0,-.02,.775,[(.12,0),(.18,.05),(.21,.12),(.2,.12),(.165,.05),(0,.02)],'ceram',30); F.tube([(0,.2,.77),(0,.2,1.0),(0,.16,1.04),(0,.09,1.03)],.012,'laiton',10)
    if miroir: F.cyl(0,.225,0,.001,.001,'noir',3); F.boite(0,.238,1.1,.02+min(l,.8),.018,.9,'laiton',.006); F.quad([(-min(l,.8)/2,.227,1.11),(min(l,.8)/2,.227,1.11),(min(l,.8)/2,.227,1.99),(-min(l,.8)/2,.227,1.99)],'miroir')
    F.cyl(l/2-.12,.05,.775,.03,.15,'terre_c',14)
def baignoire(F,l=1.7,p=.78):
    F.boite(0,0,0,l,p,.52,'ceram',.05); F.boite(0,0,.522,l-.12,p-.14,.004,'eau',.001); F.tube([(l/2-.09,.0,.52),(l/2-.09,0,.72),(l/2-.16,0,.76),(l/2-.24,0,.74)],.014,'laiton',10)
    F.boite(-.3,0,.53,.16,p+.02,.025,'chene',.006); F.cyl(-.3,.12,.555,.03,.07,'creme',14); F.boite(-.3,-.16,.555,.14,.2,.05,'terre',.02)
def douche(F,l=.9,p=.9,vitre='-y'):
    F.boite(0,0,0,l,p,.04,'ceram',.01); F.boite(0,0,.041,.12,.12,.003,'inox'); F.tube([(0,p/2-.03,1.0),(0,p/2-.03,2.1),(0,p/2-.1,2.16),(0,p/2-.3,2.16)],.011,'laiton',10); F.cyl(0,p/2-.32,2.13,.12,.02,'laiton',26)
    for v in vitre.split():
        if v[1]=='y': q=-p/2 if v[0]=='-' else p/2; F.boite(0,q,.04,l,.01,1.95,'verre'); F.boite(0,q,1.99,l,.02,.02,'noir')
        else: q=-l/2 if v[0]=='-' else l/2; F.boite(q,0,.04,.01,p,1.95,'verre'); F.boite(q,0,1.99,.02,p,.02,'noir')
def lave_linge(F): F.boite(0,0,0,.6,.58,.85,'blanc',.015); 
def machine(F):
    lave_linge(F)
    with F.push(0,-.29,.42,rx=90): F.tour(0,0,0,[(0,.0),(.15,.0),(.19,.02),(.2,0)],'inox',28); F.cyl(0,0,.004,.15,.012,'noir_br',28)
    F.boite(0,-.293,.74,.56,.006,.08,'gris_m')
def bureau(F,l=1.1): F.boite(0,0,.72,l,.55,.035,'chene',.01); [F.boite(i*(l/2-.05),0,0,.04,.5,.72,'noir') for i in (-1,1)]; F.boite(0,.05,.755,.34,.23,.015,'inox_c',.004); F.boite(0,.17,.76,.34,.012,.22,'noir_br',.004); F.push(0,-.45,rz=180); chaise(F); F.pop()
def console(F,l=1.1): F.boite(0,0,.74,l,.34,.04,'noyer',.01); [F.boite(i*(l/2-.04),0,0,.03,.3,.74,'laiton') for i in (-1,1)]; F.tour(-l/4,0,.78,[(0,0),(.07,0),(.09,.1),(.04,.24),(.05,.27)],'ceram',18); feuilles(F,-l/4,0,1.0,.34,10,'feuille2'); F.cyl(l/4,0,.78,.06,.02,'laiton',16); F.tour(l/4,0,.98,[(.13,0),(.09,.18)],'abat',20); F.cyl(l/4,0,.8,.01,.2,'laiton',8)
def biblio(F,l=1.2,h=1.9):
    for i in (-1,1): F.boite(i*(l/2-.015),0,0,.03,.32,h,'noyer')
    r=np.random.default_rng(int(l*100))
    for k in range(6):
        z=k*(h-.03)/5; F.boite(0,0,z,l,.32,.03,'noyer')
        if k<5:
            x=-l/2+.06
            while x<l/2-.12:
                if r.random()<.25: x+=r.uniform(.08,.22); continue
                w=r.uniform(.022,.05); F.boite(x,.02,z+.03,w,.2,r.uniform(.19,.28),r.choice(['bleu','creme','terre','ocre','vert','charbon']),.003); x+=w+.003
def tableau(F,l,h,z,t): F.boite(0,0,z,l,.03,h,'chene',.004); F.quad([(-l/2+.03,-.018,z+.03),(l/2-.03,-.018,z+.03),(l/2-.03,-.018,z+h-.03),(-l/2+.03,-.018,z+h-.03)],t)
def rideaux(F,l,h=2.42,c='creme'):
    F.tube([(-l/2-.32,0,h),(l/2+.32,0,h)],.013,'laiton',8)
    for s in (-1,1):
        n=60; u=np.linspace(0,1,n); x=s*(l/2+.28-u*.36); y=.045*np.sin(u*2*pi*5.5)
        P=np.array([[(x[i],y[i]*(1+.25*k),h-.01-k*(h-.03)) for i in range(n)] for k in (0,.5,1)]); F.grille(P,c,True,inv=(s<0))
def feuilles(F,x,y,z,R,n,m='feuille'):
    for k in range(n):
        a=k*2.399+rng.uniform(-.3,.3); e=rng.uniform(.35,1.25); L=R*rng.uniform(.7,1.1); w=L*.17; P=[]
        for t in np.linspace(0,1,7):
            r=L*t*cos(e)*(1+.2*t); h=L*(t*sin(e)*1.25-.55*t*t); q=w*sin(pi*min(1,t*.93+.05))**.8
            P.append([(x+r*cos(a)-q*s*sin(a),y+r*sin(a)+q*s*cos(a),z+h+abs(s)*q*.3) for s in (-1,0,1)])
        F.grille(np.array(P),m,True)
def plante(F,h=1.3):
    F.tour(0,0,0,[(0,0),(.14,0),(.19,.34),(.2,.36),(.17,.36),(.165,.31),(0,.31)],'ceram',26); F.cyl(0,0,.3,.165,.015,'terreau',20)
    for k in range(3): F.tube([(0,0,.3),(.03*cos(k*2),.03*sin(k*2),h*.5),(.07*cos(k*2),.07*sin(k*2),h*.62)],.011,'tronc',6)
    for k,(z,q,n) in enumerate(((.42,.75,9),(.56,.72,10),(.66,.6,9))): feuilles(F,.05*cos(k*2),.05*sin(k*2),h*z,h*.55*q+.12,n)
def escalier(F,l,n,dz,g,mat='chene',rampe=0):
    """monte vers +y depuis y=0 ; n marches"""
    for i in range(n): F.boite(0,g*(i+.5),0,l,g+.02,dz*(i+1)-.03,'blanc_mur'); F.boite(0,g*(i+.5)-.012,dz*(i+1)-.035,l,g+.03,.035,mat,.006)
    if rampe:
        x=rampe*(l/2-.05); F.tube([(x,0.05,dz+.88),(x,g*n-.05,dz*n+.88)],.02,'noir',8)
        for i in range(n): F.boite(x,g*(i+.5),dz*(i+1),.012,.012,.86,'noir')
def voiture(F,c='car'):
    """avant vers -y, longueur 4.4"""
    n=60; L=4.4; t=np.linspace(0,1,n); y=-L/2+L*t
    cap=np.interp(t,[0,.02,.08,.26,.3,.75,.95,1],[.52,.66,.76,.9,.93,.97,.95,.7]); bas=np.interp(t,[0,.03,.97,1],[.36,.2,.22,.42]); w=np.interp(t,[0,.03,.12,.5,.9,.98,1],[.6,.76,.87,.9,.87,.76,.66])
    a=np.linspace(0,2*pi,36,endpoint=False); f=lambda v,e:np.sign(v)*np.abs(v)**e
    P=np.array([[(w[i]*f(cos(q),.42),y[i],(cap[i]+bas[i])/2+(cap[i]-bas[i])/2*f(sin(q),.5)) for q in a] for i in range(n)]); F.grille(P,c,True,ferme=True,inv=True)
    for e in (0,-1): F.faces(P[e],[tuple(range(36))],c)
    m=30; t=np.linspace(0,1,m); yc=-.95+2.75*t; hc=.93+.52*np.clip(np.sin(np.pi*np.clip(t*.93+.02,0,1)),0,1)**.62; wc=.80-.0*t
    Q=np.array([[((.82-.24*max(0,(z_-0))*1.0)*cos(q)**1 if 0 else (.8-.2*sin(q)**2)*f(cos(q),.5),yc[i],.9+(hc[i]-.9)*f(sin(q),.6)) for q in np.linspace(0,pi,22) for z_ in (0,)] for i in range(m)]); F.grille(Q,'vitre_car',True,inv=True)
    Q2=Q[7:22].copy(); Q2[...,2]+=.006; F.grille(Q2[:,6:16],c,True,inv=True)
    for i in (-1,1):
        for q in (-1.38,1.36):
            with F.push(i*.8,q,.33,ry=90*i): F.tour(0,0,-.1,[(0,.0),(.33,.0),(.34,.03),(.34,.17),(.32,.2),(.22,.2)],'pneu',30); F.tour(0,0,.085,[(.23,0),(.21,.015),(.06,.005),(0,.01)],'inox',30); [F.boite(0,.115*1,.09,.045,.2,.018,'inox') if k==0 else None for k in range(1)]
        F.boite(i*.62,-2.13,.6,.36,.12,.11,'phare',.04); F.boite(i*.62,2.12,.72,.34,.1,.1,'feu',.03); F.boite(i*.97,-.62,.92,.14,.09,.1,c,.035)
    F.boite(0,-2.17,.42,1.0,.08,.16,'noir',.02)
def boule(F,x,y,z,R,n,m,t=.13):
    r=np.random.default_rng(abs(int(x*91+y*57+z*13))+n); V=[];Fc=[]
    for k in range(n):
        d=r.standard_normal(3); d/=np.linalg.norm(d); p=np.array([x,y,z])+d*np.array(R)*r.uniform(.72,1.03); u=np.cross(d,r.standard_normal(3)); u/=np.linalg.norm(u); w=np.cross(d,u)*.6+d*.5; q=t*r.uniform(.6,1.2); i=len(V)
        V+=[p-u*q*.5,p+w*q*.1-0*u,p+u*q*.5,p+w*q]; V[i+1]=p-w*q; Fc.append((i,i+1,i+2,i+3))
    F.faces(V,Fc,m)
def buisson(F,r=.45,m='haie'): F.coussin(0,0,0,r*1.7,r*1.7,r*1.6,'haie_f',.9,8); boule(F,0,0,r*.8,(r,r,r*.85),260,m,.12)
def haie(F,l,h=.7,p=.5): F.boite(0,0,0,l-.1,p-.1,h-.06,'haie_f',.08); n=int(l*230); r=np.random.default_rng(int(l*10)); V=[];Fc=[]; \
    [ (lambda i,c,d,u,w,q:(V.extend([c-u*q*.5,c-w*q*.6,c+u*q*.5,c+w*q*.6+d*q*.5]),Fc.append((i,i+1,i+2,i+3))))(len(V),*_f(r,l,h,p)) for _ in range(n)]; F.faces(V,Fc,'haie')
def _f(r,l,h,p):
    A=[l*p,l*h,l*h,p*h,p*h]; k=r.choice(5,p=np.array(A)/sum(A)); a,b=r.uniform(-.5,.5),r.uniform(0,1)
    c,d=[((a*l,(b-.5)*p,h),(0,0,1)),((a*l,-p/2,b*h),(0,-1,0)),((a*l,p/2,b*h),(0,1,0)),((-l/2,a*p,b*h),(-1,0,0)),((l/2,a*p,b*h),(1,0,0))][k]; d=np.array(d,float); u=r.standard_normal(3); u=np.cross(d,u); u/=np.linalg.norm(u); return np.array(c,float),d,u,np.cross(d,u),r.uniform(.07,.13)
def arbre(F,h=5,n=520,t=.24):
    F.tube([(0,0,0),(.06,.03,h*.25),(-.04,.05,h*.5),(.05,0,h*.75)],.09,'tronc',8); r=np.random.default_rng(int(h*37))
    for k in range(7):
        a=k*2.4; q=h*.17*(k%4>0); boule(F,q*cos(a),q*sin(a),h*(.62+.05*k),(h*.2,h*.2,h*.15),n,'arbre',t)
def palmier(F,h=5):
    F.tube([(0,0,0),(.12,0,h*.4),(.2,.05,h*.8),(.22,.05,h)],.1,'tronc',8); V=[];Fc=[]
    for k in range(15):
        a=k*2.399; e=.9-.09*k; L=2.0; p0=None
        for t in np.linspace(.05,1,22):
            r=L*t*cos(e*.6); z=h+L*(t*sin(e)-.75*t*t); c=np.array([.22+r*cos(a),.05+r*sin(a),z]); s=np.array([-sin(a),cos(a),0]); d=np.array([cos(a),sin(a),-.5]); q=.5*sin(pi*min(1,t*.9+.1))
            for g in (-1,1): i=len(V); V+=[c,c+d*.06,c+s*g*q+d*q*.5+np.array([0,0,-.25*q]),c+s*g*q*.95+d*q*.4+np.array([0,0,-.25*q])]; Fc.append((i,i+1,i+2,i+3))
    F.faces(V,Fc,'arbre')
