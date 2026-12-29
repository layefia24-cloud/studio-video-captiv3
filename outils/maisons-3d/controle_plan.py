"""Superpose murs et ouvertures relevés sur le plan d'origine."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw; import plans
D,out=sys.argv[1:3]; ims=[]
for n,p in plans.PLANS.items():
    im=Image.open(f"{D}/{p['image']}").convert('RGB'); d=ImageDraw.Draw(im,'RGBA')
    for m in p['murs']:
        o,c,a,b=m[:4]; e=(m[4] if len(m)>4 else 9)/2; d.rectangle([a,c-e,b,c+e] if o=='h' else [c-e,a,c+e,b],fill=(255,0,0,110))
    for q in p['ouv']:
        o,c,a,b=q['o'],q['c'],q['a'],q['b']; d.rectangle([a,c-7,b,c+7] if o=='h' else [c-7,a,c+7,b],fill=(0,160,255,190) if q['t']!='p' else (0,200,0,190))
    for q in p['meubles']:
        x=q[1][1] if isinstance(q[1],tuple) else q[1]; d.ellipse([x-4,q[2]-4,x+4,q[2]+4],fill=(180,0,255,200))
    dx=p.get('dec',{}).get(1,(0,0))[0]
    for v in p['visite']: d.line([(x,y) for x,y,_ in v[2]],fill=(255,140,0,255),width=3)
    y0=440 if n in 'CDE' else 90; ims.append(im.crop((0,y0,im.width,im.height)))
W=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)),'white'); x=0
for i in ims: W.paste(i,(x,0)); x+=i.width
W.save(out)
