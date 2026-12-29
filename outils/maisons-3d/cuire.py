"""cuire.py <dossier de travail> <A-E> [taille des cartes] [échantillons] : construit, éclaire, enregistre <nom>/maison.blend"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,maison,plans; from debruit import debruiter
W,n=sys.argv[1:3]; res=int(sys.argv[3]) if len(sys.argv)>3 else 4096; ech=int(sys.argv[4]) if len(sys.argv)>4 else 48
os.makedirs(f'{W}/{n}',exist_ok=True); t=time.time(); m=maison.Maison(plans.PLANS[n],W).construire(); print('faces',sum(len(f.f) for f in m.O.values()),round(time.time()-t),'s',flush=True)
m.versblender(res); print('maillage',round(time.time()-t),'s',flush=True); B=[f'{W}/{n}/brut{a}.npy' for a in 'AB']
if len(sys.argv)>5: # reprise : cuisson déjà faite
    for a,b in zip('AB',B): m.lm[a].pixels.foreach_set(np.load(b))
else:
    m.cuire(ech)
    for a,b in zip('AB',B): q=np.empty(res*res*4,'f'); m.lm[a].pixels.foreach_get(q); np.save(b,q)
for a in 'AB':
    debruiter(m.lm[a],m.rects[a]); m.lm[a].filepath_raw=f'{W}/{n}/LM{a}.exr'; m.lm[a].file_format='OPEN_EXR'; m.lm[a].save()
m.finir(); [i.pack() for i in m.lm.values()]; bpy.ops.wm.save_as_mainfile(filepath=f'{W}/{n}/maison.blend'); print('fini',round(time.time()-t),'s')
