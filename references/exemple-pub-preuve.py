"""Style « Pub Preuve » : on montre la demande écrite, le travail qui se fait, puis le résultat. Copie ce fichier en <dossier>/<nom>/build.py, change tout,
   remplace <studio> par le dossier du kit, puis : python3 <studio>/scripts/rendu_gratuit.py <dossier> <nom>
   voix.txt contient les phrases dites ci-dessous, à la suite. La demande et le résultat montrés doivent être vrais. Recette : pub-offre.md"""
import sys; sys.path.insert(0, '<studio>/scripts')
from studio_lib import *
F = Studio('work/words.json', format='9:16', acc='#c97a12', fond='sable', sous_titres=True)
F.scene('Cette pub, personne ne l\'a filmée.', 'titre', th='encre', titre='Cette pub ? / *Aucune caméra*', gros=1.25)
F.scene('Voilà ce qu\'on a écrit.', 'demande', titre='La demande', texte='Fais la vidéo de mon miel, en vingt secondes.', piece=dict(image='miel', s='miel.jpg'), bouton='Créer', ecritT='@Voilà', clicT='@écrit+0.5')
F.scene('Ensuite, les images, la voix et les bruitages se placent.', 'pistes', th='encre', titre='Le montage / *se fait*', images=['miel'], items=['Images', 'Voix', 'Bruits'], finT='@placent')
F.scene('Et voilà le résultat.', 'tourne', th='nuages', titre='Du miel / *tout pur*', sujet=dict(n='miel', s=720), tr='lumiere')
F.scene('Récolté à la main, sans sucre ajouté.', 'schema', titre='Récolté / *à la main*', image='miel', items=[dict(s='sans sucre ajouté', vers=[.4, .42], xy=[.7, .26], t='@sans-0.2')])
F.scene('Le pot est à trois mille francs. Commande le tien sur WhatsApp.', 'offre', titre='', image='miel', prix='3 000 F', note='le pot', garantie='Récolté à la main', bouton='Commande sur WhatsApp', fleche=0,
        prixT='@trois', garantieT='@mille+0.5', boutonT='@Commande')
F.ecrire('../proj/preuve.json', fin=2.8)
