"""export3d.py <W> <nom> : maison.blend -> géométrie + lumières + trajectoire, pour le moteur temps réel (vidéo et visite interactive)."""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,film,plans; from maison import MAT; from PIL import Image
W,n=sys.argv[1:3]; F=film.Film(W,n); p=F.p; D=f'{W}/{n}/web'; os.makedirs(D,exist_ok=True); LMAX=6.0
R=[]
for r in p['pieces']:
    x0,y0,x1,y1=r['r']; k=r['niv']; d=p.get('dec',{}).get(k,(0,0)); q=lambda a,b:((a-d[0]-p['c'][0])/p['s'],-(b-d[1]-p['c'][1])/p['s']); (a,b),(c,e)=q(x0,y1),q(x1,y0); l=max([v[4] for v in p.get('niveaux',[]) if v[0]<=(x0+x1)/2<=v[2] and v[1]<=(y0+y1)/2<=v[3] and k==0]+[0]); z=k*p.get('etage',3.05)
    R.append(dict(nom=r['nom'],b=[a,b,z+l,c,e,z+p.get('H',2.75)],dehors=bool(r.get('dehors')),niv=k))
B=np.array([r['b'] for r in R]); deh=np.array([r['dehors'] for r in R]); buf=[]; off=0; G=[]
def pousser(a):
    global off
    b=a.tobytes(); b+=b'\0'*(-len(b)%4); o=off; buf.append(b); off+=len(b); return o
bpy.context.view_layer.update()
for o in F.sc.objects:
    if o.type!='MESH' or o.name=='plan': continue
    me=o.data; nl=len(me.loops); vi=np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(nl*3,'f'); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); uv={}
    for k in ('tex','lm'): a=np.empty(nl*2,'f'); me.uv_layers[k].data.foreach_get('uv',a); uv[k]=a.reshape(-1,2)
    ve='c' in me.color_attributes
    if ve: c=np.empty(nl*4,'f'); me.color_attributes['c'].data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3]
    me.calc_loop_triangles(); nt=len(me.loop_triangles); T=np.empty(nt*3,'i4'); me.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3); pi=np.empty(nt,'i4'); me.loop_triangles.foreach_get('polygon_index',pi); mi=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index',mi); mt=mi[pi]
    P=co[vi]; ce=P[T].mean(1)+no[T].mean(1)*.15; pc=np.full(nt,-1)
    if not o.name.startswith(('jardin','toit','ext')):
        for i,b in enumerate(B): pc[(ce[:,0]>=b[0])&(ce[:,0]<=b[3])&(ce[:,1]>=b[1])&(ce[:,1]<=b[4])&(ce[:,2]>=b[2]-.3)&(ce[:,2]<=b[5]+.3)&(not deh[i])]=i
    fond=(ce[:,1]>B[:,4].max()+1)&o.name.startswith('ext_plantes') # haie et arbres du fond : visibles dès la première image
    for m in np.unique(mt):
        nom,at=me.materials[m].name.split('@')
        refl=MAT[nom][2]>.1 or (len(MAT[nom])>3 and MAT[nom][3] in('metal','verre'))
        for q,av in ([(q,None) for q in np.unique(pc[mt==m])] if refl else [(None,v) for v in np.unique(fond[mt==m])]):
            t=T[(mt==m)&((pc==q) if q is not None else fond==av)]; u,inv=np.unique(t.ravel(),return_inverse=True)
            # fusion des sommets identiques
            K=np.c_[P[u].round(4),no[u].round(2),uv['tex'][u].round(4),uv['lm'][u].round(6)]; K2,i1,i2=np.unique(K,axis=0,return_index=True,return_inverse=True); u=u[i1]; ix=i2.ravel()[inv.ravel()].astype('u4')
            g=dict(o='ext_haie' if av else o.name,m=nom,at=at,p=-1 if q is None else int(q),nv=len(u),ni=len(ix)); g['pos']=pousser(P[u].astype('f4')); g['nor']=pousser(np.c_[(no[u]*127).round().clip(-127,127),np.zeros(len(u))].astype('i1')); g['uv']=pousser(uv['tex'][u].astype('f4'))
            if at in 'AB': g['lm']=pousser((uv['lm'][u]*65535).round().astype('u2'))
            if ve: g['col']=pousser(np.c_[(c[u]*127).clip(0,255),np.zeros(len(u))].astype('u1'))
            g['idx']=pousser(ix); G.append(g)
open(f'{D}/geo.bin','wb').write(b''.join(buf)); r=np.random.default_rng(0)
for a in 'AB':
    im=bpy.data.images['LM'+a]; s=im.size[0]; x=np.empty(s*s*4,'f'); im.pixels.foreach_get(x); x=x.reshape(s,s,4)[::-1,:,:3]; y=np.sqrt(np.clip(x/LMAX,0,1))*255+r.uniform(-.5,.5,x.shape); Image.fromarray(y.round().clip(0,255).astype('u1')).save(f'{D}/lm{a}.png',compress_level=1); print(a,'p99',np.percentile(x,99.5).round(2))
N=film.dur(p); obj=[o for o in F.sc.objects if o.type=='MESH']; noms=[o.name for o in obj]; fr=[]
for i in range(N):
    F.placer(i/film.FPS); bpy.context.view_layer.update(); q=F.cam.matrix_world.to_quaternion(); ca=[round(float(v),5) for v in (*F.cam.location,q.x,q.y,q.z,q.w,np.degrees(F.cam.data.angle))]; et=[]
    for k,o in enumerate(obj):
        if o.hide_render: et.append([k,0])
        elif any(abs(v)>1e-5 for v in o.location) or any(abs(v-1)>1e-5 for v in o.scale): et.append([k,1,*[round(v,4) for v in (*o.location,*o.scale)]])
    fr.append([ca,et,round(float(F.mix.inputs[0].default_value),3)])
json.dump(dict(fps=film.FPS,n=N,objets=noms,images=fr),open(f'{D}/film.json','w'))
json.dump(dict(nom=n,titre=p['titre'],lmax=LMAX,pieces=R,groupes=G,plan=[list(v.co) for v in F.plan.data.vertices],mat={k:dict(c=v[0] if isinstance(v[0],str) else (v[0][2] if len(v[0])>2 else 'ffffff'),t=None if isinstance(v[0],str) else v[0][0],k=1 if isinstance(v[0],str) else v[0][1],r=v[1],s=v[2],g=v[3] if len(v)>3 else '') for k,v in MAT.items()}),open(f'{D}/scene.json','w'))
print(n,'groupes',len(G),'Mo',round(off/1e6,1),'images',N)
