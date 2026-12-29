"""Plan -> maison 3D meublée (Blender), lumière calculée une fois pour toutes, puis images de la visite."""
import bpy, numpy as np, sys, os, json, time
from math import *
from mathutils import Matrix, Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from formes import Forme; import meubles as M, textures
def h2(c):
    c=c.lstrip('#'); v=[int(c[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)
# matière : couleur ou (texture, taille en m) ; rugosité ; reflet ; genre
MAT={'blanc_mur':('f3efe8',.8,.1),'mur_creme':('eee4d3',.8,.1),'mur_sauge':('b9c4b0',.8,.1),'mur_bleu_c':('aebfcb',.8,.1),'mur_terre':('d9b39c',.8,.1),'mur_gris':('c9cac8',.8,.1),'mur_ext':(('crepi',2,'f1ede4'),.9,.05),'mur_ext2':(('crepi',2,'d6c5ab'),.9,.05),'mur_ext3':(('crepi',2,'b3b8bb'),.9,.05),'coupe':('4a4d52',.9,0),'plafond':('fbf9f5',.9,0),'plinthe':('ffffff',.5,.3),
 'blanc':('f4f2ee',.35,.4),'noir':('1d1e20',.4,.4),'noir_br':('0d0e10',.08,.6),'gris_m':('55585c',.4,.4),'placard':('5f7365',.45,.35),'placard_h':('f2eee6',.45,.35),'porte':(('noyer',1.6),.4,.35),'porte_b':('f0ece4',.4,.35),'cadre':('26282b',.4,.4),'cadre_b':('f6f4f0',.4,.4),
 'ceram':('fbfaf7',.12,.6),'terre_c':('b9694a',.6,.2),'abat':('f6e8cd',.9,0,'lampe'),'ampoule':('ffe3b0',1,0,'lum'),'eau':('cfe6ea',.03,.7),'terreau':('3a2a1f',1,0),'tronc':('6b4e36',1,0),'evier_f':('8d9092',.3,.5),'plaque_c':('2f3135',.2,.5),
 'tasse':('f3efe6',.2,.5), 'inox':('d5d7d9',.22,1,'metal'),'inox_c':('c3c6c9',.35,.6),'laiton':('d9a95c',.25,1,'metal'),'miroir':('f4f6f6',.01,1,'metal'),'verre':('eef6f6',0,0,'verre'),'verre_f':('eef6f6',0,0,'verre'),'ecran':('0c1016',.06,.8),
 'car':('eceded',.12,.7),'car2':('9ea3a8',.12,.7),'vitre_car':('15191d',.04,.9),'pneu':('1b1b1c',.8,.1),'phare':('f5f8fa',.05,.8),'feu':('a51e1c',.1,.7),
 'feuille':('3f7a3c',.4,.2,'veg'),'feuille2':('5f8f5a',.5,.1,'veg'),'haie':('4f8a36',.6,0,'veg'),'arbre':('4a8135',.6,0,'veg'),'haie_f':('1f3a17',1,0),
 'garage':('6d7276',.5,.3),'parapet':('55595d',.6,.2),'dalle':('dcd8d0',.7,.15)}
for k,t in dict(parquet=1.5,parquet_clair=1.5,parquet_fonce=1.5,carr_clair=1.6,carr_gris=1.2,terrasse=1.8,pave=1.6,pierre=1.6,tuile=2.2,herbe=3.0,noyer=1.4,chene=1.4,marbre=1.6,mur_sdb=1.2,mur_bleu=.8,credence=.8).items(): MAT[k]=((k,t),{'marbre':.12,'carr_clair':.16,'carr_gris':.2,'mur_sdb':.15,'mur_bleu':.15,'credence':.15}.get(k,.32 if 'parquet' in k else .8),.5 if k in('marbre','carr_clair','carr_gris','mur_sdb','mur_bleu','credence') else .4 if 'parquet' in k or k in('noyer','chene') else .05)
for k in 'lin gris beige vert bleu terre creme ocre charbon rose'.split(): MAT[k]=((k,.5),1,0)
for k in 'tapis1 tapis2 tapis3 art0 art1 art2'.split(): MAT[k]=((k,1),1,0)
SOLEIL=Vector((-.45,-.72,.62)).normalized()
class Maison:
    def __init__(s,p,W):
        s.p=p; s.W=W; s.O={}; s.nom=p['nom']; s.H=p.get('H',2.75); s.tex=W+'/tex'; s.veg={'feuille','feuille2','haie','arbre'}; s.lampes=[]
        for i,r in enumerate(p['pieces']): r.setdefault('niv',0)
    # repère : pixels du plan -> mètres
    def xy(s,px,py,niv=0):
        d=s.p.get('dec',{}).get(niv,(0,0)); return ((px-d[0]-s.p['c'][0])/s.p['s'],-(py-d[1]-s.p['c'][1])/s.p['s'])
    def z0(s,niv): return niv*s.p.get('etage',3.05)
    def lev(s,px,py,niv=0):
        for x0,y0,x1,y1,z in s.p.get('niveaux',[]):
            if x0<=px<=x1 and y0<=py<=y1 and niv==0: return z
        return 0
    def F(s,n): 
        if n not in s.O: s.O[n]=Forme()
        return s.O[n]
    def piece(s,px,py,niv=0):
        for r in s.p['pieces']:
            x0,y0,x1,y1=r['r']
            if r['niv']==niv and x0<=px<=x1 and y0<=py<=y1: return r
    def construire(s):
        p=s.p; 
        for r in p['pieces']:
            x0,y0,x1,y1=r['r']; n=r['niv']; a,b=s.xy(x0,y1,n); c,d=s.xy(x1,y0,n); z=s.z0(n); l=s.lev((x0+x1)/2,(y0+y1)/2,n); r['m']=(a,b,c,d); e=0
            if not r.get('trou'): s.F(f'sol{n}').boite((a+c)/2,(b+d)/2,z+l-.12+(-.004 if r.get('dehors') else 0),c-a+e,d-b+e,.12,r['sol'],sauf='-z')
            if l>0: s.F(f'sol{n}').boite((a+c)/2,(b+d)/2,z,c-a+e,d-b+e,l-.121,'blanc_mur',sauf='-z +z')
            if not r.get('dehors') and not r.get('vide'):
                zc=z+s.H; s.F(f'plafond{n}').boite((a+c)/2,(b+d)/2,zc,c-a,d-b,.06,'plafond')
            if not r.get('dehors') or r.get('lampe'):
                A=(c-a)*(d-b); s.lampes.append(((a+c)/2,(b+d)/2,z+s.H-.13,min(c-a,1.3),min(d-b,1.3),A*r.get('w',4.6)*.8))
        for m in p['murs']: s.mur(*m)
        for o in p['ouv']: s.menuiserie(o)
        for q in p['meubles']: s.pose(q)
        p['dehors'](s)
        return s
    def pose(s,q):
        f,px,py,sens,*a=q; n=0
        if isinstance(px,tuple): n,px=px
        k=a.pop() if a and isinstance(a[-1],dict) else {}; dz=k.pop('z',0); x,y=s.xy(px,py,n); r=s.piece(px,py,n); o=s.F(f'sol{n}' if f=='tapis' else f'meubles{n}_'+(r['nom'] if r else 'autre'))
        fn=getattr(M,f) if isinstance(f,str) else f
        if fn in (M.suspension,M.plafonnier): a=[s.H-s.lev(px,py,n)]+a
        with o.push(x,y,s.z0(n)+s.lev(px,py,n)+dz+(.004 if f=='tapis' else 0),rz={'D':0,'R':90,'U':180,'L':-90}.get(sens,sens)): fn(o,*a,**k)
    def cote(s,ori,c,m,ep,sg,n):
        d=ep/2+.12*s.p['s']; q=(m,c+sg*d) if ori=='h' else (c+sg*d,m); r=s.piece(*q,n)
        if r is None or r.get('dehors'): return (s.p.get('ext',lambda *a:'mur_ext')(ori,c,m,sg,n),None)
        return (r.get('mur','blanc_mur'),r)
    def cache(s,ori,c,q,n):
        """le bout d'un mur est-il noyé dans un mur perpendiculaire ?"""
        for m in s.p['murs']:
            e=(m[4] if len(m)>4 else 9)/2+1.5; h=m[6] if len(m)>6 else None
            if m[0]!=ori and (m[5] if len(m)>5 else 0)==n and h is None and abs(m[1]-q)<=e and m[2]-1<=c<=m[3]+1: return True
    def mur(s,ori,c,a,b,ep=9,n=0,h=None,mat=None):
        F=s.F(f'murs{n}'); H=h or s.H; z=s.z0(n); S=s.p['s']; ou=[o for o in s.p['ouv'] if o['o']==ori and abs(o['c']-c)<5 and o.get('niv',0)==n and o['b']>a and o['a']<b]
        cp={a,b}
        for o in ou: cp|={max(a,o['a']),min(b,o['b'])}
        for r in s.p['pieces']:
            if r['niv']==n:
                for v in (r['r'][0],r['r'][2]) if ori=='h' else (r['r'][1],r['r'][3]):
                    if a<v<b: cp.add(v)
        cp=sorted(cp); cp=[cp[0]]+[v for u,v in zip(cp,cp[1:]) if v-u>.4]
        for u,v in zip(cp,cp[1:]):
            m=(u+v)/2; o=next((o for o in ou if o['a']-.3<=m<=o['b']+.3),None)
            ms,rs=zip(*[(mat,None) if mat else s.cote(ori,c,m,ep,g,n) for g in (-1,1)])
            l=max(s.lev(*((m,c+g*(ep/2+6)) if ori=='h' else (c+g*(ep/2+6),m)),n) for g in (-1,1))
            T=[(0,H)] if o is None else [(0,l+o['z'][0]),(l+o['z'][1],H)]
            for k,(z0,z1) in enumerate(T):
                if z1-z0<.02: continue
                (x0,y0),(x1,y1)=(s.xy(u,c,n),s.xy(v,c,n)) if ori=='h' else (s.xy(c,v,n),s.xy(c,u,n)); e=ep/S/2
                if ori=='h': y0-=e;y1+=e
                else: x0-=e;x1+=e
                P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
                # côtés : 0=-y 1=+x 2=+y 3=-x ; plan y vers le bas
                cot={0:ms[1],2:ms[0]} if ori=='h' else {1:ms[1],3:ms[0]}
                for i in range(4):
                    q=P[i],P[(i+1)%4]; bout=i not in cot
                    if bout:
                        px=(u if i==3 else v) if ori=='h' else (v if i==0 else u); 
                        if (abs(px-a)<.5 or abs(px-b)<.5) and s.cache(ori,c,px,n): continue
                        if not (abs(px-a)<.5 or abs(px-b)<.5 or any(abs(px-w[t])<.5 for w in ou for t in 'ab')): continue
                    F.faces([(*q[0],z+z0),(*q[1],z+z0),(*q[1],z+z1),(*q[0],z+z1)],[(0,1,2,3)],cot.get(i,'cadre_b' if not mat else mat))
                F.faces([(*t,z+z1) for t in P],[(0,1,2,3)],'coupe' if z1==H and not mat else (mat or 'cadre_b'))
                if k==1 or z0>0: F.faces([(*t,z+z0) for t in P[::-1]],[(0,1,2,3)],mat or 'cadre_b')
                if k==0 and z1>.3 and not mat:
                    for g,r in zip((-1,1),rs):
                        if r and 'sdb' not in r.get('mur','') and r.get('mur')!='mur_bleu':
                            d=g*(e+.007)
                            if ori=='h': F.boite((x0+x1)/2,(y0+y1)/2-d,z+s.lev(m,c+g*(ep/2+6),n),x1-x0,.014,.09,'plinthe',sauf='-z')
                            else: F.boite((x0+x1)/2+d,(y0+y1)/2,z+s.lev(c+g*(ep/2+6),m,n),.014,y1-y0,.09,'plinthe',sauf='-z')
    def menuiserie(s,o):
        n=o.get('niv',0); F=s.F(f'murs{n}'); ori,c,a,b=o['o'],o['c'],o['a'],o['b']; S=s.p['s']; L=(b-a)/S; x,y=s.xy(*(((a+b)/2,c) if ori=='h' else (c,(a+b)/2)),n)
        l=max(s.lev(*(((a+b)/2,c+g*12) if ori=='h' else (c+g*12,(a+b)/2)),n) for g in (-1,1)); z=s.z0(n)+l; z0,z1=o['z']; h=z1-z0; t=o['t']; cad=s.p.get('cadre','cadre'); V=s.F(f'vitres{n}')
        # local : x le long du mur (sens du plan), +y local = côté « g=-1 » du plan (haut / gauche)
        with F.push(x,y,z,rz=0 if ori=='h' else -90), V.push(x,y,z,rz=0 if ori=='h' else -90):
            if t in 'fb':
                w=.055; e=.09
                for q in (-1,1): F.boite(q*(L/2-w/2),0,z0,w,e,h,cad)
                F.boite(0,0,z0,L-2*w,e,w,cad); F.boite(0,0,z1-w,L-2*w,e,w,cad); k=o.get('n',max(1,round(L/.75)))
                for i in range(1,k): 
                    if not (o.get('ouvert') and i==1): F.boite(-L/2+L*i/k,0,z0+w,w*.8,e*.8,h-2*w,cad)
                if o.get('trav'): F.boite(0,0,z1-.55,L-2*w,e*.7,.04,cad)
                for i in range(k):
                    if o.get('ouvert') and i in o['ouvert']: continue
                    V.boite(-L/2+L*(i+.5)/k,0,z0+w,L/k-w,.008,h-2*w,'verre')
                if t=='f': 
                    F.boite(0,0,z0-.03,L+.1,.3,.035,'dalle',.006)
                if o.get('rid'):
                    g=o['rid']; R=s.F(f'meubles{n}_rideaux'); d=.17
                    with R.push(x,y,z,rz=(0 if ori=='h' else -90)):
                        q=g*d*(-1 if ori=='h' else 1)
                        with R.push(0,q,0,rz=0 if q<0 else 180): M.rideaux(R,L,2.5,o.get('rc','creme'))
            if t=='p':
                w=.05
                for q in (-1,1): F.boite(q*(L/2-w/2),0,0,w,.2,z1,'cadre_b')
                F.boite(0,0,z1-w,L-2*w,.2,w,'cadre_b')
                q=-1 if o.get('g','a')=='a' else 1; sens=o.get('v',1) # v : côté où s'ouvre la porte (1 = bas/droite du plan)
                if o.get('vantail',True):
                    sens=sens*(1 if ori=='h' else -1)
                    A=radians(o.get('ang',86)); ux,uy=-q*cos(A),-sens*sin(A); W=L-2*w; mt=o.get('mat','porte')
                    with F.push(q*(L/2-w),-sens*.07,0,rz=degrees(atan2(uy,ux))):
                        F.boite(W/2,0,.012,W,.042,z1-w-.02,mt,.004); 
                        for g in (-1,1): F.tube([(W-.07,g*.02,1.0),(W-.07,g*.06,1.0),(W-.19,g*.06,1.0)],.009,'laiton',8)
                        F.boite(W/2,0,.3,W*.62,.05,z1-.75,mt,.004)
    # --------- vers Blender
    def matiere(s,nom,at):
        k=f'{nom}@{at}'
        if k in bpy.data.materials: return bpy.data.materials[k]
        d=MAT[nom]; c,ru,sp=d[:3]; g=d[3] if len(d)>3 else ''; m=bpy.data.materials.new(k); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=T.nodes.new; L=T.links.new
        out=N('ShaderNodeOutputMaterial'); m['g']=g; b=N('ShaderNodeBsdfPrincipled'); b.name='P'
        if isinstance(c,tuple):
            u=N('ShaderNodeUVMap'); u.uv_map='tex'; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/c[1],)*3; im=N('ShaderNodeTexImage'); im.image=bpy.data.images.load(f'{s.tex}/{c[0]}.png',check_existing=True); L(u.outputs[0],mp.inputs[0]); L(mp.outputs[0],im.inputs[0]); alb=im.outputs[0]
            if len(c)>2: mx=N('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; L(alb,mx.inputs[0]); mx.inputs[1].default_value=h2(c[2]); alb=mx.outputs[0]
        else: r=N('ShaderNodeRGB'); r.outputs[0].default_value=(*h2(c),1); alb=r.outputs[0]
        L(alb,b.inputs['Base Color']); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; e=b
        if g=='lum': e=N('ShaderNodeEmission'); L(alb,e.inputs[0]); e.inputs[1].default_value=3
        if at in 'AB':
            u=N('ShaderNodeUVMap'); u.uv_map='lm'; im=N('ShaderNodeTexImage'); im.name='LM'; im.image=s.lm[at]; L(u.outputs[0],im.inputs[0]); T.nodes.active=im
        L(e.outputs[0],out.inputs[0]); s.alb[k]=alb; return m
    def versblender(s,res=4096):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.alb={}; s.lm={a:bpy.data.images.new('LM'+a,res,res,float_buffer=True,alpha=False) for a in 'AB'}
        for i in s.lm.values(): i.colorspace_settings.name='Linear Rec.709'
        G={'A':[],'B':[]}; ex=bpy.context.scene.collection.objects
        for n,F in s.O.items():
            if not F.f: continue
            V=np.concatenate(F.v); at='A' if n[:3] in('sol','mur','pla') else 'V' if n[:5]=='vitre' else 'B'
            masque=np.array([m in s.veg for m in F.m])
            for part,sel in (('',~masque),('_veg',masque)):
                ids=np.nonzero(sel)[0]
                if not len(ids): continue
                me=bpy.data.meshes.new(n+part); us=np.unique(np.concatenate([F.f[i] for i in ids])); re=np.full(len(V),-1); re[us]=np.arange(len(us))
                me.from_pydata(V[us].tolist(),[],[[int(re[j]) for j in F.f[i]] for i in ids]); a_='V' if part else at
                ms=sorted({F.m[i] for i in ids}); 
                for q in ms: me.materials.append(s.matiere(q,a_))
                me.polygons.foreach_set('material_index',[ms.index(F.m[i]) for i in ids]); me.polygons.foreach_set('use_smooth',[F.sm[i] for i in ids])
                l=me.uv_layers.new(name='tex'); l.data.foreach_set('uv',np.concatenate([np.array(F.uv[i],float).ravel() for i in ids]))
                l2=me.uv_layers.new(name='lm'); me.uv_layers.active=l2; l2.active_render=True; o=bpy.data.objects.new(n+part,me); ex.link(o)
                if a_ in G: G[a_].append((o,F,ids))
                if part:
                    nn=np.array([p.normal[:] for p in me.polygons]); ce=np.array([p.center[:] for p in me.polygons]); r=np.random.default_rng(1); it='meubles' in n
                    e=(.42 if it else .55)+(.35 if it else .85)*np.abs(nn@np.array(SOLEIL))*(1 if it else 1); zz=ce[:,2]; bas=np.interp(zz,[zz.min(),zz.min()+.8],[.6,1.05]); e=e*bas*r.uniform(.72,1.25,len(e)); ca=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); lt=np.array([p.loop_total for p in me.polygons]); y=r.uniform(-.12,.12,len(e))
                    C=np.stack([e*(1+y),e,e*(1-y),np.ones_like(e)],1); ca.data.foreach_set('color',np.repeat(C,lt,0).ravel())
        s.G=G
        for a,L in G.items(): s.ranger(a,L,res)
    def ranger(s,at,L,res):
        R=[]; 
        for k,(o,F,ids) in enumerate(L):
            q=0 if o.name.startswith(('ext','jardin')) else 1
            for c in sorted({F.ch[i] for i in ids}): w,h=F.dim[c]; R.append((k,c,w,h,.05 if 'loin' in o.name else 1 if q else .28))
        def essai(d):
            B=[(max(2,ceil(w*d*q))+6,max(2,ceil(h*d*q))+6) for _,_,w,h,q in R]; B=[(min(w,res-1),min(h,res-1)) for w,h in B]; o=sorted(range(len(B)),key=lambda i:-B[i][1]); x=y=0; hh=0; P=[None]*len(B)
            for i in o:
                w,h=B[i]
                if x+w>res: x=0;y+=hh;hh=0
                if y+h>res: return None
                P[i]=(x,y);x+=w;hh=max(hh,h)
            return P
        a,b=2,400
        for _ in range(16):
            m=(a+b)/2
            if essai(m): a=m
            else: b=m
        P=essai(a); print(at,'densité',round(a),'px/m',len(R),'cartes'); s.rects=getattr(s,'rects',{}); s.rects[at]=[(x+3,y+3,min(max(2,ceil(w*a*q)),res-7),min(max(2,ceil(h*a*q)),res-7)) for (x,y),(k,c,w,h,q) in zip(P,R)]
        D={(k,c):(p,w,h,q) for (k,c,w,h,q),p in zip(R,P)}
        for k,(o,F,ids) in enumerate(L):
            U=[]
            for i in ids:
                (x,y),w,h,q=D[(k,F.ch[i])]; c=F.luv[i]; px=max(2,ceil(w*a*q)); py=max(2,ceil(h*a*q)); px=min(px,res-7); py=min(py,res-7)
                U.append((np.array([x+3.,y+3.])+c/np.array([max(w,1e-6),max(h,1e-6)])*np.array([px-1+1,py-1+1])*.999)/res)
            o.data.uv_layers['lm'].data.foreach_set('uv',np.concatenate(U).ravel())
    def cuire(s,ech=48):
        sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=ech; c.max_bounces=5; c.diffuse_bounces=5; c.sample_clamp_indirect=4; c.use_denoising=False; c.use_adaptive_sampling=False
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.78,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.95
        l=bpy.data.lights.new('soleil','SUN'); l.energy=4.2; l.color=(1,.90,.76); l.angle=.03; o=bpy.data.objects.new('soleil',l); sc.collection.objects.link(o); o.rotation_euler=SOLEIL.to_track_quat('Z','Y').to_euler()
        for x,y,z,a,b,p in s.lampes:
            l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=a*.8; l.size_y=b*.8; l.energy=p; l.color=(1,.90,.78); o=bpy.data.objects.new('lampe',l); sc.collection.objects.link(o); o.location=(x,y,z)
        for ob in list(sc.objects):
            if ob.name.startswith('vitres'): ob.hide_render=True
        for at in 'AB':
            t=time.time(); bpy.ops.object.select_all(action='DESELECT'); C=[]
            for o,_,_ in s.G[at]: # un seul objet fondu pour la cuisson : bien plus rapide
                q=o.copy(); q.data=o.data.copy(); sc.collection.objects.link(q); q.select_set(True); C.append(q); o.hide_render=True
            bpy.context.view_layer.objects.active=C[0]; bpy.ops.object.join(); J=bpy.context.view_layer.objects.active
            b=sc.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=2
            bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=2,use_clear=True); print('lumière',at,round(time.time()-t),'s',flush=True); bpy.data.objects.remove(J)
            for o,_,_ in s.G[at]: o.hide_render=False
        for ob in [o for o in sc.objects if o.type=='LIGHT']: bpy.data.objects.remove(ob)
    def finir(s):
        """matières de rendu : couleur x lumière calculée, plus un reflet"""
        for m in bpy.data.materials:
            nom,at=m.name.split('@'); d=MAT[nom]; g=m['g']; T=m.node_tree; N=T.nodes.new; L=T.links.new; out=next(n for n in T.nodes if n.type=='OUTPUT_MATERIAL'); alb=s.alb[m.name]; b=T.nodes['P']
            if g=='lum': continue
            if g=='verre':
                a=N('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(.96,.985,.98,1); q=N('ShaderNodeBsdfGlossy'); q.inputs['Roughness'].default_value=0; f=N('ShaderNodeFresnel'); f.inputs[0].default_value=1.35; x=N('ShaderNodeMixShader'); L(f.outputs[0],x.inputs[0]); L(a.outputs[0],x.inputs[1]); L(q.outputs[0],x.inputs[2]); L(x.outputs[0],out.inputs[0]); continue
            if g=='metal':
                q=N('ShaderNodeBsdfGlossy'); L(alb,q.inputs[0]); q.inputs['Roughness'].default_value=d[1]; L(q.outputs[0],out.inputs[0]); continue
            mx=N('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; L(alb,mx.inputs[0])
            if g=='veg': c=N('ShaderNodeVertexColor'); c.layer_name='c'; L(c.outputs[0],mx.inputs[1])
            else: L(T.nodes['LM'].outputs[0],mx.inputs[1])
            e=N('ShaderNodeEmission'); L(mx.outputs[0],e.inputs[0]); e.inputs[1].default_value=1.9 if g=='lampe' else 1
            if d[2]<=.1: L(e.outputs[0],out.inputs[0]); continue
            q=N('ShaderNodeBsdfGlossy'); q.inputs['Roughness'].default_value=d[1]; f=N('ShaderNodeFresnel'); f.inputs[0].default_value=1.45; k=N('ShaderNodeMath'); k.operation='MULTIPLY'; L(f.outputs[0],k.inputs[0]); k.inputs[1].default_value=min(1,d[2]*1.7); x=N('ShaderNodeMixShader'); L(k.outputs[0],x.inputs[0]); L(e.outputs[0],x.inputs[1]); L(q.outputs[0],x.inputs[2]); L(x.outputs[0],out.inputs[0])
        for o in bpy.context.scene.objects: o.hide_render=False
