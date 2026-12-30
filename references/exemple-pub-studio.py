"""Style « Pub Studio » : fond noir, lumière dorée, le produit tourne sous un projecteur. Copie ce fichier en <dossier>/<nom>/build.py, change tout,
   remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> <nom>
   Mets de vraies belles photos dans <dossier>/proj/i/ : celles de la personne, sinon Pinterest (`images_web.cjs pinterest`, voir conseils-premium.md).
   voix.txt contient les phrases dites ci-dessous, à la suite. Une photo sur fond noir va en plein écran (`cinema`). Une photo détourée peut pivoter : scène `tourne`, sujet='i/produit.png'.
   Seuls montre, trophee, colis et telephone font un tour complet (tour=1). Recette : pub-offre.md. Prix et garantie inventés pour l'exemple."""
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F = Studio('work/words.json', format='9:16', acc='#d9a441', fond='nuages', sous_titres=True)
F.scene('Elle ne se montre pas.', 'eclats', legende=False, items=['Discrète.', 'Précise.'])
F.scene('Elle se remarque.', 'cinema', titre='Elle se / *remarque*', image='i/montre.jpg', cote='centre', clair=1, tr='lumiere')
F.scene('Un cadran noir. Un boîtier doré.', 'cinema', titre='Chaque *détail* / compte', image='i/detail.jpg', cote='centre', clair=1, tr='coupe')
F.scene('Et une seule heure à retenir :', 'titre', titre='Une seule heure', y=.45)
F.scene('la tienne.', 'eclats', legende=False, items=['La tienne.'], tr='coupe')
F.scene('Elle est à vingt-cinq mille francs, garantie un an. Commande maintenant.', 'offre', titre='', photo='i/montre.jpg', prix='25 000 F', garantie='Garantie 1 an', bouton='Commande maintenant', prixT='@vingt-0.1', garantieT='@garantie', boutonT='@Commande', tr='lumiere')
F.ecrire('../proj/studio.json', fin=2.8)
