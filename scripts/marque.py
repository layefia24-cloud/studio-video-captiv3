#!/usr/bin/env python3
"""Fiche de marque : remplie une fois, lue par tous les moteurs (plus besoin de redonner couleurs, logo, voix…).

  python3 marque.py nouvelle <dossier> --nom "Ma marque" [--logo logo.png] [--handle @moncompte] [--couleurs "#E3262D,#111111"]
        → <dossier>/marque.json (couleurs tirées du logo si on ne les donne pas)
  python3 marque.py client <nom> [--racine clients] [--logo …] [--handle …] [--couleurs …]
        → clients/<nom>/marque.json + dossiers videos/, livraisons/, sources/ (freelance, agence)
  python3 marque.py voir marque.json
        → résumé et champs à compléter
  python3 marque.py appliquer marque.json config.json [--moteur engine|dyn]
        → met la marque dans le config (bloc brand pour engine.html, couleurs pour dyn.html)

Le moteur est deviné (un config avec "beats" est un config dyn.html). Les champs remplis à la main
dans le config gardent la priorité sur la marque, sauf les couleurs et le logo.
"""
import argparse, colorsys, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

MODELE = {
    "nom": "", "handle": "", "logo": "",
    "couleurs": {"primaire": "#E3262D", "accent": "#FFD400", "sombre": "#111111", "clair": "#F7F5F2"},
    "polices": {"texte": "Poppins", "titres": "Fraunces"},
    "voix": {"outil": "voicestudio", "nom": "captiv_femme_pub"},
    "style": {"moteur": "dyn", "palettes": ["neon", "terra"]},
    "sous_titres": "surligne",
    "mascotte": "",
    "cta": {"type": "commentaire", "mot": "", "recompense": ""},
    "formats": ["9:16", "4:5"],
    "plateformes": ["reels", "tiktok"],
    "langue": "fr",
    "ton": "conversationnel, on tutoie",
    "a_eviter": [],
    "musique": False,
    "marque_blanche": False,
}
AIDE = {
    "voix": 'voicestudio + nom (voix prête), tts + fichier (.pt gardé), ou {"outil": "moi"} (sa propre voix)',
    "style": 'moteur "dyn" (sans visage, mascotte) ou "engine" (face caméra) ; palettes du style dynamique en alternance',
    "cta": 'type commentaire (mot + recompense), whatsapp (numero) ou lien',
    "marque_blanche": "true pour un freelance : aucune mention de STUDIO CAPTIV dans ce qui est livré",
}
POLICES_KIT = {"Inter", "Poppins", "Fraunces", "Merriweather", "Lora", "Montserrat", "Instrument Serif", "JetBrains Mono", "Great Vibes"}


def hls(h):
    return colorsys.rgb_to_hls(*[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def hexa(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return '#%02X%02X%02X' % (round(r * 255), round(g * 255), round(b * 255))


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def contraste(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + .05) / (lb + .05)


def lisible(cands, fonds, mini=3.0):
    """couleur de la marque lisible sur tous les fonds de la palette : l'originale si elle l'est déjà,
    sinon la même teinte éclaircie ou foncée juste ce qu'il faut (contraste minimal le plus haut)"""
    score = lambda c: min(contraste(c, f) for f in fonds)
    for c in cands:
        if c and score(c) >= mini:
            return c
    best = None
    for j, c in enumerate([x for x in cands if x]):
        h, l0, s = hls(c)
        for i in range(10, 91, 2):
            v = hexa(h, i / 100, max(s, .55))
            k = (min(score(v), mini), -j, -abs(i / 100 - l0))
            if best is None or k > best[0]:
                best = (k, v)
    return best[1]


def rgba(h, a):
    return 'rgba(%d,%d,%d,%s)' % (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)


def creer(path, a):
    m = json.loads(json.dumps(MODELE))
    m['nom'] = a.nom or os.path.basename(os.path.dirname(os.path.abspath(path)))
    if a.handle:
        m['handle'] = a.handle if a.handle.startswith('@') else '@' + a.handle
    if a.logo:
        m['logo'] = a.logo
    if a.couleurs:
        cs = [c.strip().upper() for c in a.couleurs.split(',') if c.strip()]
        for k, c in zip(['primaire', 'accent', 'sombre', 'clair'], cs):
            m['couleurs'][k] = c
    elif a.logo and os.path.exists(a.logo):
        from palette import pick
        p, s = pick([a.logo])
        if p:
            m['couleurs']['primaire'] = p
            if s:
                m['couleurs']['accent'] = s
            print('Couleurs tirées du logo :', p, s or '')
        else:
            print('Aucune couleur nette dans le logo : demande ses couleurs (--couleurs).')
    if os.path.exists(path):
        sys.exit(f'{path} existe déjà : modifie-le, ou supprime-le si tu veux repartir de zéro.')
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    json.dump(m, open(path, 'w'), ensure_ascii=False, indent=2)
    print('Écrit :', path)
    voir(path)


def voir(path):
    m = json.load(open(path))
    c = m.get('couleurs', {})
    print(f"\n{m.get('nom') or '(sans nom)'} {m.get('handle', '')}")
    print('  couleurs :', ', '.join(f'{k} {v}' for k, v in c.items()))
    print('  polices  :', ', '.join(f'{k} {v}' for k, v in m.get('polices', {}).items()))
    v = m.get('voix', {})
    print('  voix     :', v.get('outil', '?'), v.get('nom') or v.get('fichier') or '')
    print('  style    :', json.dumps(m.get('style', {}), ensure_ascii=False), '| sous-titres', m.get('sous_titres'))
    print('  fin      :', json.dumps(m.get('cta', {}), ensure_ascii=False))
    print('  formats  :', ', '.join(m.get('formats', [])), '| plateformes', ', '.join(m.get('plateformes', [])))
    manque = [k for k in ('nom', 'handle', 'logo') if not m.get(k)]
    if m.get('cta', {}).get('type') == 'commentaire' and not m['cta'].get('mot'):
        manque.append('cta.mot (mot à commenter par défaut, ou à donner à chaque vidéo)')
    if m.get('logo') and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(path)), m['logo'])) and not os.path.exists(m['logo']):
        manque.append(f"logo introuvable ({m['logo']})")
    for k in ('texte', 'titres'):
        f = m.get('polices', {}).get(k)
        if f and f not in POLICES_KIT:
            manque.append(f'police {f} : à ajouter dans "fonts" du config (fichier .ttf/.woff2)')
    for k, t in AIDE.items():
        print(f'  ({k} : {t})')
    print('À compléter :', '; '.join(manque) if manque else 'rien ✓')


def appliquer(mpath, cpath, moteur=None):
    m = json.load(open(mpath))
    cfg = json.load(open(cpath))
    moteur = moteur or ('dyn' if 'beats' in cfg else 'engine')
    c = m.get('couleurs', {})
    P, A = c.get('primaire', '#E3262D'), c.get('accent') or c.get('primaire')
    logo = m.get('logo')
    if logo and not os.path.isabs(logo):
        # le logo est rangé à côté de marque.json ; le config, lui, lit ses chemins depuis son propre dossier
        logo = os.path.relpath(os.path.join(os.path.dirname(os.path.abspath(mpath)), logo),
                               os.path.dirname(os.path.abspath(cpath)))
    if moteur == 'engine':
        b = cfg.setdefault('brand', {})
        b.update({k: v for k, v in {
            'primary': P, 'accent': A, 'dark': c.get('sombre'), 'light': c.get('clair'),
            'logo': logo, 'handle': m.get('handle'), 'name': (m.get('nom') or '').upper()}.items() if v})
        pol = m.get('polices', {})
        if pol.get('texte') and pol['texte'] in POLICES_KIT:
            b.setdefault('font', pol['texte'])
        if pol.get('titres') and pol['titres'] in POLICES_KIT:
            b.setdefault('display', pol['titres'])
        if m.get('sous_titres'):
            cfg.setdefault('captions', {}).setdefault('style', m['sous_titres'])
    else:
        # dyn.html : on garde la palette (neon, terra… en alternance) et on y met la couleur de la marque,
        # rendue assez lisible sur le fond de cette palette
        pal = cfg.get('palette') or (m.get('style', {}).get('palettes') or ['neon'])[0]
        cfg['palette'] = pal
        fonds = {'neon': ['#07090A', '#0D1112'], 'terra': ['#F3EFE8', '#1D1D1F', '#FFFFFF'],
                 'captiv': ['#F7F5F2', '#111111', '#FFFFFF']}.get(pal, ['#111111'])
        acc = lisible([P, A], fonds)
        mk = {'acc': acc, 'accDim': rgba(acc, .16)}
        if pal == 'terra':
            mk['bgs'] = {'terra': P}
            mk['cardLine'] = rgba(P, .12)
        elif pal == 'captiv':
            mk['bgs'] = {'red': P}
        else:
            mk['cardLine'] = rgba(acc, .55)
        cfg['marque'] = mk
        if m.get('handle'):
            cfg.setdefault('handle', m['handle'])
    json.dump(cfg, open(cpath, 'w'), ensure_ascii=False, indent=0 if moteur == 'dyn' else 2)
    print(f'Marque « {m.get("nom")} » appliquée à {cpath} (moteur {moteur}).')


def client(a):
    d = os.path.join(a.racine, a.nom)
    for s in ('sources', 'videos', 'livraisons'):
        os.makedirs(os.path.join(d, s), exist_ok=True)
    creer(os.path.join(d, 'marque.json'), a)
    h = os.path.join(d, 'historique.md')
    if not os.path.exists(h):
        open(h, 'w').write(f'# {a.nom}\n\nUne ligne par vidéo livrée : date, sujet, version, retours du client, ce qui a marché.\n\n')
    print(f'Dossier client prêt : {d}/ (sources/, videos/, livraisons/, historique.md)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    for n in ('nouvelle', 'client'):
        q = sp.add_parser(n)
        q.add_argument('dossier' if n == 'nouvelle' else 'nom')
        if n == 'nouvelle':
            q.add_argument('--nom')
        else:
            q.add_argument('--racine', default='clients')
        q.add_argument('--logo'); q.add_argument('--handle'); q.add_argument('--couleurs')
    q = sp.add_parser('voir'); q.add_argument('marque')
    q = sp.add_parser('appliquer'); q.add_argument('marque'); q.add_argument('config'); q.add_argument('--moteur', choices=['engine', 'dyn'])
    a = ap.parse_args()
    if a.cmd == 'nouvelle':
        creer(os.path.join(a.dossier, 'marque.json'), a)
    elif a.cmd == 'client':
        client(a)
    elif a.cmd == 'voir':
        voir(a.marque)
    else:
        appliquer(a.marque, a.config, a.moteur)
