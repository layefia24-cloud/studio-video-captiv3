"""Pub courte 9:16 qui vend une offre (style « Pub » du catalogue), sans visage. Copie ce fichier en <dossier>/<nom>/build.py, change tout,
   remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> <nom>
   voix.txt contient les phrases dites ci-dessous, à la suite (le premier texte de chaque scène). Recette complète : pub-offre.md
   Produit, prix et garantie sont inventés pour l'exemple : mets les vrais, et seulement ceux que la personne t'a donnés."""
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F = Studio('work/words.json', format='9:16', acc='#e2571e', fond='sable', sous_titres=True)
# 1. l'accroche : ce que la personne veut, ou ce qu'elle rate
F.scene('Et si ton parfum tenait toute la journée ?', 'telephone', titre='Un parfum / *qui reste*', images=['i/flacon.jpg', 'i/rose.jpg', 'i/parfum.jpg'], arret=2)
F.scene('Du matin', 'cinema', titre='*8 h*', image='i/rose.jpg', cote='centre', tr='coupe')
F.scene('jusqu\'au soir.', 'cinema', titre='*20 h*', image='i/parfum.jpg', cote='centre', tr='coupe')
# 2. les raisons : un grand numéro sur la couleur, puis la preuve
F.scene('Première raison.', 'numero', th='plein', deco='arcs', titre='', n=1, tr='store')
F.scene('Il est concentré.', 'schema', titre='Il est / *concentré*', image='i/parfum.jpg', items=[dict(s='peu d\'eau', vers=[.52, .62], xy=[.76, .3])])
F.scene('Deuxième raison.', 'numero', th='plein', deco='arcs', titre='', n=2, tr='store')
F.scene('Une goutte suffit.', 'titre', th='encre', titre='Une seule / *goutte*', y=.3, trait=0, objets=[O('goutte', x=.5, y=.56, s=420, t='@goutte-0.3')])
F.scene('Pas besoin d\'en remettre.', 'titre', titre='~Toutes les heures~ / *une seule fois*', gros=1.2)
# 3. ce qu'on reçoit
F.scene('Tu reçois le flacon, le coffret, et la livraison.', 'jetons', titre='Tu reçois / *tout ça*', items=[dict(n='parfum-luxe', s='Le flacon', t='@reçois'), dict(n='cadeau', s='Le coffret', t='@flacon+0.3'), dict(n='scooter', s='La livraison', t='@coffret+0.3')])
# 4. l'offre, puis le bouton : l'écran reste 3 secondes de plus
F.scene('Aujourd\'hui, il est à dix mille francs. Satisfait ou remboursé. Clique sur le bouton et commande.', 'offre', titre='', image='parfum-luxe', ancien='15 000 F', prix='10 000 F', reduc='−33 %',
        garantie='Satisfait ou remboursé', garantie2='pendant 7 jours', bouton='Clique et commande', barreT='@Aujourd', prixT='@dix', garantieT='@Satisfait', boutonT='@Clique')
F.ecrire('../proj/pub.json', fin=2.8)
