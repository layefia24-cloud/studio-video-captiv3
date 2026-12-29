"""Débruitage des cartes de lumière avec Open Image Denoise (bibliothèque fournie avec bpy, filtre RT en HDR)."""
import ctypes as C,sys,os,numpy as np
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter1d as g1
def oidn(c):
    c=np.ascontiguousarray(c,dtype='f4'); o=np.zeros_like(c); n,m=c.shape[:2]; p=C.c_void_p; z=C.c_size_t
    L=C.CDLL(next(q for q in (os.path.join(d,'bpy/lib/libOpenImageDenoise.so.2') for d in sys.path) if os.path.exists(q)))
    for f,r,t in (('NewDevice',p,[C.c_int]),('CommitDevice',None,[p]),('NewFilter',p,[p,C.c_char_p]),('SetSharedFilterImage',None,[p,C.c_char_p,p,C.c_int,z,z,z,z,z]),('SetFilterBool',None,[p,C.c_char_p,C.c_bool]),('CommitFilter',None,[p]),('ExecuteFilter',None,[p]),('GetDeviceError',C.c_int,[p,C.POINTER(C.c_char_p)]),('ReleaseFilter',None,[p]),('ReleaseDevice',None,[p])):
        g=getattr(L,'oidn'+f); g.restype=r; g.argtypes=t
    d=L.oidnNewDevice(1); L.oidnCommitDevice(d); F=L.oidnNewFilter(d,b'RT')
    for k,v in ((b'color',c),(b'output',o)): L.oidnSetSharedFilterImage(F,k,v.ctypes.data,3,m,n,0,0,0)
    L.oidnSetFilterBool(F,b'hdr',True); L.oidnCommitFilter(F); L.oidnExecuteFilter(F); e=C.c_char_p()
    if L.oidnGetDeviceError(d,C.byref(e)): raise RuntimeError(e.value)
    L.oidnReleaseFilter(F); L.oidnReleaseDevice(d); return np.maximum(o,0)
def debruiter(img,rects):
    n=img.size[0]; a=np.empty(n*n*4,'f'); img.pixels.foreach_get(a); a=a.reshape(n,n,4); brut=a[...,:3].copy(); o=oidn(brut)
    src=np.zeros((n,n),bool); dans=np.zeros((n,n),'f4'); fin=[]
    for x,y,w,h in rects:
        dans[y:y+h,x:x+w]=1
        if min(w,h)<9: # pièce fine : moyenne en travers, lissée dans la longueur
            t=brut[y:y+h,x:x+w]; ax=0 if h<=w else 1; pr=g1(t.mean(ax),6,axis=0,mode='nearest'); v=np.broadcast_to(pr[None] if ax==0 else pr[:,None],t.shape); o[y:y+h,x:x+w]=v; src[y:y+h,x:x+w]=True; fin.append((x,y,w,h,v.copy()))
        else: k=3 if min(w,h)>24 else 2; src[y+k:y+h-k,x+k:x+w-k]=True
    i=edt(~src,return_distances=False,return_indices=True); o2=o[i[0],i[1]]
    # bord éclairé alors que le centre est caché sous un autre objet : on garde la vraie lumière du bord
    f=lambda q,s:g1(g1(q,s,axis=0),s,axis=1); q=np.minimum(brut,6)*dans[...,None]; loc=np.stack([f(q[...,c],2) for c in range(3)],-1)/np.maximum(f(dans,2),1e-3)[...,None]; w=(dans>0)&~src; j=edt(~(dans>0),return_distances=False,return_indices=True); w=w[j[0],j[1]]; loc=loc[j[0],j[1]]
    o2=np.where((w&(loc.sum(-1)>1.7*o2.sum(-1)+.12))[...,None],loc,o2)
    for s in (3,2): # lisse le moutonnement restant, sans toucher aux vraies ombres
        l=np.log(o2+.02); m=np.stack([g1(g1(l[...,c],s,axis=0),s,axis=1) for c in range(3)],-1); p=np.exp(-(np.abs(m-l).mean(-1,keepdims=True)/.16)**2); o2=np.maximum(np.exp(l*(1-p)+m*p)-.02,0)
    for x,y,w,h,v in fin: o2[y:y+h,x:x+w]=v
    a[...,:3]=o2; a[...,3]=1; img.pixels.foreach_set(a.ravel()); img.update()
