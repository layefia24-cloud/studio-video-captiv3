#!/usr/bin/env python3
"""Change la couleur d'un vêtement d'un personnage détouré (images de perso.py) ou d'un extrait.

  python3 teinte.py perso/montre perso2/montre                 (voile vert -> vieux rose, jean éclairci)
  dans un script : from teinte import recolor ; recolor(image, hijab=350, lum=1.5, smin=.38)

Le vêtement visé est repéré par sa teinte (vert : 50 à 170°) ; il reçoit la nouvelle teinte `hijab`
(en degrés : 350 vieux rose, 5 terracotta, 28 camel, 265 lilas), une saturation régulière (`smin`)
et plus de lumière (`lum`). La peau, le haut marron et le fond ne bougent pas.
Choisir une teinte qui tranche avec le fond ; vérifier sur une image avant de traiter toutes les poses.
"""
from PIL import Image
def hsv(a):
    r,g,b=[a[...,i]/255. for i in range(3)];mx=np.max(a[...,:3],-1)/255.;mn=np.min(a[...,:3],-1)/255.;d=mx-mn+1e-9
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60;s=np.where(mx>0,d/(mx+1e-9),0);return h,s,mx
def rgb(h,s,v):
    c=v*s;x=c*(1-np.abs((h/60)%2-1));m=v-c;z=np.zeros_like(h);k=(h//60)%6
    R=np.select([k==0,k==1,k==2,k==3,k==4,k==5],[c,x,z,z,x,c]);G=np.select([k==0,k==1,k==2,k==3,k==4,k==5],[x,c,c,x,z,z]);B=np.select([k==0,k==1,k==2,k==3,k==4,k==5],[z,z,x,c,c,x])
    return np.stack([R+m,G+m,B+m],-1)
def recolor(im, hijab=350, sat=1.7, lum=1.45, smin=.38):
    a=np.array(im).astype(float);h,s,v=hsv(a)
    m=((h>50)&(h<170)&(s>.04)).astype(float)                      # vert du voile et des chaussures
    # bord doux : poids selon la distance à la plage de teinte
    h2=np.where(m>0,hijab,h);s2=np.where(m>0,np.clip(smin+(s-.25)*.5,smin-.08,smin+.12),s);v2=np.where(m>0,np.clip(v*lum,0,1),v)
    bl=(h>190)&(h<235)&(s>.15)                                    # jean : un peu plus clair
    v2=np.where(bl,np.clip(v2*1.1+.03,0,1),v2);s2=np.where(bl,s2*.9,s2)
    out=a.copy();out[...,:3]=rgb(h2,s2,v2)*255;return Image.fromarray(out.clip(0,255).astype(np.uint8),im.mode)
if __name__=='__main__':
    import glob,os,json,shutil
    src,dst=sys.argv[1],sys.argv[2];os.makedirs(dst,exist_ok=True)
    for f in sorted(glob.glob(src+'/*')):
        if f.endswith('.json'): shutil.copy(f,dst);continue
        im=Image.open(f);im=im.convert('RGBA' if f.endswith('.webp') else 'RGB')
        o=recolor(im);o.save(os.path.join(dst,os.path.basename(f)),quality=92)
