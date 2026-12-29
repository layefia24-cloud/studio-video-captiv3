"""Bonhomme, plans et tableaux (codes D46, D47, D49, D50, D60 à D71), sans voix. Marque et chiffres inventés : mets les vrais. Photos i/*.jpg à remplacer (dans proj/i/).
   Copie ce fichier en <dossier>/affiche/build.py, change tout, remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> affiche
   Avec une voix : Affiche('work/words.json', …), les mêmes phrases sans t=, et des moments '@mot'. Réglages : affiche.md"""
import sys; sys.path.insert(0,'<studio>/scripts')
from affiche_lib import *
F=Affiche(acc='#f0642b',acc2='#0d4aa6',fond='blanc',coin='courbes')
F.scene('Tu publies / +sans résultat ?+',k='bonhomme',t=0,pose='pense',y=.1)
F.scene('*Zéro* / client',k='bonhomme',t=2.6,pose='montre',panneau=dict(p='VENTES',s=0,de=48),tr='pousse')
F.scene('',k='chiffre',t=5.2,nombre=10,mots=['ERREURS','PAR JOUR'],coin='soleil',tr='diagonale',objets=[O('telephone',x=.3,y=.22,s=330,couleur=1,zoom=1),O('megaphone',x=.72,y=.78,s=360,couleur=1,zoom=1)])
F.scene('Tu portes / tout',k='bonhomme',t=7.6,pose='porte',mot='STRESS',tr='pousse',coin='')
F.scene('Demande à / #tes clients#',k='recherche',t=10.1,tr='flou',mot='idée cadeau',items=['idée cadeau femme','idée cadeau homme','idée cadeau maman','idée cadeau fait main','idée cadeau pas cher'],choix=2,coin='')
F.scene('Relie / +tes pages+',k='relie',t=15.0,tr='monte',mot='Ma boutique en ligne',items=[dict(n='telephone',s='Vidéos'),dict(n='bulle',s='Messages'),dict(n='boutique',s='Magasin'),dict(n='colis',s='Livraison')],coin='')
F.scene('Une idée / +devient une vente+',k='chaine',t=18.4,tr='flou',items=[dict(n='loupe',s='Cherche'),dict(n='camera-film',s='Filme'),dict(n='megaphone',s='Publie'),dict(n='pieces',s='Encaisse')],coin='')
F.scene('Ton / #plan simple#',k='cases',t=21.8,tr='pousse',items=['Le besoin du client','Une vidéo par jour','Une réponse rapide','Une offre claire','La vente'],coin='')
F.scene('Et ça / +recommence+',k='boucle',t=25.4,tr='flou',objet=dict(n='coeur',couleur=1),items=[dict(n='colis',s='Livre'),dict(n='etoile',s='Avis'),dict(n='telephone',s='Partage'),dict(n='caddie',s='Rachat')],coin='fleur')
F.scene('Ce qui / +change+',k='volet',t=28.6,tr='fouet',avant=dict(s='Au hasard',objet='poubelle',items=['Pas de plan','Pas de message']),apres=dict(s='Avec un plan',objet='cible',items=['Un sujet clair','Une seule offre']),fin=31.6,coin='')
F.scene('Mesure / #ce qui compte#',k='tableau',t=32.6,tr='flou',nom='Messages reçus (exemple)',items=[dict(p='Vues',s='12 480'),dict(p='Ventes',s='36')],barres=[3,5,4,7,8,12],noms=['Lun','Mar','Mer','Jeu','Ven','Sam'],coin='')
F.scene('',k='profil',t=35.8,tr='monte',nom='Maison Exemple',bio='Parfums et cadeaux',compteurs=[[27,'vidéos',3],[1238,'abonnés',900],[64,'avis',12]],images=['i/rose.jpg','i/parfum.jpg','i/sac.jpg','i/flacon.jpg','i/jus.jpg','i/studio.jpg'],coin='')
F.scene('',k='releve',t=39,th='nuit',ombre='soie',motif='points',tr='flou',objet='megaphone',etiquette='On lance la publicité',items=['600 000 vues','200 000 personnes','8 000 F investis'],coin='')
F.scene('Avant / de publier',k='valide',t=42.2,tr='zoom',mot='Vérifie',coin='')
F.scene('Et / +travaille en équipe+',k='bonhomme',t=44.6,pose='serre',tetes=['1','2'],tr='pousse',coin='asterisque')
F.ecrire('../proj/affiche.json',fin=2.4)
