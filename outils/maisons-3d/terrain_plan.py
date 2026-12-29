import sys,json; sys.path.insert(0,sys.argv[1]); W=sys.argv[2]
import types; 
import numpy
sys.modules['meubles']=types.ModuleType('meubles')
import plans; from PIL import Image,ImageDraw,ImageFont
E=plans.E; b=(76,545,656,985); k=4; SS=1
im=Image.new('RGB',((b[2]-b[0])*k,(b[3]-b[1])*k),'#fbfaf7'); d=ImageDraw.Draw(im)
q=lambda x,y:((x-b[0])*k,(y-b[1])*k)
N='#12335f'; O='#e0693f'; ft=lambda s,w='Bold':ImageFont.truetype(sys.argv[1]+f'/../../scripts/fonts/Poppins-{w}.ttf',s)
for i in range(0,im.width,41*k//2): d.line((i,0,i,im.height),fill='#e6ecf3',width=2)
for i in range(0,im.height,41*k//2): d.line((0,i,im.width,i),fill='#e6ecf3',width=2)
for o,c,a,z,e in E['murs']:
    r=(a,c-e/2,z,c+e/2) if o=='h' else (c-e/2,a,c+e/2,z); d.rectangle((*q(*r[:2]),*q(*r[2:])),fill=N)
for w in E['ouv']:
    c,a,z,e=w['c'],w['a'],w['b'],5; h=w['o']=='h'
    r=(a,c-e,z,c+e) if h else (c-e,a,c+e,z); d.rectangle((*q(*r[:2]),*q(*r[2:])),fill='#fbfaf7')
    if w['t']!='p':
        for s in (-3,0,3): d.line((*q(*((a,c+s) if h else (c+s,a))),*q(*((z,c+s) if h else (c+s,z)))),fill=N,width=5)
    elif w.get('vantail',True):
        L=z-a; v=w['v']; p=(a,c) if w['g']=='a' else (z,c); 
        if not h: p=(c,a) if w['g']=='a' else (c,z)
        x,y=p; d.line((*q(x,y),*(q(x,y+v*L) if h else q(x+v*L,y))),fill=O,width=7)
        sg=1 if w['g']=='a' else -1
        import math; A0=math.degrees(math.atan2(0,sg) if h else math.atan2(sg,0)); A1=math.degrees(math.atan2(v,0) if h else math.atan2(0,v)); lo,hi=sorted((A0,A1)); 
        if hi-lo>180: lo,hi=hi,lo+360
        X,Y=q(x,y); R=L*k; d.arc((X-R,Y-R,X+R,Y+R),lo,hi,fill=O,width=4)
T=dict(ch2='Chambre 2',cuisine='Cuisine',ch1='Chambre 1',sdb='Bain',salle='Séjour',suite='Salle d’eau',ch3='Chambre 3',salon='Salon',garage='Garage',porche='Entrée')
for r in E['pieces']:
    if r['nom'] not in T: continue
    x0,y0,x1,y1=r['r']; X,Y=q((x0+x1)/2,(y0+y1)/2); s=60 if min(x1-x0,y1-y0)>85 else 44; m=(x1-x0)*(y1-y0)/41**2
    if r['nom']=='salle': X-=0
    d.text((X,Y-18),T[r['nom']],font=ft(s),fill=N,anchor='mm'); d.text((X,Y+s*.75),f'{m:.0f} m²',font=ft(int(s*.72),'SemiBold') if 0 else ft(int(s*.72)),fill=O,anchor='mm')
im.save(W+'/plans/E.png'); json.dump({'boite':b},open(W+'/plans/E.json','w')); im.resize((1160,880)).save(W+'/plan_vu.jpg')
