"""Fond nuit et couleurs pleines (codes D9, D14 à D34 et passages), sans voix. Images dans <dossier>/proj/i/ : rose, sac, parfum, flacon, jus, studio en .jpg. La marque « Kalma » est inventée.
   Copie ce fichier en <dossier>/nuit/build.py, change tout, remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> nuit
   Avec une voix : Affiche('work/words.json'), les mêmes phrases sans t=, et des moments '@mot'. Réglages : affiche.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from affiche_lib import *
F=Affiche(fond='nuit',coin='equerre',entree='vague',marque=dict(nom='Kalma'))
S=lambda t,k,p='',**r: F.scene(p,k,t=t,**r); I=lambda n:f'i/{n}.jpg'
IM=[I(x) for x in ('rose','sac','parfum','flacon','jus','studio')]
S(0,'affiche','+Ton produit+ / =décolle=',objets=[O('fusee',y=.62,s=1020,de='coin',couleur=1)],derriere='DÉCOLLE',attend=0)
S(2.5,'calendrier','Prépare / +30 jours+ / _de contenu_',de=1,a=30,fin=4.9,tr='chevron')
S(5.8,'verre','Le client / +touche, il commande+',items=[dict(s='Voir',t=6.6),dict(s='Choisir',t=7.2),dict(s='Payer',t=7.8)],tr='pousse')
S(9.3,'manege','+Tous tes produits+ / _autour d’une idée_',th='couleur',objet=O('montre',tour=1,couleur=1),images=IM+IM[:2],tr='anneaux',coin='')
S(12.0,'classeur','+Feuillette+ / _ta collection_',images=IM,couleurs=1,fin=14.0,tr='blocs')
S(14.7,'cercles','Une offre / +qui tient debout+',items=[dict(s='Prix',t=14.95),dict(s='Besoin',t=15.35),dict(s='Preuve',t=15.75)],uni=16.5,tr='fouet')
S(18.0,'ciseaux','On garde / =l’essentiel=',garde='Le message',jette=['Le blabla','Le flou'],coupe=19.2,tr='fouet')
S(20.6,'podium','+Vise+ / _la première place_',items=[dict(s='Toi',t=21.9),dict(s='Autre',t=21.4),dict(s='Autre',t=20.9)],tr='pousse')
S(23.9,'zero','Combien / +de risque ?+',th='blanc',mot='Risque',plonge=26.0,tr='eclair',coin='')
S(26.55,'pastille','+L’idée+ / qui change tout',th='couleur2',objet=O('ampoule',couleur=1,r=10),tr='zoom',coin='')
S(28.9,'deplie','+Ton plan+ / _est prêt_',nom='Le plan',items=['Une accroche','Une preuve','Une demande'],th='papier',ouvre=29.5,tr='iris',coin='zigzag')
S(31.8,'lot','Sors / *du lot*',th='papier',objet='sac',saute=33.2,tr='monte',coin='feuille')
S(34.6,'tampon','+Validé+ / par toi',th='papier',img=I('sac'),mot='Validé',tampon=35.8,tr='pousse',coin='feuille')
S(37.2,'sol','+Prends place+',th='papier',objet=O('fauteuil',s=820,couleur=1),tr='bande',coin='')
S(39.3,'ruban','+Vite+ / _emballé_',th='couleur',objet=O('sac',s=720,couleur=1),col='#0d4aa6',tr='chevron',coin='')
S(41.4,'ailes','+Ton budget+ / s’envole ?',th='couleur2',objet=O('billets',s=560,couleur=1),part=43.2,tr='iris',coin='')
S(44.1,'ardoise','+Note tout+',th='papier',items=[dict(s='Une offre claire',t=44.7),dict(s='Une belle photo',t=45.3),dict(s='Un seul bouton',t=45.9)],tr='fouet',coin='etoile')
S(47.3,'foule','+Ils regardent+ / *enfin*',th='papier',objets=[O('trophee',y=.45,s=620,tour=1,couleur=1)],tr='flou',coin='')
S(49.9,'autour',objet=O('telephone',s=470),cercle=1,items=[dict(s='Voir',t=50.6),dict(s='Aimer',t=51.0),dict(s='Partager',t=51.4),dict(s='Acheter',t=51.8,accent=1)],tr='vrille')
S(53.2,'bouton','À toi / +de jouer+',mot='Je commence',th='couleur2',clic=54.7,tr='blocs',coin='')
F.ecrire('../proj/nuit.json',fin=2.6)
