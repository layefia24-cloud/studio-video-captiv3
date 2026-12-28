#!/usr/bin/env python3
"""Catalogue produits → une vidéo par produit (e-commerce, sans visage, avec ton personnage si tu en as un), en lot.

  1) python3 catalogue.py preparer produits.csv --marque marque.json [--out catalogue]
     → catalogue/<produit>/voix.txt (script de départ à relire), produit.json, build.py ;
       catalogue/proj/ (photos des produits, mascotte/ si tu as ton personnage). Relis et améliore chaque voix.txt (hook,
       avantages concrets) avant de fabriquer : garde une phrase par rôle (voir produit.json → roles).
  2) python3 catalogue.py fabriquer catalogue [--voix captiv_femme_pub] [--seulement slug1,slug2]
     → pour chaque produit : voix (VoiceStudio), contrôle des cris (voix_cri.py, calme.sh), mots minutés,
       alignement sur le texte, montage, son, rendu, qa.py, planches de revue → catalogue/proj/<produit>.mp4
       (VoiceStudio doit tourner : bash outils/voicestudio/demarrer.sh)

Colonnes du CSV (séparateur , ou ;) :
  nom, prix, photo                       obligatoires (photo : chemin, plusieurs séparés par |)
  avantages                              « avantage 1 | avantage 2 | avantage 3 » (courts, concrets, vrais)
  probleme                               la phrase du hook, telle que la cliente la dirait (« Ta peau tire après la douche ? »)
  ancien_prix                            seulement pour une vraie réduction, en cours
  livraison                              « Livraison en 24 h à Dakar »
  mot, numero                            mot à écrire sur WhatsApp (ou à commenter) et numéro affiché
  mot_voix                               (facultatif) comment dire le mot, ex. « karité » pour KARITE
  appel                                  whatsapp (par défaut) ou commentaire
Honnêteté : les avantages viennent de l'étiquette ou du client, l'ancien prix est réel, pas de faux avis.
"""
import argparse, csv, json, os, re, shutil, subprocess, sys, unicodedata
K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, K)

U = 'zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf'.split()
D = {2: 'vingt', 3: 'trente', 4: 'quarante', 5: 'cinquante', 6: 'soixante'}


def lettres(n):
    """nombre entier en lettres (orthographe de 1990, avec traits d'union), pour la voix"""
    n = int(n)
    if n < 20:
        return U[n]
    if n < 100:
        d, u = divmod(n, 10)
        if d in (7, 9):
            return (D[6] if d == 7 else 'quatre-vingt') + '-' + U[10 + u]
        if d == 8:
            return 'quatre-vingts' if u == 0 else 'quatre-vingt-' + U[u]
        return D[d] + ('' if u == 0 else '-et-un' if u == 1 else '-' + U[u])
    if n < 1000:
        c, r = divmod(n, 100)
        t = ('cent' if c == 1 else U[c] + '-cent' + ('s' if r == 0 else ''))
        return t + ('' if r == 0 else '-' + lettres(r))
    for base, mot in ((10 ** 9, 'milliard'), (10 ** 6, 'million'), (1000, 'mille')):
        if n >= base:
            q, r = divmod(n, base)
            if mot == 'mille':
                t = 'mille' if q == 1 else lettres(q).replace('cents', 'cent') + '-mille'
            else:
                t = lettres(q) + '-' + mot + ('s' if q > 1 else '')
            return t + ('' if r == 0 else '-' + lettres(r))


def prix_txt(p):
    """'6500' → '6 500 FCFA' (écran) et 'six-mille-cinq-cents francs CFA' (voix)"""
    v = int(re.sub(r'\D', '', str(p)) or 0)
    return f'{v:,}'.replace(',', ' ') + ' FCFA', lettres(v).replace('-', ' ').replace(' et ', ' et ') + ' francs CFA'


UNITES = {'g': 'grammes', 'kg': 'kilos', 'ml': 'millilitres', 'l': 'litres', 'cl': 'centilitres', 'h': 'heures',
          'min': 'minutes', 'km': 'kilomètres', 'cm': 'centimètres', '%': 'pour cent', 'j': 'jours'}


def pour_voix(s):
    """la voix lit mieux les nombres en lettres : « 250 g » → « deux cent cinquante grammes »"""
    def rep(m):
        n = int(m.group(1).replace(' ', '').replace('\u202f', ''))
        u = m.group(2)
        mot = lettres(n).replace('-', ' ')
        if u:
            un = UNITES.get(u.lower(), u)
            return mot + ' ' + (un[:-1] if n == 1 and un.endswith('s') else un)
        return mot
    return re.sub(r'(\d[\d \u202f]*\d|\d)\s?(kg|ml|cl|min|km|cm|g|l|h|j|%)?(?![\w])', rep, s)


def slug(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '_', s).strip('_')[:40]


def lignes(s, n=20):
    out, cur = [], ''
    for m in s.split():
        if cur and len(cur) + 1 + len(m) > n:
            out.append(cur); cur = m
        else:
            cur = (cur + ' ' + m).strip()
    return out + ([cur] if cur else [])


def preparer(a):
    marque = json.load(open(a.marque)) if a.marque else {}
    txt = open(a.csv, encoding='utf-8-sig').read()
    dial = csv.Sniffer().sniff(txt.splitlines()[0], delimiters=',;')
    rows = list(csv.DictReader(txt.splitlines(), dialect=dial))
    proj = os.path.join(a.out, 'proj')
    os.makedirs(os.path.join(proj, 'produits'), exist_ok=True)
    masc = marque.get('mascotte') or ''                    # dossier de poses fait avec mascotte.py ; vide = pas de personnage
    if masc and not os.path.isabs(masc) and a.marque and not os.path.isdir(masc):
        masc = os.path.join(os.path.dirname(os.path.abspath(a.marque)), masc)
    if masc and os.path.isdir(masc) and not os.path.isdir(os.path.join(proj, 'mascotte')):
        shutil.copytree(masc, os.path.join(proj, 'mascotte'))
    pals = (marque.get('style') or {}).get('palettes') or ['neon', 'terra']
    for i, r in enumerate(rows):
        r = {k.strip().lower(): (v or '').strip() for k, v in r.items() if k}
        if not r.get('nom') or not r.get('prix') or not r.get('photo'):
            print(f'✗ ligne {i + 2} : il manque nom, prix ou photo'); continue
        s = slug(r['nom'])
        d = os.path.join(a.out, s); os.makedirs(d, exist_ok=True)
        photos = []
        for j, p in enumerate([x.strip() for x in r['photo'].split('|') if x.strip()]):
            src = p if os.path.isabs(p) else os.path.join(os.path.dirname(os.path.abspath(a.csv)), p)
            if not os.path.exists(src):
                print(f'✗ {r["nom"]} : photo introuvable ({p})'); continue
            dst = f'produits/{s}_{j}{os.path.splitext(src)[1].lower()}'
            shutil.copy(src, os.path.join(proj, dst)); photos.append(dst)
        avs = [x.strip().rstrip('.') for x in r.get('avantages', '').split('|') if x.strip()][:3]
        mot = (r.get('mot') or s.split('_')[0]).strip()
        appel = (r.get('appel') or 'whatsapp').lower()
        # forme prononcée du mot : colonne mot_voix, sinon le mot accentué trouvé dans le nom ou les avantages
        nu = lambda x: unicodedata.normalize('NFD', x).encode('ascii', 'ignore').decode().lower()
        mv = (r.get('mot_voix') or '').strip()
        if not mv:
            for w in re.findall(r"[\w'-]+", r['nom'] + ' ' + ' '.join(avs)):
                if nu(w) == nu(mot) and w.lower() != mot.lower():
                    mv = w.lower(); break
        mv = mv or mot.lower()
        pe, pv = prix_txt(r['prix'])
        roles, phr = [], []
        if r.get('probleme'):
            phr.append(pour_voix(r['probleme'].rstrip()) + ('' if r['probleme'].rstrip()[-1:] in '?!.' else '.')); roles.append('hook')
        phr.append(f"Voici {pour_voix(r['nom'])}."); roles.append('produit')
        for av in avs:
            phr.append(pour_voix(av[0].upper() + av[1:]) + '.'); roles.append('avantage')
        if r.get('ancien_prix'):
            _, av_ = prix_txt(r['ancien_prix'])
            phr.append(f'Au lieu de {av_}, il est à {pv}.')
        else:
            phr.append(f'Il est à {pv}.')
        roles.append('prix')
        if r.get('livraison'):
            phr.append(pour_voix(r['livraison'].rstrip('.')) + '.'); roles.append('livraison')
        if appel.startswith('comment'):
            phr.append(f'Commente {mv} pour recevoir le lien tout de suite.')
        else:
            phr.append(f'Écris {mv} sur WhatsApp pour commander.')
        roles.append('appel')
        if not os.path.exists(os.path.join(d, 'voix.txt')):
            open(os.path.join(d, 'voix.txt'), 'w').write('\n'.join(phr) + '\n')
        info = dict(nom=r['nom'], prix=pe, ancien_prix=prix_txt(r['ancien_prix'])[0] if r.get('ancien_prix') else '',
                    photos=photos, avantages=avs, probleme=r.get('probleme', ''), livraison=r.get('livraison', ''),
                    mot=mot.upper(), mot_voix=mv, numero=r.get('numero', ''), appel=appel, roles=roles, palette=pals[i % len(pals)],
                    marque=os.path.abspath(a.marque) if a.marque else '')
        json.dump(info, open(os.path.join(d, 'produit.json'), 'w'), ensure_ascii=False, indent=1)
        open(os.path.join(d, 'build.py'), 'w').write(
            f"import sys; sys.path.insert(0, {K!r})\nfrom catalogue import construire\nconstruire(__file__)\n")
        print(f'✓ {s}/ : {len(phr)} phrases, {len(photos)} photo(s), palette {info["palette"]}')
    print(f'\nRelis chaque {a.out}/<produit>/voix.txt (une phrase par rôle), puis : python3 {__file__} fabriquer {a.out}')


def construire(build_path):
    """appelé par build.py : écrit proj/<produit>.json (moteur dyn.html) et les bruitages"""
    from dyn_lib import mots, T, B, ecrire, bruitages, photo, big, pill, lst, chat, stamp
    d = os.path.dirname(os.path.abspath(build_path)); s = os.path.basename(d)
    P = json.load(open(os.path.join(d, 'produit.json')))
    W = mots(os.path.join(d, 'work', 'words.json'))
    # le mot de l'appel en majuscules, seulement dans la dernière phrase (pas dans le nom du produit)
    nu = lambda x: unicodedata.normalize('NFD', x).encode('ascii', 'ignore').decode().lower().strip('.,!?;:«» ')
    for k in range(len(W) - 1, -1, -1):
        if nu(W[k][0]) == nu(P['mot']):
            W[k][0] = P['mot'] + W[k][0][len(W[k][0].rstrip('.,!?;:')):]; break
    t = T(W)
    # début de chaque phrase (ponctuation finale dans les mots alignés sur voix.txt)
    starts, nouvelle = [], True
    for w in W:
        if nouvelle:
            starts.append(w[1])
        nouvelle = bool(re.search(r'[.!?…]["»]?$', w[0]))
    roles = P['roles']
    if len(starts) != len(roles):
        print(f'⚠ {s} : {len(starts)} phrases dites pour {len(roles)} rôles : garde une phrase par rôle dans voix.txt')
        roles = (roles + ['avantage'] * 9)[:len(starts)]
        roles[-1] = 'appel'
    ph = P['photos'] or ['']
    img = lambda k: ph[k % len(ph)]
    poses = ['pensive', 'bras_croises', 'mains', 'pouce', 'serieuse']
    bgs = ['dark', 'panel', 'black'] if P['palette'] == 'neon' else ['cream', 'char', 'terra']
    b, av_items, av_beat = [], [], None
    for i, (r, st) in enumerate(zip(roles, starts)):
        bg = bgs[i % len(bgs)]; po = poses[i % len(poses)]; t0 = max(0, st - .1)
        if r == 'hook':
            L = lignes(P['probleme'] or P['nom'], 18)[:3]
            b.append(B(t0, bg, 'pensive', [photo(img(0), y=.2, w=.4, rot=-.05)] +
                       [big(l, y=.38 + k * .055, size=6.4, box=(k == 0)) for k, l in enumerate(L)]))
        elif r == 'produit':
            b.append(B(t0, bg, po, [photo(img(0), y=.24, w=.56), big(P['nom'], y=.47, size=7.5, box=True, at=st + .3)], flash=True))
        elif r == 'avantage':
            k = len(av_items)
            av_items.append(dict(t=P['avantages'][k] if k < len(P['avantages']) else '', at=round(st, 2), done=round(st + .6, 2)))
            if av_beat is None:
                av_beat = B(t0, bg, po, [photo(img(1), y=.17, w=.3, rot=.05), lst(av_items, y=.36, rh=9, w=.86)])
                b.append(av_beat)
        elif r == 'prix':
            w_ = [photo(img(2), y=.17, w=.34, rot=-.04)]
            if P['ancien_prix']:
                w_.append(dict(k='price', label='Avant', price=P['ancien_prix'], y=.36, strike=.6))
                w_.append(big(P['prix'], y=.48, size=10, col='acc', box=True, at=st + 1.0))
            else:
                w_.append(dict(k='price', label=P['nom'], price=P['prix'], y=.38, strike=999))
            b.append(B(t0, bg, 'pouce', w_, flash=True))
        elif r == 'livraison':
            L = lignes(P['livraison'], 20)[:2]
            b.append(B(t0, bg, po, [big('🚚', y=.2, size=16)] + [big(l, y=.36 + k * .06, size=6.4) for k, l in enumerate(L)]))
        elif r == 'appel':
            if P['appel'].startswith('comment'):
                w_ = [dict(k='comment', word=P['mot'], y=.27, type=.3)]
            else:
                w_ = [chat([dict(**{'from': 'me'}, text=P['mot'], at=round(st + .5, 2))], y=.22, h=26, title='WhatsApp')]
            b.append(B(t0, bg, 'pouce', w_))
            tf = round(t.last() + .2, 2)
            fin_w = [photo(img(0), y=.17, w=.36), big(P['mot'], y=.36, size=15, col='acc', box=True)]
            if P['numero'] and not P['appel'].startswith('comment'):
                fin_w.append(pill('WhatsApp ' + P['numero'], y=.48, size=4.4))
            b.append(B(tf, 'black' if P['palette'] == 'neon' else 'char', 'pouce', fin_w, flash=True))
    fin = round(max(t.last() + 3.4, (b[-1]['t'] if b else 0) + 3.2), 2)  # fin ≥ 3 s
    proj = os.path.join(os.path.dirname(d), 'proj')
    cles = [(P['mot'], -1)] if P['mot'].lower() in [w[0].lower().strip('.,!?') for w in W] else []
    cfg = ecrire(os.path.join(proj, f'{s}.json'), P['palette'], W, b, fin=fin, cles=cles)
    if P.get('marque'):
        from marque import appliquer
        appliquer(P['marque'], os.path.join(proj, f'{s}.json'), 'dyn')
        cfg = json.load(open(os.path.join(proj, f'{s}.json')))
    if P['palette'] != 'neon':
        # sous-titres hors de la zone du titre TikTok/Reels : entre le contenu et la mascotte
        cfg.setdefault('marque', {})['capY'] = .555
        json.dump(cfg, open(os.path.join(proj, f'{s}.json'), 'w'), ensure_ascii=False, indent=1)
    bruitages(cfg, os.path.join(proj, f'{s}_sfx.json'))
    print(f'{s} : {len(W)} mots, {cfg["duration"]} s, {len(b)} scènes')


def fabriquer(a):
    cat = os.path.abspath(a.catalogue)
    seul = set(x.strip() for x in a.seulement.split(',')) if a.seulement else None
    prods = sorted(p for p in os.listdir(cat) if os.path.exists(os.path.join(cat, p, 'produit.json')) and (not seul or p in seul))
    for p in prods:
        d = os.path.join(cat, p); wav = os.path.join(d, 'voix_finale.wav')
        print(f'\n▸ {p}')
        if not os.path.exists(wav):
            r = subprocess.run([sys.executable, os.path.join(K, 'voix_studio.py'), os.path.join(d, 'voix.txt'),
                                '--voix-prete', a.voix, '--sortie', wav], capture_output=True, text=True)
            if r.returncode or not os.path.exists(wav):
                print(r.stdout[-400:], r.stderr[-400:]); print('✗ voix non faite (VoiceStudio tourne-t-il ?)'); continue
            if subprocess.run([sys.executable, os.path.join(K, 'voix_cri.py'), wav], capture_output=True).returncode:
                print('  zones criées : calme.sh'); subprocess.run(['bash', os.path.join(K, 'calme.sh'), wav], capture_output=True)
        if not os.path.exists(os.path.join(d, 'work', 'words.json')):
            subprocess.run([sys.executable, os.path.join(K, 'prepare.py'), wav, '--audio-only', '--words', '--out',
                            os.path.join(d, 'work')], capture_output=True, check=True)
        subprocess.run([sys.executable, os.path.join(K, 'aligne.py'), d], capture_output=True)
        r = subprocess.run(['bash', os.path.join(K, 'dyn_rendu.sh'), cat, p], capture_output=True, text=True)
        print('  ' + '\n  '.join(l for l in r.stdout.splitlines() if l.strip()))
        print(f'  → {cat}/proj/{p}.mp4' if os.path.exists(os.path.join(cat, 'proj', p + '.mp4')) else '  ✗ rendu raté : ' + r.stderr[-400:])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('preparer'); q.add_argument('csv'); q.add_argument('--marque'); q.add_argument('--out', default='catalogue')
    q = sp.add_parser('fabriquer'); q.add_argument('catalogue'); q.add_argument('--voix', default='captiv_femme_pub')
    q.add_argument('--seulement')
    a = ap.parse_args()
    preparer(a) if a.cmd == 'preparer' else fabriquer(a)
