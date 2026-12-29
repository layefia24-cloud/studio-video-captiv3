"""web.py <W> <nom> <sortie> : allège la maison pour le téléphone (géométrie compacte, images webp) et calcule où l'on peut marcher."""
import sys,os,json,base64; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,plans; from PIL import Image; from image import pos,chemin
W,n,O=sys.argv[1:4]; D=f'{W}/{n}/web'; o_=f'{O}/{n}'; os.makedirs(o_,exist_ok=True); os.makedirs(f'{O}/tex',exist_ok=True)
S=json.load(open(f'{D}/scene.json')); B=open(f'{D}/geo.bin','rb').read(); p=plans.PLANS[n]; Et=p.get('etage',3.05)
buf=[]; off=0
def pousser(a):
    global off
    b=a.tobytes(); b+=b'\0'*(-len(b)%4); o=off; buf.append(b); off+=len(b); return o
def lire(t,o,k,c): return np.frombuffer(B,t,k*c,o).reshape(k,c)
G=[]; tri=[]
for g in S['groupes']:
    nv,ni=g['nv'],g['ni']; P=lire('<f4',g['pos'],nv,3); N=lire('i1',g['nor'],nv,4); U=lire('<f4',g['uv'],nv,2); I=lire('<u4',g['idx'],ni,1).ravel(); L=lire('<u2',g['lm'],nv,2) if 'lm' in g else None; C=lire('u1',g['col'],nv,4) if 'col' in g else None
    if g['o'].startswith(('murs','vitres','meubles')): tri.append((g['o'],P[I].reshape(-1,3,3)))
    if g['m']=='arbre' and ni%6==0: # une feuille sur trois, plus grande : même feuillage, trois fois plus léger
        q=I.reshape(-1,6)[::3]; e=np.c_[q[:,0],q[:,1],q[:,2],q[:,5]]; e=np.where((e[:,3:]==e[:,:1])|(e[:,3:]==e[:,1:2])|(e[:,3:]==e[:,2:3]),np.c_[e[:,:3],q[:,4]],e); Q=P[e]; c=Q.mean(1,keepdims=True); P=(c+(Q-c)*1.6).reshape(-1,3); e=e.ravel(); N,U=N[e],U[e]; L=L[e] if L is not None else None; C=C[e] if C is not None else None; k=np.arange(len(q))[:,None]*4; I=(k+np.array([0,1,2,0,2,3])).ravel(); nv,ni=len(P),len(I)
    h=dict(o=g['o'],m=g['m'],at=g['at'],p=g['p'],nv=nv,ni=len(I))
    for k,A in (('pos',P),('uv',U)):
        a=A.min(0); s=np.maximum(A.max(0)-a,1e-6); h[k]=pousser(((A-a)/s*65535).round().astype('<u2')); h[k+'q']=[round(float(x),5) for x in (*a,*s)]
    h['nor']=pousser(N)
    if L is not None: h['lm']=pousser(L)
    if C is not None: h['col']=pousser(C)
    h['idx']=pousser(I.astype('<u2' if nv<65536 else '<u4')); G.append(h)
import gzip,base64 # .bin n'est pas servi aux visiteurs d'un lien public : la géométrie part compressée dans un .json
J='["'+base64.b64encode(gzip.compress(b''.join(buf),9)).decode()+'"]'; open(f'{o_}/geo.json','w').write(J); S['groupes']=G; S['compact']=1; S['taille']=len(J)
for a in 'AB': Image.open(f'{D}/lm{a}.png').save(f'{o_}/lm{a}.webp',quality=93,method=4)
for k in {S['mat'][g['m']]['t'] for g in G}-{None}:
    q=f'{O}/tex/{k}.webp'
    if not os.path.exists(q): im=Image.open(f'{W}/tex/{k}.png').convert('RGB'); im.resize([min(512,v) for v in im.size],Image.LANCZOS).save(q,quality=82)
if not os.path.exists(f'{O}/tex/ciel.jpg'): Image.open(f'{W}/tex/ciel.jpg').save(f'{O}/tex/ciel.jpg',quality=88)
# --- où peut-on marcher ? grille de 5 cm par niveau, élargie de la largeur d'une personne
R=S['pieces']; c=.05; X0=min(r['b'][0] for r in R)-2.6; Y0=min(r['b'][1] for r in R)-6.2; X1=max(r['b'][3] for r in R)+2.6; Y1=max(r['b'][4] for r in R)+2.6; nx,ny=int((X1-X0)/c),int((Y1-Y0)/c)
zones=[(*pos(p,(v[0],v[3],0))[:2],*pos(p,(v[2],v[1],0))[:2],v[4]) for v in p.get('niveaux',[])]
def sol(x,y,k):
    z=np.zeros_like(x)
    if k==0:
        for a,b,d,e,l in zones: z=np.where((x>=a)&(x<=d)&(y>=b)&(y<=e),l,z)
    return z+k*Et
grilles=[]
for k in sorted({r['niv'] for r in R}):
    M=np.zeros((ny,nx),bool); Mm=M.copy()
    for o,T in tri:
        if str(k) not in o[:9] and any(ch.isdigit() for ch in o[:9]): continue
        e=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1); m=np.maximum(1,np.ceil(e/.045)).astype(int)
        for q in np.unique(m):
            t=T[m==q]; i,j=np.meshgrid(np.arange(q+1),np.arange(q+1)); ok=i+j<=q; u=np.c_[i[ok],j[ok]]/q; w=np.c_[1-u.sum(1),u]
            for s in range(0,len(t),max(1,2000000//len(w))):
                Z=np.einsum('ab,cbd->cad',w,t[s:s+max(1,2000000//len(w))]).reshape(-1,3); h=Z[:,2]-sol(Z[:,0],Z[:,1],k); Z=Z[(h>.22)&(h<1.55)]; a=((Z[:,0]-X0)/c).astype(int); b=((Z[:,1]-Y0)/c).astype(int); v=(a>=0)&(a<nx)&(b>=0)&(b<ny); (Mm if o.startswith('meubles') else M)[b[v],a[v]]=True
    for m in p['meubles']:
        if m[0]=='marches': x,y,_=pos(p,(m[1],m[2],0)); Mm[int((y-.6-Y0)/c):int((y+.6-Y0)/c),int((x-1.25-X0)/c):int((x+1.0-X0)/c)]=False
    r=3; d=M|Mm
    for a in range(-r,r+1):
        for b in range(-r,r+1):
            if a*a+b*b<=r*r+1: d|=np.roll(np.roll(M,a,0),b,1)
            if a*a+b*b<=2: d|=np.roll(np.roll(Mm,a,0),b,1)
    for u in p['ouv']: # on passe toujours les portes, même si le battant dépasse
        if u['t'] not in 'po' or u.get('niv',0)!=k: continue
        i0,j0=(u['a'],u['c']) if u['o']=='h' else (u['c'],u['b']); i1,j1=(u['b'],u['c']) if u['o']=='h' else (u['c'],u['a']); e=p.get('dec',{}).get(k,(0,0)); q=[*pos(p,(i0-e[0],j0-e[1],0))[:2],*pos(p,(i1-e[0],j1-e[1],0))[:2]]; h=u['o']=='h'; m=min(.2,(abs(q[2]-q[0])+abs(q[3]-q[1])-.3)/2)
        f=lambda v,w,o:int(round((v+w-o)/c)); d[f(q[1],-.42 if h else m,Y0):f(q[3],.42 if h else -m,Y0),f(q[0],m if h else -.42,X0):f(q[2],-m if h else .42,X0)]=False
    if k: # à l'étage, on reste dans la maison
        I=np.zeros_like(M)
        for q in R:
            if q['niv']==k: b=q['b']; I[int((b[1]-.15-Y0)/c):int((b[4]+.15-Y0)/c),int((b[0]-.15-X0)/c):int((b[3]+.15-X0)/c)]=True
        d|=~I
    d[:2]=d[-2:]=True; d[:,:2]=d[:,-2:]=True; grilles.append(d)
V=[]; T=[('Vue du portail',*p['facade'][:1],p['facade'][2],0)] if 0 else []
for nom,_,cc,vv in p['visite']:
    u=.25 if nom=='Entrée' else .5; a=np.array(pos(p,chemin(cc,u))); b=np.array(pos(p,chemin(vv,u))); k=1 if 'etage' in p and a[2]>3 else 0
    if nom=='Escalier' and k==0 and 'etage' in p: a=np.array(pos(p,cc[0])); b=np.array(pos(p,vv[0]))
    d=grilles[k]; i,j=int((a[1]-Y0)/c),int((a[0]-X0)/c)
    if d[max(i,0),max(j,0)] or i<0: y,x=np.nonzero(~d); q=np.argmin((y-i)**2+(x-j)**2); print(' ',nom,'décalé de',round(float(np.hypot(y[q]-i,x[q]-j))*c,2),'m'); a[1],a[0]=Y0+(y[q]+.5)*c,X0+(x[q]+.5)*c
    f=float(sol(a[0],a[1],k)); V.append(dict(nom=nom,p=[round(float(v),3) for v in a[:2]],n=k,o=[round(float(v),3) for v in b-np.array([0,0,a[2]-f-1.6])]))
from scipy.ndimage import label
Z=[label(~d)[0] for d in grilles]; z=lambda v:(v['n'],int(Z[v['n']][int((v['p'][1]-Y0)/c),int((v['p'][0]-X0)/c)])); C={}; [C.setdefault(z(v),[]).append(v['nom']) for v in V]; print('  zones reliées :',list(C.values()))
S['nav']=dict(x0=X0,y0=Y0,c=c,nx=nx,ny=ny,etage=Et,zones=zones,g=[base64.b64encode(np.packbits(d.ravel()).tobytes()).decode() for d in grilles]); S['lieux']=V
m=p['murs']; S['murs']=[[a[0],*pos(p,(a[1],0,0))[:1],*[pos(p,(0,v,0))[1] for v in a[2:4]],0] if a[0]=='v' else [a[0],pos(p,(0,a[1],0))[1],*[pos(p,(v,0,0))[0] for v in a[2:4]],0] for a in m if (a[5] if len(a)>5 else 0)==0]
json.dump(S,open(f'{o_}/scene.json','w'),separators=(',',':'),ensure_ascii=False); print(n,'geo Mo',round(off/1e6,1),'sommets',sum(g['nv'] for g in G),'libre %',[round(100*(1-d.mean())) for d in grilles]); Image.fromarray(np.hstack([(~d[::-1]*255).astype('u1') for d in grilles])).save(f'{W}/{n}/marche.png')
