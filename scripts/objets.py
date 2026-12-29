"""Les illustrations déjà dans le kit (vrais objets détourés, qualité photo) : trouver, regarder, copier. Rien à chercher sur internet.

  python3 scripts/objets.py                               # la liste des métiers et des idées
  python3 scripts/objets.py restaurant livraison          # ce qui va avec ces mots (métier, idée ou objet)
  python3 scripts/objets.py beaute --planche work/p.jpg   # une image avec tout, pour choisir en regardant
  python3 scripts/objets.py --copier proj/i caddie camion   # copie en PNG transparent, pour n'importe quel style de vidéo

Fond transparent, 760 à 900 px. Aucun emoji ni autocollant. Personnages (63 positions) : python3 scripts/objets.py personnage ; animés avec la scène `bonhomme`.
Dans la famille « Affiche vivante » : O('caddie'), O('camion'). Droits : scripts/objets/LICENCES.txt
"""
import json, os, re, sys, unicodedata
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'objets')
TOUS = json.load(open(os.path.join(D, 'tailles.json')))
METIERS = {
 'e-commerce': 'vente en ligne ecommerce boutique produit commande livraison | caddie colis cadeau etiquette carte telephone boutique ordi-portable sac bulle graphique fenetre camion fourgon scooter recu repere ticket fcfa carton boite-carton sac-main panneau-solde pourcent valide',
 'boutique': 'magasin commerce physique commercant marche vendeur | boutique sac etiquette caisse etagere panier ardoise miroir calculatrice cadeau diable recu banque panneau-solde panneau-ouvert ticket pourcent fcfa carton balance-medicale etagere-bois liasse mannequin-couture panneau-bois',
 'logiciel': 'application app saas site web digital numerique code developpeur informatique ia intelligence artificielle automatisation outil | ordi-portable fenetre code tablette telephone engrenage fusee carte-mere cadenas cle graphique cloche robot puzzle lien wifi reglages eclair etincelles baguette-magique disquette batterie bouclier clavier clavier-souris cle-usb cable-usb manette imprimante ordi-ancien',
 'produit digital': 'formation ebook livre pdf cours en ligne coach coaching infoproduit education ecole apprendre guide | ebook lecture ordi-portable tablette encyclopedies carnet pupitre ecran-projection dossier trophee ampoule bloc livre-ouvert toque-diplome diplome cahier crayon-bois stylo agenda-cuir play encrier classeur disquette cle-usb',
 'freelance': 'service services prestation prestataire agence consultant client contrat devis bureau entreprise independant secretariat | contrat ordi-portable bureau dossier calculatrice carnet bulle horloge fauteuil valise bloc mallette calendrier agenda-cuir stylo recu classeur pile-papiers carte-identite immeuble cravate chaise-bureau bureau-moderne imprimante caisson corbeille equipe',
 'argent': 'prix paiement finance banque epargne budget cout gratuit cher revenu vente gagner perdre risque | billets pieces carte coffre calculatrice graphique etiquette sac sac-argent liasse fcfa piece-or coffre-tresor banque diamant recu courbe-hausse courbe-baisse barres couronne pourcent',
 'contenu': 'video createur youtube tiktok instagram reseaux sociaux montage photo photographe audio podcast marketing publicite design graphiste | camera-film appareil-photo megaphone lecture magneto telephone poste mur-photos cadre-photo bombes-peinture tele clap micro-studio casque-audio play palette-peinture pinceau-peinture aimant flamme mannequin-bois',
 'message': 'whatsapp communaute abonne commentaire contact email client avis relation support telephone appel | bulle enveloppe telephone telephone-fixe cloche coeur megaphone fleche bulle-pensee boite-mail personne equipe fleche-bas fleche-droite question exclamation',
 'livraison': 'transport voyage logistique colis expedition import export taxi chauffeur tourisme | colis caisse caisse-bois diable valise boussole pneu voiture-bachee camion fourgon scooter voiture taxi bus velo avion cargo pirogue sac-voyage carton boite-carton palette-bois repere roue scooter-electrique',
 'restaurant': 'cuisine traiteur nourriture alimentation repas manger boulangerie patisserie fast-food boisson epicerie marche fruit legume | marmite poele cuisiniere planche-cuisine gateau gateau-fraises croissant bouilloire chariot-cafe panier bol-bois thermos micro-ondes pomme avocat citron citron-vert kiwi grenade-fruit gingembre oignon patate-douce panier-couvercle burger pizza frites riz cuisse-poulet poisson pain brioche donut-rose cupcake cookie glace jus miel piment mais ananas banane plantain papaye mangue pasteque orange poire figue melon goyave fraise coco mure tomate carottes ail potiron oeufs oeuf-casse sucette theiere mug gourde bouteille bouteille-eau bocal cocotte cuiseur-riz moulin-cafe bouilloire-moderne plat-bois cuillere-bois refrigerateur bouteilles-gaz tabouret-bar panneau-ouvert poivron tranche-melon verre',
 'beaute': 'cosmetique soin peau maquillage parfum coiffure coiffeur barbier salon ongles cheveux esthetique | flacon pot rouge miroir fauteuil-coiffeur vase parfum parfum-luxe rouge-levres vernis creme miroir-main seche-cheveux coupe-ongles peigne ciseaux savon goutte bague tournesol',
 'mode': 'vetement habit couture couturier tailleur chaussure bijou accessoire tissu sac | tshirt sac lunettes montre montre-connectee chapeau miroir valise bottes sac-main tshirt-blanc pantalon echarpe cravate casquette baskets-femme basket-rouge basket-enfant sandales claquettes lunettes-soleil bague montre-digitale montre-gousset machine-coudre bobine-fil ciseaux mannequin-couture sac-voyage couronne diamant',
 'artisan': 'btp chantier construction bricolage reparation mecanicien plombier electricien menuisier peintre garage outil travaux | marteau perceuse tournevis pince cle-molette scie truelle boite-outils ciment echelle escabeau metre gants bombes-peinture pneu groupe-electrogene ampoule-led engrenage casque-chantier briques cone pinceau-peinture coffre-outils cable-usb corde moteur extincteur panneau-solaire roue machine-coudre palette-bois usine maison',
 'maison': 'immobilier decoration meuble interieur location logement menage nettoyage electromenager hotel | canape-clair canape-noir fauteuil chaise-verte table-basse buffet suspension lampe vase vase-dore cadre-dore coussins coussins-motifs miroir plante plante-verte succulente climatiseur ventilateur cuisiniere micro-ondes balai bidon cle maison-moderne immeuble porte lit canape-blanc canape-bleu canape-bois fauteuil-cuir fauteuil-gris fauteuil-moderne chaise-bois chaise-pliante transat lampe-chevet lampe-bureau commode etagere-bois coussin baignoire refrigerateur machine-laver fer-repasser ventilateur-table eponge seau savon chariot-menage sol-mouille cactus plante-interieur vase-orange bouteilles-gaz banc prise',
 'agriculture': 'jardin plante ferme elevage champ agricole nature fleuriste ecologie | arrosoir plante plante-verte succulente gants bottes truelle bidon panier fourche tournesol mais tomate carottes potiron ananas plantain mangue oeufs goutte nuage recyclage panneau-solaire seau-bois',
 'sante': 'medical medecin pharmacie clinique bien-etre dentiste | trousse-secours microscope stethoscope pilules seringue pansement ambulance hopital fauteuil-roulant balance-medicale echographe goutte',
 'sport': 'fitness gym football salle competition | ballon trophee ballon-foot ballon-basket balle-tennis balle-golf gants-boxe haltere skateboard velo gourde medaille-or medaille-argent medaille-bronze',
 'evenement': 'fete mariage anniversaire animation decoration cadeau musique | cadeau gateau gateau-fraises ukulele ballon canard cadeaux ballon-fete etincelles ticket cupcake',
 'reussite': 'succes objectif croissance gagner victoire premier meilleur but progres | trophee cible fusee graphique etoile escabeau fleche medaille-or medaille-argent medaille-bronze couronne cible-fleche courbe-hausse barres fleche-haut toque-diplome diamant flamme etincelles play',
 'temps': 'rapide vite urgence attente retard minute jour delai derniere chance | horloge reveil sablier montre ordi montre-gousset montre-digitale calendrier agenda-cuir eclair',
 'probleme': 'erreur danger piege attention arnaque stop echec peur stress question difficile | piege poubelle bouee camera-surveillance loupe attention interdit croix refuse question exclamation stop courbe-baisse batterie corbeille cone sol-mouille extincteur parapluie bouclier',
 'idee': 'solution conseil astuce secret decouverte reflechir creatif innovation | ampoule ampoule-led loupe cle boussole jumelles lampe bulle-pensee etincelles baguette-magique puzzle livre-ouvert robot eclair lampe-bureau saturne',
 'confiance': 'securite preuve garantie protection avis satisfait valide accord | cadenas coffre coeur contrat bouee bouclier valide coche porte medaille-or equipe',
 'enfant': 'bebe jouet jeu creche garderie cadeau | peluche train-jouet basket-enfant canard skateboard ballon-foot manette robot cadeaux sucette ballon-fete',
 'personnage': 'homme femme personne bonhomme client vendeur geste pose position silhouette costume | homme-repos homme-pense homme-inquiet homme-bras-croises homme-hausse homme-bravo homme-saute homme-montre homme-presente homme-idee homme-pouce homme-salue homme-stop homme-annonce homme-telephone homme-appel homme-filme homme-micro homme-touche-ecran homme-panneau homme-pancarte homme-explique homme-jumelles homme-loupe homme-marche homme-court homme-monte homme-porte homme-porte-devant homme-livre homme-pousse homme-tire homme-mallette homme-sacs homme-billets homme-parapluie homme-ordi homme-bureau homme-reflechit-assis homme-decourage homme-tend femme-repos femme-pense femme-bras-croises femme-hausse femme-montre femme-presente femme-idee femme-pouce femme-salue femme-telephone femme-appel femme-sacs femme-ordi femme-panneau femme-micro femme-marche femme-tend femme-bravo femme-annonce femme-filme femme-livre femme-inquiet',
}
SYN = {'camera': 'film video', 'colis': 'carton paquet', 'poste': 'radio musique', 'magneto': 'cassette musique', 'ordi': 'ordinateur ancien', 'ordi-portable': 'ordinateur pc laptop', 'fenetre': 'site page web navigateur', 'carte': 'bancaire bleue visa', 'diable': 'chariot', 'rouge': 'levres', 'pot': 'creme', 'flacon': 'serum huile parfum', 'graphique': 'courbe hausse statistiques', 'lecture': 'play', 'etiquette': 'promo promotion solde reduction', 'telephone': 'smartphone portable mobile', 'bulle': 'message discussion', 'caddie': 'panier achat', 'suspension': 'lampe lumiere', 'canape-clair': 'salon', 'canape-noir': 'salon', 'recu': 'facture ticket caisse', 'fcfa': 'piece argent cfa', 'liasse': 'billets argent', 'courbe-hausse': 'graphique croissance statistiques', 'courbe-baisse': 'graphique chute perte', 'barres': 'graphique statistiques', 'valide': 'coche oui ok', 'coche': 'valide oui ok', 'croix': 'non faux refuse', 'flamme': 'feu tendance', 'play': 'lecture video', 'repere': 'gps adresse lieu localisation', 'terre': 'monde globe planete', 'toque-diplome': 'chapeau etudiant', 'cosmetiques': 'creme soin', 'houe': 'daba', 'cocotte': 'marmite', 'tshirt-blanc': 'maillot', 'equipe': 'personnes groupe abonnes', 'personne': 'client profil abonne', 'panneau-solde': 'promo promotion reduction', 'pourcent': 'promo reduction remise solde', 'canape-blanc': 'salon', 'canape-bleu': 'salon', 'canape-bois': 'salon', 'pirogue': 'bateau', 'cargo': 'bateau navire conteneur import', 'eclair': 'rapide energie electricite', 'carton': 'colis paquet', 'boite-carton': 'colis paquet', 'micro-studio': 'microphone podcast', 'cible-fleche': 'objectif'}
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
    return list(dict.fromkeys(a + b))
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
        print(f'{len(TOUS)} illustrations. Métiers et idées :'); [print(f'- {m} : {len(liste(m))}') for m in METIERS]
        if s: planche(list(TOUS), s)
        return
    L = cherche(a)
    if not L: sys.exit('✗ rien trouvé. Essaie un mot plus simple, ou un métier : ' + ', '.join(METIERS))
    print('Illustrations :', ', '.join(L))
    if s: planche(L, s)
if __name__ == '__main__': main(sys.argv[1:])
