"""Les illustrations déjà dans le kit (objets détourés et icônes) : trouver, regarder, copier. Rien à chercher sur internet.

  python3 scripts/objets.py                               # la liste des métiers et des idées
  python3 scripts/objets.py restaurant livraison          # ce qui va avec ces mots (métier, idée ou objet)
  python3 scripts/objets.py beaute --planche work/p.jpg   # une image avec tout, pour choisir en regardant
  python3 scripts/objets.py --copier proj/i caddie i-colis   # copie en PNG transparent, pour n'importe quel style de vidéo

Noms simples (caddie, fusee) = grands objets, 900 px. Noms en « i- » (i-colis) = icônes colorées, 520 px.
Dans la famille « Affiche vivante » : O('caddie'), O('i-colis'). Droits : scripts/objets/LICENCES.txt
"""
import json, os, re, sys, unicodedata
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'objets')
TOUS = json.load(open(os.path.join(D, 'tailles.json')))
METIERS = {
 'e-commerce': 'vente en ligne ecommerce boutique produit commande livraison | caddie colis cadeau etiquette carte telephone boutique ordi-portable sac bulle graphique fenetre i-caddie i-sacs-achats i-colis i-etiquette i-cadeau i-camion i-scooter i-carte-paiement i-ruban i-telephone i-recu i-repere i-ticket',
 'boutique': 'magasin commerce physique commercant marche vendeur | boutique sac etiquette caisse etagere panier ardoise miroir calculatrice cadeau diable i-magasin i-grand-magasin i-sacs-achats i-etiquette i-recu i-panier i-poignee-main i-panneau i-billet',
 'logiciel': 'application app saas site web digital numerique code developpeur informatique ia intelligence artificielle automatisation outil | ordi-portable fenetre code tablette telephone engrenage fusee carte-mere cadenas cle graphique cloche i-ordinateur i-ecran i-robot i-engrenage i-puzzle i-lien i-web i-wifi i-bug i-fusee i-clavier i-souris i-cadenas i-bouclier i-telephone-fleche i-reglages i-eclair i-etincelles i-baguette-magique i-disquette i-antenne i-batterie i-cadenas-ouvert i-manette i-imprimante',
 'produit digital': 'formation ebook livre pdf cours en ligne coach coaching infoproduit education ecole apprendre guide | ebook lecture ordi-portable tablette encyclopedies carnet pupitre ecran-projection dossier trophee ampoule i-livre i-livres i-diplome i-cahier i-crayon i-lecture i-ecole i-note i-cerveau i-ampoule i-telephone-fleche bloc i-parchemin i-plume i-regle',
 'freelance': 'service services prestation prestataire agence consultant client contrat devis bureau entreprise independant secretariat | contrat ordi-portable bureau dossier calculatrice carnet bulle horloge fauteuil valise i-mallette i-contrat i-presse-papiers i-calendrier i-agenda i-poignee-main i-facture i-stylo i-dossier i-archives i-chronometre i-carte-identite i-immeuble i-cravate bloc i-dossier-ouvert i-trombone i-punaise i-imprimante i-parchemin',
 'argent': 'prix paiement finance banque epargne budget cout gratuit cher revenu vente gagner perdre risque | billets pieces carte coffre calculatrice graphique etiquette sac i-sac-argent i-argent-envole i-billet i-piece i-banque i-carte-paiement i-recu i-balance i-courbe-hausse i-courbe-baisse i-barres i-diamant',
 'contenu': 'video createur youtube tiktok instagram reseaux sociaux montage photo photographe audio podcast marketing publicite design graphiste | camera-film appareil-photo megaphone lecture magneto telephone poste mur-photos cadre-photo bombes-peinture i-camera i-camera-cinema i-clap i-micro i-micro-studio i-casque i-appareil-photo i-image i-palette i-pinceau i-pellicule i-musique i-megaphone i-lecture i-pouce tele i-television i-journal i-aimant i-feu i-lunettes-cool',
 'message': 'whatsapp communaute abonne commentaire contact email client avis relation support telephone appel | bulle enveloppe telephone telephone-fixe cloche coeur megaphone i-bulle i-bulle-pensee i-enveloppe i-enveloppe-fleche i-email i-boite-reception i-cloche i-telephone-combine i-coeur i-pouce i-applaudir i-personnes i-personne i-yeux i-haut-parleur i-index-bas i-index-droite i-main-leve fleche i-fleche-bas i-fleche-droite',
 'livraison': 'transport voyage logistique colis expedition import export taxi chauffeur tourisme | colis caisse caisse-bois diable valise boussole pneu voiture-bachee i-colis i-camion i-scooter i-moto i-voiture i-taxi i-bus i-velo i-avion i-bateau i-bagage i-carte-monde i-globe i-repere i-boussole i-pickup i-essence',
 'restaurant': 'cuisine traiteur nourriture alimentation repas manger boulangerie patisserie fast-food boisson epicerie marche fruit legume | marmite poele cuisiniere planche-cuisine gateau gateau-fraises croissant bouilloire chariot-cafe panier bol-bois thermos micro-ondes pomme avocat citron citron-vert kiwi grenade-fruit gingembre oignon patate-douce i-assiette i-marmite i-poele i-riz i-bol i-salade i-pizza i-burger i-frites i-sandwich i-poulet i-poisson i-oeuf i-pain i-baguette i-croissant i-gateau i-cupcake i-donut i-biscuit i-chocolat i-glace i-cafe i-jus i-gobelet i-theiere i-miel i-sel i-mangue i-banane i-ananas i-pasteque i-orange i-pomme i-fraise i-avocat i-tomate i-carotte i-mais i-oignon i-piment i-arachide i-coco i-panier panier-couvercle',
 'beaute': 'cosmetique soin peau maquillage parfum coiffure coiffeur barbier salon ongles cheveux esthetique | flacon pot rouge miroir fauteuil-coiffeur vase i-rouge-levres i-lotion i-miroir i-vernis i-barbier i-peigne i-rasoir i-savon i-rose i-goutte i-etincelles i-ciseaux',
 'mode': 'vetement habit couture couturier tailleur chaussure bijou accessoire tissu sac | tshirt sac lunettes montre montre-connectee chapeau miroir valise bottes i-robe i-tshirt i-jean i-chemise-femme i-sac-main i-pochette i-sac-dos i-basket-chaussure i-talon i-chaussure i-sandale i-casquette i-echarpe i-cravate i-lunettes-soleil i-lunettes i-bague i-aiguille i-fil i-pelote i-montre i-couronne i-ciseaux i-regle',
 'artisan': 'btp chantier construction bricolage reparation mecanicien plombier electricien menuisier peintre garage outil travaux | marteau perceuse tournevis pince cle-molette scie truelle boite-outils ciment echelle escabeau metre gants bombes-peinture pneu groupe-electrogene ampoule-led engrenage i-marteau i-cle-outil i-tournevis i-boite-outils i-scie i-brique i-echelle i-casque-chantier i-grue i-prise i-usine',
 'maison': 'immobilier decoration meuble interieur location logement menage nettoyage electromenager hotel | canape-clair canape-noir fauteuil chaise-verte table-basse buffet suspension lampe vase vase-dore cadre-dore coussins coussins-motifs miroir plante plante-verte succulente climatiseur ventilateur cuisiniere micro-ondes balai bidon cle i-maison i-maison-simple i-porte i-canape i-lit i-chaise i-balai i-eponge i-seau i-savon i-plante i-immeuble i-cle',
 'agriculture': 'jardin plante ferme elevage champ agricole nature fleuriste ecologie | arrosoir plante plante-verte succulente gants bottes truelle bidon panier i-tracteur i-pousse i-feuille i-plante i-tournesol i-bouquet i-rose i-mais i-tomate i-carotte i-arachide i-oeuf i-goutte i-soleil i-recyclage i-nuage',
 'sante': 'medical medecin pharmacie clinique bien-etre dentiste | trousse-secours microscope i-stethoscope i-pilule i-seringue i-dent i-pansement i-ambulance i-hopital i-coeur i-cerveau i-goutte',
 'sport': 'fitness gym football salle competition | ballon trophee i-ballon-foot i-ballon-basket i-tennis i-muscle i-gants-boxe i-maillot i-basket-chaussure i-velo i-chronometre i-coupe i-medaille-or i-medaille-argent i-medaille-bronze',
 'evenement': 'fete mariage anniversaire animation decoration cadeau musique | cadeau gateau gateau-fraises ukulele ballon i-cadeau i-confetti i-boule-confetti i-ballon-fete i-gateau i-bouquet i-tickets i-ruban i-musique i-appareil-photo i-arc-en-ciel canard',
 'reussite': 'succes objectif croissance gagner victoire premier meilleur but progres | trophee cible fusee graphique etoile escabeau i-coupe i-medaille-or i-couronne i-cible i-fusee i-courbe-hausse i-etoile i-etoile-brillante i-cent i-confetti i-muscle fleche i-fleche-haut i-feu',
 'temps': 'rapide vite urgence attente retard minute jour delai derniere chance | horloge reveil sablier montre i-chronometre i-reveil i-montre i-sablier i-calendrier i-agenda i-eclair ordi',
 'probleme': 'erreur danger piege attention arnaque stop echec peur stress question difficile | piege poubelle bouee camera-surveillance loupe i-attention i-interdit i-croix i-question i-exclamation i-bombe i-explosion i-stop i-coeur-brise i-courbe-baisse i-batterie-faible i-corbeille i-cloche-coupee i-choc i-peur i-pleure i-fatigue i-reflexion i-parapluie i-extincteur',
 'idee': 'solution conseil astuce secret decouverte reflechir creatif innovation | ampoule ampoule-led loupe cle boussole jumelles lampe i-ampoule i-cerveau i-etincelles i-baguette-magique i-loupe i-cle i-puzzle i-reflexion i-oeil',
 'confiance': 'securite preuve garantie protection avis satisfait valide accord | cadenas coffre coeur contrat bouee i-bouclier i-cadenas i-valide i-coche i-poignee-main i-pouce i-etoile i-coeur i-coeur-yeux i-sourire i-etoiles-yeux i-coeur-feu',
}
SYN = {'camera': 'film video', 'colis': 'carton paquet', 'poste': 'radio musique', 'magneto': 'cassette musique', 'ordi': 'ordinateur ancien', 'ordi-portable': 'ordinateur pc laptop', 'fenetre': 'site page web navigateur', 'carte': 'bancaire bleue visa', 'diable': 'chariot', 'rouge': 'levres', 'pot': 'creme', 'flacon': 'serum huile parfum', 'graphique': 'courbe hausse statistiques', 'lecture': 'play', 'etiquette': 'promo promotion solde reduction', 'i-etiquette': 'promo solde', 'telephone': 'smartphone portable mobile', 'i-telephone': 'smartphone portable mobile', 'bulle': 'message discussion', 'caddie': 'panier achat', 'i-caddie': 'panier achat', 'suspension': 'lampe lumiere', 'canape-clair': 'salon', 'canape-noir': 'salon'}
def n(s): return unicodedata.normalize('NFD', s.lower().replace('œ', 'oe')).encode('ascii', 'ignore').decode()
def mots(s): return {w[:-1] if len(w) > 4 and w[-1] in 'sx' else w for w in re.findall(r'[a-z0-9]+', n(s))}
def liste(m): return METIERS[m].split('|')[1].split()
def cherche(q):
    """les noms qui vont avec ces mots : d'abord l'objet lui-même, puis tout le métier"""
    Q = mots(' '.join(q)); a, b = [], []
    for o in TOUS:
        if Q & mots(o + ' ' + SYN.get(o, '')): a.append(o)
    for m, v in METIERS.items():
        if Q & (mots(m) | mots(v.split('|')[0])): b += liste(m)
    return list(dict.fromkeys(sorted(a, key=lambda o: o.startswith('i-')) + b))
def planche(L, sortie):
    from PIL import Image, ImageDraw, ImageFont
    c, col = 170, min(8, max(1, len(L))); im = Image.new('RGB', (col * c, -(-len(L) // col) * (c + 22)), '#fff'); d = ImageDraw.Draw(im); f = ImageFont.load_default(13)
    for i, o in enumerate(L):
        x, y = i % col * c, i // col * (c + 22); p = Image.open(f'{D}/{o}.webp').convert('RGBA'); p.thumbnail((c - 24, c - 24))
        im.paste(p, (x + (c - p.width) // 2, y + (c - p.height) // 2), p); d.text((x + c / 2, y + c + 6), o, fill='#222', font=f, anchor='mm')
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True); im.save(sortie, quality=88); print('Regarde :', sortie)
def main(a):
    if a and a[0] == '--copier':
        if len(a) < 3: sys.exit('✗ python3 scripts/objets.py --copier proj/i nom1 nom2')
        from PIL import Image; os.makedirs(a[1], exist_ok=True)
        for o in a[2:]:
            if o not in TOUS: sys.exit(f'✗ inconnu : {o}. Essaie : {", ".join(cherche([o])[:12]) or "python3 scripts/objets.py"}')
            Image.open(f'{D}/{o}.webp').save(f'{a[1]}/{o}.png'); print(f'✓ {a[1]}/{o}.png')
        return
    s = None
    if '--planche' in a:
        i = a.index('--planche')
        if i + 1 >= len(a): sys.exit('✗ --planche attend un nom de fichier')
        s = a[i + 1]; a = a[:i] + a[i + 2:]
    if not a:
        g = sum(not o.startswith('i-') for o in TOUS); print(f'{g} objets et {len(TOUS) - g} icônes. Métiers et idées :'); [print(f'- {m} : {len(liste(m))}') for m in METIERS]
        if s: planche(list(TOUS), s)
        return
    L = cherche(a)
    if not L: sys.exit('✗ rien trouvé. Essaie un mot plus simple, ou un métier : ' + ', '.join(METIERS))
    print('Objets :', ', '.join(o for o in L if not o.startswith('i-')) or '-'); print('Icônes :', ', '.join(o for o in L if o.startswith('i-')) or '-')
    if s: planche(L, s)
if __name__ == '__main__': main(sys.argv[1:])
