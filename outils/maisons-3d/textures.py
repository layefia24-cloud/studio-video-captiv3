"""Textures dessinées par calcul (bois, carrelage, tissu, herbe…), carrées et répétables."""
import numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFilter
N=1024
def bruit(n,ex,ey=None,seed=0,octaves=4):
    r=np.random.default_rng(seed); ey=ey or ex; out=np.zeros((n,n)); a=1; tot=0
    fx=np.fft.fftfreq(n)[None,:]; fy=np.fft.fftfreq(n)[:,None]
    for o in range(octaves):
        w=np.fft.fft2(r.standard_normal((n,n)))
        g=np.exp(-2*(np.pi**2)*((fx*ex/2**o)**2+(fy*ey/2**o)**2))
        b=np.fft.ifft2(w*g).real; b/=b.std()+1e-9; out+=a*b; tot+=a; a*=.55
    return out/tot
def col(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],float)
def img(a): return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def bois(c1,c2,seed,rang=6,planche=True,joint=.55):
    g=bruit(N,120,2.2,seed,3); g2=bruit(N,300,26,seed+1,2); t=np.clip(.5+.17*g+.2*g2,0,1)
    a=col(c1)*(1-t[...,None])+col(c2)*t[...,None]
    if planche:
        r=np.random.default_rng(seed); h=N//rang
        for k in range(rang):
            y0,y1=k*h,(k+1)*h if k<rang-1 else N; dec=r.integers(0,N); L=[N//2,N-N//2]; x=dec
            roll=r.integers(0,N); a[y0:y1]=np.roll(a[y0:y1],roll,1)
            for l in L:
                xs=(np.arange(x,x+l))%N; a[y0:y1][:,xs]*=r.uniform(.86,1.1); a[y0:y1][:,[x%N,(x+1)%N]]*=joint; x+=l
            a[y0:y0+2]*=joint
    return a
def carreaux(c,cj,nx,ny,seed,var=.03,j=5,marbre=0):
    a=np.ones((N,N,3))*col(c); r=np.random.default_rng(seed); w,h=N//nx,N//ny
    if marbre:
        v=np.abs(bruit(N,90,90,seed,5)); v=np.exp(-v*9); a-=v[...,None]*marbre*np.array([1,.97,.92]); a+=bruit(N,150,150,seed+3,2)[...,None]*3
    for i in range(nx):
        for k in range(ny): a[k*h:(k+1)*h,i*w:(i+1)*w]*=1+r.uniform(-var,var)
    for i in range(nx): a[:,i*w:i*w+j]=col(cj)
    for k in range(ny): a[k*h:k*h+j]=col(cj)
    return a
def tissu(c,seed,f=.09):
    y,x=np.mgrid[:N,:N]; t=(np.sin(x*2*np.pi/8)*np.sin(y*2*np.pi/8)); return col(c)*(1+f*.5*t[...,None]+f*.45*bruit(N,3,3,seed,2)[...,None])
def pave(c,cj,seed):
    a=np.ones((N,N,3))*col(cj); r=np.random.default_rng(seed); h=128; w=256
    for k in range(8):
        for i in range(-1,5):
            x=i*w+(k%2)*128; f=r.uniform(.86,1.1); x0,x1=max(0,x+4),min(N,x+w-4)
            if x1>x0: a[k*h+4:(k+1)*h-4,x0:x1]=col(c)*f
    for k in range(1,8,2): a[k*h+4:(k+1)*h-4,:124]=a[k*h+4:(k+1)*h-4,-124:][:, :1]
    return a*(1+.05*bruit(N,3,3,seed,3)[...,None])
def pierre(seed):
    a=np.ones((N,N,3))*col('8d8578'); r=np.random.default_rng(seed); y=0
    while y<N:
        h=min(int(r.choice([48,64,80])),N-y); x=0
        while x<N:
            w=min(int(r.integers(110,300)),N-x); c=col(r.choice(['d8cfc0','c6bba9','e3dccf','b7ac9b','cfc4b2']))
            a[y+3:y+h-3,x+3:x+w-3]=c*r.uniform(.93,1.05); x+=w
        y+=h
    return a*(1+.07*bruit(N,6,6,seed,4)[...,None])
def tuiles(c,seed):
    a=np.ones((N,N,3))*col(c); r=np.random.default_rng(seed); h=128
    for k in range(8):
        g=np.linspace(1.12,.72,h)[:,None,None]; a[k*h:(k+1)*h]*=g; a[(k+1)*h-9:(k+1)*h]*=.45
        for i in range(8):
            x=(i*128+(k%2)*64)%N; a[k*h:(k+1)*h,x:x+4]*=.55; a[k*h:(k+1)*h,x:min(N,x+128)]*=r.uniform(.93,1.07)
    return a*(1+.03*bruit(N,3,3,seed)[...,None])
def tapis(fond,trait,seed,genre):
    im=img(tissu(fond,seed,.13)); d=ImageDraw.Draw(im); t=tuple(int(v) for v in col(trait))
    if genre=='losange':
        for k in range(-4,9):
            for s in (1,-1):
                d.line([(k*256,0),(k*256+s*N,N)],fill=t,width=9)
    elif genre=='bord':
        for m,w in ((40,16),(76,5)): d.rectangle([m,m,N-m,N-m],outline=t,width=w)
    else:
        r=np.random.default_rng(seed)
        for _ in range(9):
            x,y=r.integers(0,N,2); q=int(r.integers(90,260)); d.arc([x-q,y-q,x+q,y+q],0,360,fill=t,width=12)
    return np.array(im.filter(ImageFilter.GaussianBlur(1.2)),float)*(1+.05*bruit(N,2,2,seed)[...,None])
def tableau(k):
    P=[('f1e9dc',['c8643c','e0a458','2f4a4f','d9c7ad']),('e9ede8',['37594f','8fae9a','d8b26a','1f2f33']),('f4ede6',['1d2b45','c98f6b','e7cdb8','7b8ea8'])][k%3]
    im=img(np.ones((N,N,3))*col(P[0])); d=ImageDraw.Draw(im); C=[tuple(int(v) for v in col(c)) for c in P[1]]
    if k%3==0:
        d.ellipse([560,120,860,420],fill=C[1]); d.pieslice([80,420,820,1240],180,360,fill=C[0]); d.pieslice([420,560,1140,1300],180,360,fill=C[2]); d.rectangle([0,860,N,N],fill=C[3])
    elif k%3==1:
        for i,(x,h) in enumerate(((180,620),(330,760),(500,860),(670,700),(820,560))):
            d.line([(x,960),(x+(i-2)*24,960-h)],fill=C[3],width=9)
            for j in range(7):
                yy=940-h+j*h/7.5; xx=x+(i-2)*24*(1-j/7.5)
                for s in (-1,1): d.ellipse([xx+s*52-46,yy-20,xx+s*52+46,yy+22],fill=C[(i+j)%2])
        d.ellipse([400,60,560,220],fill=C[2])
    else:
        for j in range(6):
            pts=[(x,430+j*95+60*np.sin(x/170+j*.9)+26*np.sin(x/70+j)) for x in range(0,N+20,20)]
            d.polygon(pts+[(N,N),(0,N)],fill=C[[2,1,3,0,1,0][j]])
        d.ellipse([610,110,800,300],fill=C[1])
    return np.array(im,float)
def faire(D):
    os.makedirs(D,exist_ok=True)
    herbe=col('76865a')*(1+.13*bruit(N,3,3,5,2)[...,None]+.12*bruit(N,60,60,6,3)[...,None])
    T={'parquet':bois('b98a5a','e2bd8c',1),'parquet_clair':bois('c9ab84','ecd6b4',2),'parquet_fonce':bois('6e4a30','a47650',3),'noyer':bois('5a3a26','8d6243',4,planche=False),'chene':bois('c39c6c','e6c89b',7,planche=False),
     'carr_clair':carreaux('ebe7df','cfc9be',2,2,1,.02,5,26),'carr_gris':carreaux('a9a9a6','8b8b88',2,2,2,.05,5,14),'mur_sdb':carreaux('f1f1ee','d2d2cd',4,8,3,.025,5),'mur_bleu':carreaux('8fb0b3','dfe6e4',8,8,4,.1,6),'marbre':carreaux('f3f1ed','f3f1ed',1,1,8,0,0,60),
     'credence':carreaux('e8e4db','c9c3b6',4,8,9,.05,6),'terrasse':carreaux('c9c2b5','a49c8d',4,4,10,.06,7),'pave':pave('a7a29a','7b766e',5),'pierre':pierre(3),'tuile':tuiles('4a5058',4),'herbe':herbe,'crepi':np.ones((N,N,3))*250*(1+.022*bruit(N,2.5,2.5,9,3)[...,None]),
     'lin':tissu('ece6da',1),'gris':tissu('9a9c9d',2),'beige':tissu('d3c4ad',3),'vert':tissu('7d8f78',4),'bleu':tissu('4d6680',5),'terre':tissu('bb6f4b',6),'creme':tissu('f4f0e8',7,.05),'ocre':tissu('d6a44c',8),'charbon':tissu('4b4e53',9),'rose':tissu('d8b0a2',10),
     'tapis1':tapis('eee6d8','6b6258',1,'losange'),'tapis2':tapis('d9cdbb','a4603e',2,'bord'),'tapis3':tapis('cfd6d3','6f8a8a',3,'arcs'),'art0':tableau(0),'art1':tableau(1),'art2':tableau(2)}
    for k,a in T.items(): img(a).save(f'{D}/{k}.png')
def ciel(f,w=2048):
    """ciel bleu avec quelques nuages, image à 360° (z vers le haut)"""
    from scipy.ndimage import map_coordinates
    h=w//2; el=(.5-(np.arange(h)+.5)/h)*np.pi; az=(np.arange(w)+.5)/w*2*np.pi; E,A=np.meshgrid(el,az,indexing='ij'); z=np.sin(E); X=np.cos(E)*np.cos(A); Y=np.cos(E)*np.sin(A)
    C=np.stack([np.interp(z,[0,.12,.55],[a,b,c]) for a,b,c in ((.90,.68,.30),(.94,.84,.55),(.97,.97,.88))],-1)*255
    b=bruit(N,46,46,21,6); d=1/(np.maximum(z,.03)+.16); n=map_coordinates(b,[(X*d*150+400)%N,(Y*d*260+300)%N],order=1,mode='wrap'); k=np.clip((n-.25)/1.1,0,1); k=k*k*(3-2*k)*np.clip(z*9,0,1)*.9
    img(C*(1-k[...,None])+np.array([252,253,255])*k[...,None]).save(f,quality=93)
if __name__=='__main__':
    faire(sys.argv[1]); ciel(sys.argv[1]+'/ciel.jpg')
