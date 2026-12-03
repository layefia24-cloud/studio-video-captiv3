"""Détoure des autocollants à bord blanc posés sur un fond clair (planche de mascotte) en PNG transparents.

  python3 decoupe_autocollant.py planche.jpg sourire reflechit pouce serieux   -> sourire.png, reflechit.png, …
Les autocollants sont rangés de gauche à droite, ligne par ligne. Les trous de fond (entre un bras et le corps) sont retirés.
Dépendances : numpy, scipy, pillow."""
import sys, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd
def stickers(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int)
    white=a.min(axis=2)>=244; lab,n=nd.label(~white)
    border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    mn=a.min(axis=2); sat=a.max(axis=2)-mn; idx=np.arange(1,n+1)
    mb=nd.mean(mn,lab,idx); ms=nd.mean(sat,lab,idx); sz=nd.sum(np.ones_like(mn),lab,idx)
    # fond = touche le bord, ou zone fermée claire et grise (trou entre un bras et le corps)
    bgl=[i for i in idx if i in border or (mb[i-1]>150 and ms[i-1]<15 and sz[i-1]>300)]
    fg=nd.binary_opening(~np.isin(lab,bgl),iterations=2)
    holes=nd.binary_fill_holes(fg)&~fg; hl,hn=nd.label(holes)
    if hn:
        hs=nd.sum(holes,hl,range(1,hn+1)); fg|=np.isin(hl,[i+1 for i,v in enumerate(hs) if v<400])
    # le bord blanc qui entourait un trou de fond : on le garde (c'est le contour de l'autocollant)
    lab2,_=nd.label(fg); out=[]
    for kk,sl in enumerate(nd.find_objects(lab2),1):
        if (sl[0].stop-sl[0].start)*(sl[1].stop-sl[1].start)<200*200: continue
        m=nd.gaussian_filter((lab2[sl]==kk).astype(float),1.0)
        out.append((sl[0].start,sl[1].start,Image.fromarray(np.dstack([a[sl],(m*255).clip(0,255)]).astype(np.uint8),'RGBA')))
    out.sort(key=lambda t:(round(t[0]/300),t[1])); return [o[2] for o in out]
if __name__=='__main__':
    for s,nm in zip(stickers(sys.argv[1]),sys.argv[2:]): s.save(f'{nm}.png'); print(nm,s.size)
