"""flash.py <dossier d'images> : trouve les images isolées ratées (différentes de la précédente ET de la suivante, qui se ressemblent)."""
import sys,os,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as T
D=sys.argv[1]; F=sorted(f for f in os.listdir(D) if f.endswith('.jpg'))
def l(f):
    i=Image.open(f'{D}/{f}'); i.draft('RGB',(270,480)); return np.asarray(i.convert('RGB').resize((90,160),Image.BOX),np.float32)
with T(4) as t: I=list(t.map(l,F))
# part de l'image qui change nettement
d=lambda a,b:float((np.abs(a-b).max(2)>40).mean())*100
n=0
for i in range(len(F)):
    if i==0: a=b=d(I[0],I[1]); c=0 if d(I[1],I[2])<a/3 else a
    elif i==len(F)-1: a=b=d(I[i],I[i-1]); c=d(I[i-1],I[i-2])
    else: a,b,c=d(I[i],I[i-1]),d(I[i],I[i+1]),d(I[i-1],I[i+1])
    if min(a,b)>1.2 and min(a,b)>1.35*c: n+=1; print(F[i],round(a,1),round(b,1),round(c,1))
print(len(F),'images,',n,'suspectes')
