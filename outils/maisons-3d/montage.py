"""montage.py <W> <nom> <sortie.mp4> : habille les images (nom de la pièce, mini-plan avec la position) et ajoute de légers bruitages."""
import sys,os,subprocess,json,wave; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from math import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter
import plans; from film import *
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../scripts/fonts/Poppins-%s.ttf'); f=lambda n,t:ImageFont.truetype(F%n,t)
DIM={'A':{'Cuisine':'3,2 × 2,5 m','Chambre 1':'3,6 × 3,6 m','Chambre 2':'3,0 × 3,6 m','Chambre 3':'4,1 × 3,0 m','Salle à manger':'3,2 × 3,1 m','Salon':'3,2 × 3,6 m'},
 'B':{'Chambre 1':"17'8 × 17'7 pieds",'Chambre 2':"17'2 × 17'7 pieds",'Chambre 3':"17'1 × 17'3 pieds",'Chambre 4':"17'3 × 17'3 pieds",'Cuisine':'14 × 13 pieds','Salon':"20 × 15'7 pieds",'Salle de bain 1':"11 × 7'3 pieds",'Salle de bain 2':"11'8 × 7'7 pieds",'Escalier':"18'7 × 15'7 pieds"},'C':{},'D':{},
 'E':{'Chambre 1':'10 × 9 pieds','Chambre 2':'9 × 8 pieds','Chambre 3':'8 × 8 pieds','Cuisine':'8 × 7 pieds','Salle à manger':'8 × 7 pieds','Salle de bain':'6 × 5 pieds','Salle d’eau':'5 × 4 pieds'}}
def ombre(im,r=14,k=1.0):
    a=im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*k))); o=Image.new('RGBA',im.size,(0,0,0,255)); o.putalpha(a); o.alpha_composite(im); return o
def etiquette(nom,dim):
    im=Image.new('RGBA',(1000,240),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([40,46,48,46+(120 if dim else 72)],4,fill=(255,196,110,255)); d.text((74,34),nom,font=f('Medium',76),fill='white')
    if dim: d.text((77,126),dim,font=f('Medium',36),fill=(255,255,255,235))
    return ombre(im,16,1.1)
def titre(p):
    im=Image.new('RGBA',(1080,300),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((540,60),p['titre'],font=f('Bold',78),fill='white',anchor='mt'); 
    return ombre(im,18,1.2)
def coller(im,c,x,y,a):
    if a<=0: return
    if a<1: c=c.copy(); c.putalpha(c.split()[3].point(lambda v:int(v*a)))
    im.paste(c,(int(x),int(y)),c)
class Mini:
    def __init__(s,W,n,niv):
        p=plans.PLANS[n]; dx=p.get('dec',{}).get(niv,(0,0))[0]; X=[r['r'] for r in p['pieces'] if r['niv']==niv]; m=10; s.b=(min(r[0] for r in X)-m,min(r[1] for r in X)-m,max(r[2] for r in X)+m,max(r[3] for r in X)+m); w,h=s.b[2]-s.b[0],s.b[3]-s.b[1]; s.k=min(250/w,300/h); s.dx=dx; q=3; K=s.k*q; W_,H_=int(w*K),int(h*K); im=Image.new('RGBA',(W_+36*q,H_+36*q),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([0,0,im.width-1,im.height-1],26*q,fill=(255,255,255,236)); g=lambda x,y:((x-s.b[0])*K+18*q,(y-s.b[1])*K+18*q)
        for r in p['pieces']:
            if r['niv']==niv: d.rectangle([*g(*r['r'][:2]),*g(*r['r'][2:])],fill=(236,232,224) if not r.get('dehors') else (223,232,216))
        for m_ in p['murs']:
            if (m_[5] if len(m_)>5 else 0)==niv:
                o,c,a,b=m_[:4]; e=5; d.rectangle([*g(a,c-e),*g(b,c+e)] if o=='h' else [*g(c-e,a),*g(c+e,b)],fill=(52,56,62))
        for o in p['ouv']:
            if o.get('niv',0)==niv:
                c,a,b=o['c'],o['a'],o['b']; e=6; d.rectangle([*g(a,c-e),*g(b,c+e)] if o['o']=='h' else [*g(c-e,a),*g(c+e,b)],fill=(236,232,224) if o['t'] in 'po' else (120,176,214))
        s.im=im.resize((im.width//q,im.height//q),Image.LANCZOS); s.ombre=ombre(Image.new('RGBA',(s.im.width+80,s.im.height+80),(0,0,0,0)),1)
    def faire(s,c,v):
        q=3; im=s.im.resize((s.im.width*q,s.im.height*q)); o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o); g=lambda x,y:(((x+s.dx-s.b[0])*s.k+18)*q,((y-s.b[1])*s.k+18)*q); x,y=g(c[0],c[1]); y=min(y,im.height-10*q); a=degrees(atan2(v[1]-c[1],v[0]-c[0])); R=62*q; d.pieslice([x-R,y-R,x+R,y+R],a-24,a+24,fill=(255,140,40,115)); r=9*q; d.ellipse([x-r,y-r,x+r,y+r],fill=(255,120,20),outline='white',width=3*q); im.alpha_composite(o); return im.resize(s.im.size,Image.LANCZOS)
def bruitages(p,S,t1,t2,out):
    sr=44100; n=int(t2*sr); a=np.zeros(n); r=np.random.default_rng(1)
    def souffle(t,d,g,f0,f1):
        m=int(d*sr); x=r.standard_normal(m); X=np.fft.rfft(x); fr=np.fft.rfftfreq(m,1/sr); u=np.linspace(0,1,m); A=np.fft.irfft(X*np.exp(-(np.log((fr+1)/f0)/.5)**2),m); B=np.fft.irfft(X*np.exp(-(np.log((fr+1)/f1)/.5)**2),m); y=(A/A.std()*(1-u)+B/B.std()*u)*np.sin(pi*u)**2*g; i=int(t*sr); y=y[:max(0,n-i)]; a[i:i+len(y)]+=y
    def pose(t,g,f0):
        m=int(.16*sr); u=np.arange(m)/sr; y=(np.sin(2*pi*f0*u*(1-u*1.2))*np.exp(-u*42)+.25*r.standard_normal(m)*np.exp(-u*190))*g; i=int(t*sr); a[i:i+m]+=y[:max(0,n-i)]
    souffle(T_MURS[0],1.7,.035,250,900); nb=len({q[1] if not isinstance(q[1],tuple) else q[1][1] for q in p['meubles']}); [pose(T_MEUB+.3+k*.12,.075,150+(k*37)%90) for k in range(10)]; souffle(T_TOIT[0],1.1,.03,700,250); pose(T_TOIT[1]-.05,.13,85); souffle(T_DESC[0]+.5,2.0,.022,300,700)
    for q in S[1:]: souffle(q[0]-.22,.5,.03,500,1400)
    souffle(t1-.25,.8,.03,350,1100)
    if 'etage' in p: souffle(4.9,1.1,.03,700,250); pose(6.05,.13,85)
    w=wave.open(out,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a,-1,1)*32000).astype('<i2').tobytes()); w.close()
if __name__=='__main__':
    W,n,out=sys.argv[1:4]; D=f'{W}/{n}/'+(sys.argv[4] if len(sys.argv)>4 else 'im'); p=plans.PLANS[n]; S,t1,t2=sequences(p); N=dur(p); son=f'{W}/{n}/son.wav'; bruitages(p,S,t1,t2,son)
    E={q[2]:etiquette(q[2],DIM[n].get(q[2])) for q in S}; ti=titre(p); M={k:Mini(W,n,k) for k in {r['niv'] for r in p['pieces']}}; bord=np.linspace(-1,1,1920)[:,None]**2*.55+np.linspace(-1,1,1080)[None]**2*.45; vig=(1-.20*np.clip(bord-.35,0,1)**1.3)[...,None].astype('f4')
    u=np.linspace(0,1,256); COURBE=(255*(u+.10*np.sin(2*pi*(u-.5))*(u*(1-u)*4)**.5*.9)).clip(0,255).astype('f4') # un peu plus de contraste
    def habiller(i):
        t=i/FPS; im=Image.open(f'{D}/{i:05d}.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,55,2)); im=Image.blend(im.convert('L').convert('RGB'),im,1.16); x=COURBE[np.asarray(im)]; im=Image.fromarray(np.clip(x*vig,0,255).astype('uint8'))
        if t<T_DESC[0]: coller(im,ti,0,1560,lisse(t,.3,.8)*(1-lisse(t,T_DESC[0]-.5,T_DESC[0])))
        elif t>=t1: coller(im,ti,0,1560,lisse(t,t1+.5,t1+1.0))
        for a,b,nom,c,v in S:
            if a<=t<b:
                u=min(1,(t-a)/(b-a)); k=lisse(t,a+.12,a+.42)*(1-lisse(t,b-.22,b-.02)); coller(im,E[nom],20-30*(1-k),1560,k); u=.06+.94*u*(1.12-.12*u) if a>T_VISITE else .35*u+.65*u*u*(3-2*u); cc,vv=chemin(c,min(1,u)),chemin(v,min(1,u)); niv=1 if 'etage' in p and cc[2]>3.0 and 1 in M else 0; mi=M[niv].faire(cc,vv); coller(im,mi,1080-mi.width-44,150,lisse(t,T_VISITE,T_VISITE+.5))
        return im
    if len(sys.argv)>5: # essai : quelques images seulement
        for i in map(int,sys.argv[5].split(',')): habiller(i).save(f'{W}/{n}/h{i:05d}.jpg')
        sys.exit()
    P=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-i',son,'-c:v','libx264','-preset','medium','-crf','21','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for i in range(N):
        im=habiller(i)
        P.stdin.write(im.tobytes())
    P.stdin.close(); P.wait(); print(out,N,'images',round(N/FPS,1),'s')
