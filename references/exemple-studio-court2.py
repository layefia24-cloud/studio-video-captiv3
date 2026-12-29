"""Vidéo courte 9:16 en style « studio premium » avec les nouvelles scènes et les nouveaux passages (K36 à K88). Elle en montre beaucoup d'un coup : dans une vraie vidéo, garde deux sortes de passages.
   Copie ce fichier en <dossier>/<nom>/build.py, change tout, remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> <nom>
   voix.txt contient les phrases ci-dessous, à la suite ; laisse environ une seconde de silence après une scène qui explique. Réglages : studio.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F=Studio('work/words.json',format='9:16',acc='#b8863b',fond='creme',marque=dict(nom='Studio Kalma'))
S,P,R,L,J=['i/'+x+'.jpg' for x in ('sac','parfum','rose','flacon','jus')]
F.scene('Tes clients posent / +toujours+ / *les mêmes questions ?*','messages',th='nuages',messages=['C’est encore disponible ?','Quel est le prix ?','Vous livrez où ?','Je peux voir le détail ?','C’est quelle taille ?','Ça arrive quand ?'])
F.scene('Réponds avant, / dans +une seule vidéo.+','decoupe',th='nuit',tr='voile',sujet='femme-telephone')
F.scene('Montre d\'abord / +le produit,+ / sans attendre.','telephone',images=[J,R,L,S],pas=.36)
F.scene('Ouvre tout : la photo, le prix, la livraison.','dossier',th='brume',tr='store',legende=False,nom='Mon produit',items=[dict(image=S,s='La photo',t='@photo-0.2'),dict(n='etiquette',s='Le prix',t='@prix-0.2'),dict(n='scooter',s='La livraison',t='@livraison-0.2')])
F.scene('Puis choisis tes images, / +sans pitié.+','classement',th='charbon',rangs=[dict(s='À garder',items=[S,P,L]),dict(s='À refaire',items=[R,J]),dict(s='À jeter',items=['i/studio.jpg'])])
F.scene('Vends ton parfum, ton tissu, ton savoir, ton talent.','roue',th='nuages',tr='cercle',legende=False,mots=[dict(s='parfum',t='@parfum-0.2'),dict(s='tissu',t='@tissu'),dict(s='savoir',t='@savoir'),dict(s='talent',t='@talent')])
F.scene('Et parle / à +tout le monde,+ à la boutique, à l\'atelier, au marché.','ondes',th='nuit',legende=False,coeur='megaphone',items=[dict(s='La boutique',t='@boutique-0.2'),dict(s='L’atelier',t='@atelier-0.2'),dict(s='Le marché',t='@marché-0.2')])
F.scene('Au programme : / filmer, écrire, puis publier.','liste',tr='store',legende=False,items=[dict(s='Filmer',faitT='@filmer+0.2',fait=1),dict(s='Écrire',faitT='@écrire',fait=1),dict(s='Publier')],encours=2,encoursT='@publier-0.25')
F.scene('Une photo / *suffit* / pour commencer.','titre',th='plein',tr='rayons',gros=1.25,poussiere=1)
F.ecrire('../proj/court2.json',fin=1.8)
