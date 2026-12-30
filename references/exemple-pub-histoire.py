"""Style « Pub Histoire » : un personnage vit le problème, trouve la solution, puis l'offre. Copie ce fichier en <dossier>/<nom>/build.py, change tout,
   remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> <nom>
   voix.txt contient les phrases dites ci-dessous, à la suite. Autres poses : python3 <studio>/scripts/objets.py homme (ou femme). Recette : pub-offre.md
   Le personnage est inventé : ne le présente pas comme un vrai client. Prix inventé pour l'exemple."""
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F = Studio('work/words.json', format='9:16', acc='#e2571e', fond='sable', sous_titres=True)
P = lambda n, **k: dict(trait=0, y=.15, gros=1.15, objets=[O(n, x=.5, y=.52, s=980, **k)])
F.scene('Demain, c\'est l\'anniversaire de sa fille.', 'titre', titre='*Demain,* / sa fille a 6 ans', **P('homme-telephone'))
F.scene('Et il a oublié le gâteau.', 'titre', titre='Il a oublié / *le gâteau*', tr='coupe', **P('homme-decourage'))
F.scene('Il cherche partout.', 'titre', th='encre', titre='=22 h=', y=.4, gros=1.6, trait=0)
F.scene('Puis il écrit un message.', 'demande', titre='Un *message*', texte='Bonsoir, un gâteau aux fraises pour demain ?', bouton='Envoyer', ecritT='@Puis', clicT='@message+0.3')
F.scene('Le lendemain, on sonne à la porte.', 'titre', th='plein', deco='arcs', titre='Le lendemain, / +on sonne+', trait=0, y=.15, gros=1.15, objets=[O('scooter', x=.5, y=.5, s=760)], tr='store')
F.scene('Sa fille n\'en saura jamais rien.', 'titre', titre='Ouf. / *Sauvé.*', **P('homme-bravo'))
F.scene('Ton gâteau est à huit mille francs, livré demain. Écris-nous ce soir.', 'offre', titre='', image='gateau-fraises', prix='8 000 F', note='livraison comprise', garantie='Livré demain', bouton='Écris-nous ce soir', fleche=0, prixT='@huit-0.2', garantieT='@livré', boutonT='@Écris')
F.ecrire('../proj/histoire.json', fin=2.8)
