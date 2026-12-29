"""film.py <W> <nom> <debut> <fin> [pas] : images de la visite. Le plan s'affiche, les murs montent, les meubles se posent, le toit arrive, on entre, on visite."""
import sys,os,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,plans; from image import *
FPS=24
def lisse(t,a,b): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def rebond(t,a,d): u=min(1,max(0,(t-a)/d)); c=1.4; return 0 if u<=0 else 1+(c+1)*(u-1)**3+c*(u-1)**2
T_PLAN,T_MURS,T_SOL,T_MEUB,T_TOIT,T_DESC,T_VISITE=1.5,(1.5,3.2),(2.9,3.8),3.05,(6.7,7.7),(7.5,10.2),10.2
def sequences(p):
    t=T_VISITE; S=[]
    for i,(nom,d,c,v) in enumerate(p['visite']): S.append((t,t+d,nom,c,v)); t+=d
    return S,t,t+3.6
def dur(p): return round(sequences(p)[2]*FPS)
class Film:
    def __init__(s,W,n):
        s.sc,s.cam=ouvrir(W,n); s.p=p=plans.PLANS[n]; s.S,s.t1,s.t2=sequences(p); s.et='etage' in p
        # le plan d'origine posé au sol, à l'échelle exacte
        im=bpy.data.images.load(f"{W}/plans/{n}.png"); C=json.load(open(f"{W}/plans/{n}.json")); x0,y0,x1,y1=C['boite']; a,b,_=pos(p,(x0,y1,0)); c,d,_=pos(p,(x1,y0,0)); z=max([l[4] for l in p.get('niveaux',[])]+[0])+.012
        me=bpy.data.meshes.new('plan'); me.from_pydata([(a,b,z),(c,b,z),(c,d,z),(a,d,z)],[],[(0,1,2,3)]); l=me.uv_layers.new(name='uv'); l.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); o=bpy.data.objects.new('plan',me); s.sc.collection.objects.link(o); m=bpy.data.materials.new('plan'); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=T.nodes.new; L=T.links.new; t=N('ShaderNodeTexImage'); t.image=im; e=N('ShaderNodeEmission'); e.inputs[1].default_value=2.6; tr=N('ShaderNodeBsdfTransparent'); s.mix=N('ShaderNodeMixShader'); q=N('ShaderNodeOutputMaterial'); L(t.outputs[0],e.inputs[0]); L(tr.outputs[0],s.mix.inputs[1]); L(e.outputs[0],s.mix.inputs[2]); L(s.mix.outputs[0],q.inputs[0]); me.materials.append(m); s.plan=o; s.dim=(c-a,d-b,(a+c)/2,(b+d)/2)
        s.g={k:[o for o in s.sc.objects if o.name.startswith(k)] for k in ('sol','murs','plafond','vitres','meubles','toit','ext','jardin')}
        for o in s.g['meubles']: 
            B=np.array([v[:] for v in o.bound_box]); s.cen=getattr(s,'cen',{}); s.cen[o.name]=((B[:,0].min()+B[:,0].max())/2,(B[:,1].min()+B[:,1].max())/2,B[:,2].min())
        X=[pos(p,(r['r'][i],r['r'][j],0)) for r in p['pieces'] if not r.get('niv') for i,j in ((0,1),(2,3))]; s.diag=hypot(max(q[0] for q in X)-min(q[0] for q in X),max(q[1] for q in X)-min(q[1] for q in X))
        s.ordre={o.name:i for i,o in enumerate(sorted(s.g['meubles'],key=lambda o:(o.name[7],-s.cen[o.name][1],s.cen[o.name][0])))}
    def niv(s,o): return int(next((c for c in o.name if c.isdigit()),0))
    def placer(s,t):
        fin=t>=s.t1; av=t<T_VISITE; Et=s.p.get('etage',3)
        def z(o,k,dz=0,b=0): o.scale=(1,1,max(k,1e-3)); o.location=(0,0,dz+b*(1-k)); 
        for o in s.sc.objects:
            if o.type=='MESH': o.hide_render=False
        s.plan.hide_render=not(av and t<T_SOL[1]); s.mix.inputs[0].default_value=1-lisse(t,*T_SOL)
        if av or fin:
            kt=1 if False else lisse(t,*T_TOIT) if av else 0
            for o in s.g['toit']+s.g['plafond']: 
                o.hide_render=kt<=0 ; o.location=(0,0,(1-kt)*5)
            for o in s.g['murs']+s.g['vitres']+s.g['sol']+s.g['meubles']+s.g['toit']+s.g['plafond']:
                n=s.niv(o) if not o.name.startswith('toit') else 0; b=Et*n; haut=0
                if n==1: # l'étage se pose sur le rez-de-chaussée
                    k=lisse(t,5.0,6.1) if av else 1; haut=(1-k)*8
                    if fin: haut=lisse(t,s.t1+.2,s.t1+1.2)*3.2-0
                    if k<=0: o.hide_render=True
                if o.name.startswith(('murs','vitres')):
                    if n==0 and av:
                        k=lisse(t,*T_MURS); o.scale=(1,1,max(k,1e-3)); o.hide_render=k<=0 or (o.name.startswith('vitres') and k<1)
                    else: o.location=(0,0,haut)
                elif o.name.startswith('sol'):
                    if n==0: o.hide_render=av and t<T_SOL[0]
                    else: o.location=(0,0,haut)
                elif o.name.startswith('meubles'):
                    k=1
                    if av and n==0: k=rebond(t,T_MEUB+s.ordre[o.name]*.12,.55)
                    if k<=0: o.hide_render=True
                    x,y,zz=s.cen[o.name]; k=max(k,1e-3); o.scale=(k,k,k); o.location=(x*(1-k),y*(1-k),zz*(1-k)+haut)
                elif n==1 and o.name.startswith('plafond'): o.location=(0,0,(1-kt)*5)
            if fin and s.et: pass
            for o in s.g['ext']+s.g['jardin']:
                k=lisse(t,2.4,3.6) if av and 'loin' not in o.name else 1; o.hide_render=k<=0; o.location=(0,0,-(1-k)*1.2 if not o.name.startswith('jardin') else 0)
            if av and t<2.4:
                for o in s.g['jardin']: o.hide_render=False
        else:
            for o in s.sc.objects:
                if o.type=='MESH': o.location=(0,0,0); o.scale=(1,1,1)
        s.camera(t)
    def camera(s,t):
        p=s.p; w,h,cx,cy=s.dim; H=max(max(h,w*1.62)*1.30,1.52*s.diag*(1.12 if s.et else 1)); F0=p['facade'][0]; v0=p['visite'][0]
        if t<T_VISITE:
            a=lisse(t,1.3,4.6); b=t; az=radians(-90+a*38+max(0,t-3)*7); el=radians(89.9-a*37); R=H/.93*(1-.10*a) ; f=50
            zb=(3.0 if s.et else 0)*lisse(t,4.8,6.2)
            P=np.array([cx*(1-a)+R*cos(el)*cos(az),cy*(1-a)+R*cos(el)*sin(az),R*sin(el)+zb]); C=np.array([cx*(1-a),cy*(1-a)-.4*a,.4*a+zb*.5])
            g=lisse(t,*T_DESC)
            if g>0:
                A=np.array(pos(p,v0[2][0])); D=np.array(pos(p,v0[3][0])); M=np.array(pos(p,F0)); M=M+(M-D)*.12*np.array([1,1,0])
                Q=(1-g)**2*P+2*g*(1-g)*(M+np.array([4.5,-3.0,7 if not s.et else 9]))+g*g*A; P=Q; C=C*(1-g)+D*g; f=50+g*20
            viser(s.cam,P,C,f)
            if a==0: s.cam.rotation_euler=(0,0,0); s.cam.location=(cx,cy,R)
        elif t<s.t1:
            for a,b,nom,c,v in s.S:
                if a<=t<b:
                    u=(t-a)/(b-a); 
                    if a>T_VISITE: u=.06+.94*u*(1.12-.12*u)
                    else: u=.35*u+.65*u*u*(3-2*u)
                    viser(s.cam,pos(p,chemin(c,min(u,1))),pos(p,chemin(v,min(u,1))),70 if a==T_VISITE else 76)
        else:
            u=(t-s.t1)/(s.t2-s.t1); az=radians(-62+u*30); el=radians(50+4*u); R=H*(.92+.16*u*(2-u)); zb=2.2 if s.et else 0; viser(s.cam,(R*cos(el)*cos(az),R*cos(el)*sin(az)-.4,R*sin(el)+zb),(0,-.6,zb*.8),50)
if __name__=='__main__':
    W,n,a,b=sys.argv[1:5]; pas=int(sys.argv[5]) if len(sys.argv)>5 else 1; ech=int(sys.argv[6]) if len(sys.argv)>6 else 100; D=f'{W}/{n}/'+(sys.argv[7] if len(sys.argv)>7 else 'im'); os.makedirs(D,exist_ok=True)
    F=Film(W,n); N=dur(F.p); a=int(a); b=min(N,int(b)); F.sc.render.resolution_percentage=ech; t0=time.time(); k=0
    for i in range(a,b,pas):
        q=f'{D}/{i:05d}.jpg'
        if os.path.exists(q): continue
        F.placer(i/FPS); F.sc.render.filepath=q[:-4]+'_.jpg'; bpy.ops.render.render(write_still=True); os.replace(q[:-4]+'_.jpg',q); k+=1
    print(n,'total',N,'faites',k,round((time.time()-t0)/max(k,1),2),'s/image')
