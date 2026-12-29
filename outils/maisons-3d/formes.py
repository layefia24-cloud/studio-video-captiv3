"""Formes de base : on empile des faces (sommets, matière, UV en mètres), puis on en fait un maillage Blender."""
import numpy as np
from math import *
class Forme:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv=[];s.n=0;s.sm=[];s.ch=[];s.luv=[];s.nc=0;s.dim=[];s.T=[np.eye(4)]
    # repère local
    def push(s,x=0,y=0,z=0,rz=0,rx=0,ry=0,k=1):
        def R(a,i,j):
            M=np.eye(4);c,q=cos(a),sin(a);M[i,i]=c;M[j,j]=c;M[i,j]=-q;M[j,i]=q;return M
        M=np.eye(4);M[:3,3]=(x,y,z); K=np.diag([k,k,k,1.])
        s.T.append(s.T[-1]@M@R(radians(rz),0,1)@R(radians(ry),2,0)@R(radians(rx),1,2)@K);return s
    def pop(s): s.T.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def faces(s,V,F,mat,lisse=False,uv=None,k=1.0,carte=None):
        V=np.asarray(V,float); W=(np.c_[V,np.ones(len(V))]@s.T[-1].T)[:,:3]
        s.v.append(W)
        for i,f in enumerate(F):
            p=V[list(f)]
            if uv is not None: q=[uv[j] for j in f]
            else:
                n=np.abs(np.cross(p[1]-p[0],p[2]-p[0])+ (np.cross(p[2]-p[0],p[-1]-p[0]) if len(f)>3 else 0)); a=int(n.argmax())
                q=[(c[1],c[2]) if a==0 else (c[0],c[2]) if a==1 else (c[0],c[1]) for c in p]
            s.uv.append([(a_*k,b_*k) for a_,b_ in q])
            if carte is None:
                w=W[list(f)]; e1=w[1]-w[0]; l=np.linalg.norm(e1); e1=e1/(l+1e-12); nn=np.cross(e1,w[2]-w[0]); e2=np.cross(nn,e1); e2/=np.linalg.norm(e2)+1e-12
                c=np.stack([(w-w[0])@e1,(w-w[0])@e2],1); c-=c.min(0); s.luv.append(c); s.ch.append(s.nc); s.dim.append(tuple(c.max(0))); s.nc+=1
            else: s.luv.append(carte[i]); s.ch.append(s.nc)
            s.f.append([j+s.n for j in f]); s.m.append(mat); s.sm.append(lisse)
        if carte is not None: a=np.concatenate(carte); s.dim.append(tuple(a.max(0))); s.nc+=1
        s.n+=len(V)
    def grille(s,P,mat,lisse=True,uv=None,ferme=False,inv=False):
        a,b=P.shape[:2]
        if inv: P=P[::-1]; uv=None if uv is None else uv[::-1]
        F=[(i*b+j,i*b+(j+1)%b,(i+1)*b+(j+1)%b,(i+1)*b+j) for i in range(a-1) for j in range(b if ferme else b-1)]
        k=np.linalg.norm(s.T[-1][:3,0]); Q=np.concatenate([P,P[:,:1]],1) if ferme else P
        du=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=1),axis=-1).max(0))]*k; dv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=-1).max(1))]*k
        C=[np.array([(du[j],dv[i]),(du[j+1],dv[i]),(du[j+1],dv[i+1]),(du[j],dv[i+1])]) for i in range(a-1) for j in range(b if ferme else b-1)]
        s.faces(P.reshape(-1,3),F,mat,lisse,None if uv is None else uv.reshape(-1,2),carte=C)
    def quad(s,p,mat,uv=((0,0),(1,0),(1,1),(0,1))): s.faces(p,[(0,1,2,3)],mat,False,uv)
    def boite(s,x,y,z,a,b,c,mat,r=0,sauf=''):
        """centre x,y ; bas z ; tailles a,b,c ; r arrondi ; sauf = faces omises parmi -x +x -y +y -z +z"""
        if r<=0:
            X,Y=(x-a/2,x+a/2),(y-b/2,y+b/2);Z=(z,z+c); V=[(X[i&1],Y[i>>1&1],Z[i>>2]) for i in range(8)]
            D={'-z':(0,2,3,1),'+z':(4,5,7,6),'-y':(0,1,5,4),'+y':(2,6,7,3),'-x':(0,4,6,2),'+x':(1,3,7,5)}
            s.faces(V,[f for n,f in D.items() if n not in sauf.split()],mat);return
        r=min(r,a/2.01,b/2.01,c/2.01); h=np.array([a/2,b/2,c/2]); t=[0,.45,1]
        g=[np.array([-q+r*u for u in t]+[q-r*u for u in t[::-1]]) for q in h]
        for ax in range(3):
            i,j=[(1,2),(2,0),(0,1)][ax]
            for sg in (-1,1):
                A,B=np.meshgrid(g[i],g[j],indexing='ij'); P=np.zeros(A.shape+(3,)); P[...,i]=A;P[...,j]=B;P[...,ax]=sg*h[ax]
                Q=np.clip(P,-(h-r),h-r); d=P-Q; P=Q+r*d/np.linalg.norm(d,axis=-1,keepdims=True)
                if sg>0: P=P[::-1]
                uv=np.stack([P[...,0],P[...,1]] if ax==2 else [P[...,0],P[...,2]] if ax==1 else [P[...,1],P[...,2]],-1)
                s.grille(P+np.array([x,y,z+c/2]),mat,True,uv)
    def tour(s,x,y,z,prof,mat,n=24,ex=1,ey=1):
        """révolution d'un profil [(rayon,hauteur)…]"""
        a=np.linspace(0,2*pi,n,endpoint=False)
        # les fonds et dessus plats sont de vrais disques (sinon la lumière s'y dessine en étoile)
        for i,j,q in ((0,1,-1),(len(prof)-1,len(prof)-2,1)):
            if prof[i][0]==0 and len(prof)>2: r,h=prof[j]; s.faces([(x+r*cos(t)*ex,y+r*sin(t)*ey,z+h) for t in a[::q]],[tuple(range(n))],mat)
        prof=[p for i,p in enumerate(prof) if not(p[0]==0 and i in(0,len(prof)-1) and len(prof)>2)]
        P=np.array([[(x+r*cos(t)*ex,y+r*sin(t)*ey,z+h) for t in a] for r,h in prof]); s.grille(P,mat,True,ferme=True)
    def cyl(s,x,y,z,r,h,mat,n=20,r2=None,ex=1,ey=1):
        r2=r if r2 is None else r2; e=min(r,r2,h)*.08; s.tour(x,y,z,[(0,0),(r-e,0),(r,e),(r2,h-e),(r2-e,h),(0,h)],mat,n,ex,ey)
    def coussin(s,x,y,z,a,b,c,mat,e=.55,n=14):
        u=np.linspace(-1,1,n); U,V=np.meshgrid(u,u,indexing='ij'); U=np.sign(U)*np.abs(U)**.8; V=np.sign(V)*np.abs(V)**.8
        X=x+a/2*U*(1-.07*(1-V**2)); Y=y+b/2*V*(1-.07*(1-U**2)); Z=c/2*np.clip((1-U**4)*(1-V**4),0,1)**.55
        s.grille(np.stack([X,Y,z+c/2+Z],-1),mat,inv=True,uv=np.stack([X,Y],-1)); s.grille(np.stack([X,Y,z+c/2-Z],-1),mat,uv=np.stack([X,Y],-1))
    def tube(s,pts,r,mat,n=8):
        pts=np.array(pts,float); L=[]
        for i,p in enumerate(pts):
            d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; d/=np.linalg.norm(d); u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u)
            L.append([p+r*(cos(t)*u+sin(t)*w) for t in np.linspace(0,2*pi,n,endpoint=False)])
        s.grille(np.array(L),mat,True,ferme=True)
