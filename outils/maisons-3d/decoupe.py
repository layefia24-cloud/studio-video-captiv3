"""Découpe le dessin de la maison dans l'image d'origine, pour le poser au sol en 3D."""
import sys,json; from PIL import Image
D,W=sys.argv[1:3]; B={'A':(20,60,690,1060),'B':(10,80,726,930),'C':(60,460,736,1060),'D':(44,483,352,916),'E':(76,545,656,985)}
N={'A':'bab53974','B':'acf0200e','C':'2c104063','D':'1e2c1f83','E':'21bf050b'}
for k,b in B.items(): im=Image.open(f'{D}/{N[k]}-image.jpg').convert('RGB').crop(b); im.resize((im.width*2,im.height*2),3).save(f'{W}/plans/{k}.png'); json.dump({'boite':b},open(f'{W}/plans/{k}.json','w'))
