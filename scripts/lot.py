#!/usr/bin/env python3
"""Le lot de la semaine : 5 sujets (ou plus) → 5 dossiers prêts à remplir, un planning, les légendes, l'état, la livraison.

  python3 lot.py nouveau sujets.txt --debut 2026-12-15 [--jours lun,mer,ven] [--heure 19:00] [--marque marque.json] [--out lot]
       sujets.txt : un sujet par ligne, « sujet | MOT à commenter | ce qu'on reçoit | style | hook | texte écran | phrase d'après »
       (seul le sujet est obligatoire ; --heure 12:30,19:00 = deux vidéos par jour ;
       style = dyn (sans visage, mascotte), face (face caméra), catalogue, tutoriel ; dyn par défaut).
       Ligne « # … » = commentaire. Jours possibles : lun mar mer jeu ven sam dim (un jour par sujet, dans l'ordre).
       → lot/<NN>_<sujet>/brief.md (sujet, date, mot, récompense, étapes) et legende.txt (à remplir),
         lot/planning.md (tableau) et lot/planning.ics (à importer dans Google Agenda : rappel 1 h avant).
  python3 lot.py etat lot
       → pour chaque vidéo : script, voix, vidéo, légende, livrée ✓/· et la prochaine chose à faire.
  python3 lot.py legendes lot
       → contrôle des légendes (mot à commenter présent, 3 à 5 hashtags, pas trop longue) et fichier lot/legendes.md
         (toutes les légendes, dans l'ordre du planning, à copier-coller).
  python3 lot.py livrer lot [--marque marque.json] [--validation [NUMERO]]
       → livrer.py pour chaque vidéo finie et pas encore livrée (formats de la marque, .srt, couverture, légende).

Où mettre la vidéo finale : lot/proj/<NN>_<sujet>.mp4 (c'est là que dyn_rendu.sh la met : bash dyn_rendu.sh lot <NN>_<sujet>)
ou lot/<NN>_<sujet>/finale.mp4 (face caméra, tutoriel…). Une vidéo n'est « finie » qu'après sa revue complète.
"""
import argparse, datetime, glob, json, os, re, subprocess, sys, unicodedata
K = os.path.dirname(os.path.abspath(__file__))
JOURS = ['lun', 'mar', 'mer', 'jeu', 'ven', 'sam', 'dim']
NOMS_J = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
ETAPES = {
    'dyn': ['script dans voix.txt (une idée par phrase, hook 2 s, fin « commente MOT »)', 'voix : voix_studio.py voix.txt --voix-prete captiv_femme_pub --sortie voix_finale.wav, puis voix_cri.py',
            'mots minutés : prepare.py voix_finale.wav --audio-only --words --out work, puis aligne.py', 'build.py (modèle : references/exemple-dynamique.py)',
            'rendu : bash dyn_rendu.sh <lot> <dossier>', 'revue complète (planches 4 images/s + images en grand)'],
    'face': ['script ou plan de tournage', 'tournage', 'montage (chaîne face caméra du SKILL.md)', 'revue complète'],
    'catalogue': ['ligne du produit dans produits.csv', 'catalogue.py preparer puis fabriquer', 'revue complète'],
    'tutoriel': ['enregistrement de l\'écran', 'etapes.txt', 'tutoriel.py', 'revue complète'],
}


def slug(t):
    t = unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '_', t).strip('_')[:40]


def ics_date(d, h):
    return d.strftime('%Y%m%d') + 'T' + h.replace(':', '') + '00'


def nouveau(a):
    lignes = [l.strip() for l in open(a.sujets, encoding='utf-8') if l.strip() and not l.strip().startswith('#')]
    jours = [JOURS.index(j.strip()[:3].lower()) for j in a.jours.split(',')]
    d = datetime.date.fromisoformat(a.debut)
    m = json.load(open(a.marque)) if a.marque else {}
    cta = m.get('cta', {})
    out = os.path.abspath(a.out); os.makedirs(out, exist_ok=True)
    items, k = [], 0
    for i, l in enumerate(lignes):
        c = [x.strip() for x in l.split('|')] + [''] * 7
        sujet, mot, rec, style = c[0], c[1] or cta.get('mot', ''), c[2] or cta.get('recompense', ''), (c[3] or 'dyn').lower()
        hook, ecran, lockin = c[4], c[5], c[6]
        heures = a.heure.split(',')
        heure = heures[i % len(heures)]
        # prochaine date sur un des jours choisis (dans l'ordre : lun, mer, ven, lun…) ; plusieurs heures = plusieurs vidéos le même jour
        while d.weekday() != jours[k % len(jours)]:
            d += datetime.timedelta(days=1)
        nom = f'{i + 1:02d}_{slug(sujet)}'
        dd = os.path.join(out, nom); os.makedirs(dd, exist_ok=True)
        cta_txt = (f'Écris {mot} sur WhatsApp pour commander.' if mot and style == 'catalogue' else f'Commente {mot} pour recevoir {rec or "la ressource"} tout de suite, si t\'es abonné.' if mot else
                   'Fin : à choisir (commente MOT, WhatsApp ou lien).')
        if not os.path.exists(os.path.join(dd, 'brief.md')):
            open(os.path.join(dd, 'brief.md'), 'w').write(
                f'# {sujet}\n\n- Publication : {NOMS_J[d.weekday()]} {d.strftime("%d/%m/%Y")} à {heure}\n- Style : {style}\n'
                + (f'- Hook (mot pour mot) : « {hook} »\n' if hook else '') + (f'- Texte à l\'écran : {ecran}\n' if ecran else '')
                + (f'- Juste après (3 à 10 s) : « {lockin} »\n' if lockin else '') +
                f'- Mot à commenter : {mot or "à choisir"}\n- Ce qu\'on reçoit : {rec or "à choisir"}\n- Fin : {cta_txt}\n\n## Étapes\n\n'
                + ''.join(f'- [ ] {e}\n' for e in ETAPES.get(style, ETAPES['dyn'])) +
                '- [ ] légende dans legende.txt (skill ig-caption)\n- [ ] livraison : python3 lot.py livrer <lot>\n')
        if not os.path.exists(os.path.join(dd, 'legende.txt')):
            open(os.path.join(dd, 'legende.txt'), 'w').write('')
        items.append(dict(nom=nom, sujet=sujet, date=d.isoformat(), heure=heure, mot=mot, recompense=rec, style=style, hook=hook, ecran=ecran))
        if (i + 1) % len(heures) == 0:
            d += datetime.timedelta(days=1); k += 1
    json.dump(dict(items=items, marque=os.path.abspath(a.marque) if a.marque else ''), open(os.path.join(out, 'lot.json'), 'w'),
              ensure_ascii=False, indent=1)
    md = ['# Planning', '', '| Jour | Heure | Sujet | Mot | Style | Dossier |', '|---|---|---|---|---|---|']
    ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//studio//lot//FR', 'CALSCALE:GREGORIAN']
    for it in items:
        dt = datetime.date.fromisoformat(it['date'])
        md.append(f"| {NOMS_J[dt.weekday()]} {dt.strftime('%d/%m')} | {it['heure']} | {it['sujet']} | {it['mot'] or '·'} | {it['style']} | `{it['nom']}/` |")
        fin = (datetime.datetime.combine(dt, datetime.time.fromisoformat(it['heure'])) + datetime.timedelta(minutes=15)).strftime('%H:%M')
        ics += ['BEGIN:VEVENT', f"UID:{it['nom']}-{it['date']}@lot", f"DTSTAMP:{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
                f"DTSTART:{ics_date(dt, it['heure'])}", f"DTEND:{ics_date(dt, fin)}",
                f"SUMMARY:Publier : {it['sujet'][:60]}", f"DESCRIPTION:Dossier {it['nom']} · mot {it['mot'] or '-'}",
                'BEGIN:VALARM', 'TRIGGER:-PT1H', 'ACTION:DISPLAY', 'DESCRIPTION:Publication dans 1 h', 'END:VALARM', 'END:VEVENT']
    ics.append('END:VCALENDAR')
    open(os.path.join(out, 'planning.md'), 'w').write('\n'.join(md) + '\n')
    open(os.path.join(out, 'planning.ics'), 'w').write('\r\n'.join(ics) + '\r\n')
    print('\n'.join(md[2:]))
    print(f'\n{len(items)} dossiers dans {out}/ ; planning.ics à importer dans l\'agenda.')


def video_de(lot, nom):
    for p in (os.path.join(lot, 'proj', f'{nom}.mp4'), os.path.join(lot, nom, 'finale.mp4')):
        if os.path.exists(p): return p
    return ''


def livree(lot, nom):
    return bool(glob.glob(os.path.join(lot, 'livraisons', f'{nom}_v*', '*.mp4')))


def etat(a):
    lot = os.path.abspath(a.lot); L = json.load(open(os.path.join(lot, 'lot.json')))
    ok = lambda b: '✓' if b else '·'
    print(f"{'vidéo':<34} {'date':<10} script voix vidéo légende livrée  à faire")
    for it in L['items']:
        dd = os.path.join(lot, it['nom'])
        s = any(os.path.exists(os.path.join(dd, f)) and os.path.getsize(os.path.join(dd, f)) > 20 for f in ('voix.txt', 'script.md'))
        v = os.path.exists(os.path.join(dd, 'voix_finale.wav')) or it['style'] != 'dyn'
        vid = video_de(lot, it['nom'])
        if vid: s = v = True  # vidéo finie : les étapes d'avant sont faites
        leg = os.path.exists(os.path.join(dd, 'legende.txt')) and os.path.getsize(os.path.join(dd, 'legende.txt')) > 20
        liv = livree(lot, it['nom'])
        faire = ('script' if not s else 'voix' if not v else 'montage + revue' if not vid else 'légende' if not leg
                 else 'livrer' if not liv else '—')
        print(f"{it['nom'][:34]:<34} {it['date'][5:]:<10} {ok(s):^6} {ok(v):^4} {ok(vid):^5} {ok(leg):^7} {ok(liv):^6}  {faire}")


def controle_legende(t, mot):
    pb = []
    if not t.strip(): return ['vide']
    if mot and mot.lower() not in t.lower(): pb.append(f'le mot {mot} n\'y est pas')
    n = len(re.findall(r'(?<!\w)#\w+', t))
    if not 3 <= n <= 5: pb.append(f'{n} hashtags (3 à 5)')
    if len(t) > 2200: pb.append(f'{len(t)} caractères (Instagram : 2 200 max)')
    premiere = t.strip().split('\n')[0]
    if len(premiere) > 125: pb.append('1re ligne trop longue (coupée par « … plus »)')
    return pb


def legendes(a):
    lot = os.path.abspath(a.lot); L = json.load(open(os.path.join(lot, 'lot.json')))
    md = ['# Légendes de la semaine', '']
    for it in L['items']:
        p = os.path.join(lot, it['nom'], 'legende.txt'); t = open(p).read() if os.path.exists(p) else ''
        pb = controle_legende(t, it['mot'])
        print(f"{'✓' if not pb else '✗'} {it['nom']}" + ('' if not pb else ' : ' + ', '.join(pb)))
        dt = datetime.date.fromisoformat(it['date'])
        md += [f"## {NOMS_J[dt.weekday()]} {dt.strftime('%d/%m')} · {it['sujet']}", '', t.strip() or '_(à écrire)_', '']
    open(os.path.join(lot, 'legendes.md'), 'w').write('\n'.join(md))
    print(f'→ {lot}/legendes.md')


def livrer(a):
    lot = os.path.abspath(a.lot); L = json.load(open(os.path.join(lot, 'lot.json')))
    marque = a.marque or L.get('marque') or ''
    for it in L['items']:
        vid = video_de(lot, it['nom'])
        if not vid or livree(lot, it['nom']):
            continue
        dd = os.path.join(lot, it['nom'])
        cmd = [sys.executable, os.path.join(K, 'livrer.py'), vid, '--nom', it['nom'], '--racine', os.path.join(lot, 'livraisons')]
        if marque: cmd += ['--marque', marque]
        for opt, f in (('--words', 'work/words.json'), ('--script', 'voix.txt'), ('--legende', 'legende.txt')):
            if os.path.exists(os.path.join(dd, f)) and os.path.getsize(os.path.join(dd, f)) > 0: cmd += [opt, os.path.join(dd, f)]
        cfg = os.path.join(lot, 'proj', f"{it['nom']}.json"); son = os.path.join(lot, 'proj', f"son_{it['nom']}.wav")
        if os.path.exists(cfg) and os.path.exists(son): cmd += ['--config', cfg, '--audio', son]
        if it['mot']: cmd += ['--cta', f"Commente {it['mot']}"]
        if a.validation is not None: cmd += ['--validation'] + ([a.validation] if a.validation else [])
        print(f'▸ {it["nom"]}'); r = subprocess.run(cmd, capture_output=True, text=True)
        print('  ' + (r.stdout.strip().splitlines() or [''])[-1] if r.returncode == 0 else '  ✗ ' + r.stderr[-400:])
    etat(a)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('nouveau'); q.add_argument('sujets'); q.add_argument('--debut', required=True)
    q.add_argument('--jours', default='lun,mar,mer,jeu,ven'); q.add_argument('--heure', default='19:00', help='une ou plusieurs heures par jour : 12:30,19:00')
    q.add_argument('--marque'); q.add_argument('--out', default='lot')
    for n in ('etat', 'legendes'):
        q = sp.add_parser(n); q.add_argument('lot')
    q = sp.add_parser('livrer'); q.add_argument('lot'); q.add_argument('--marque')
    q.add_argument('--validation', nargs='?', const='', default=None)
    a = ap.parse_args()
    dict(nouveau=nouveau, etat=etat, legendes=legendes, livrer=livrer)[a.cmd](a)
