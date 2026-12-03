#!/usr/bin/env python3
"""Contrôle du rythme AVANT le rendu : un changement visible toutes les 0,5 à 1 s.

  python3 rythme.py config.json [--cible addictif|dynamique|calme]

Compte les événements visuels du config : début de scène, chaque calque ou objet qui
arrive (champs "at" de toutes les scènes, décalages des listes, clés de caméra et de zoom).
La carte de fin (type "end") ne compte pas : elle reste fixe pour être lue.
Les sous-titres ne comptent pas : ils bougent tout le temps, ce n'est pas du montage.
  addictif  (par défaut) : aucun trou de plus de 1,0 s, moyenne ≤ 0,8 s  (Reels éducatifs rythmés)
  dynamique             : aucun trou de plus de 1,5 s, moyenne ≤ 1,2 s
  calme                 : aucun trou de plus de 3,0 s                   (formation longue, luxe)
Chaque trou trop long est listé avec une idée pour le remplir. Corrige avant de rendre.
"""
import argparse, json, sys

CIBLE = {'addictif': (1.0, .8), 'dynamique': (1.5, 1.2), 'calme': (3.0, 2.5)}
STAG = {'funnel': ('items', 'stagger', .35), 'badges': ('items', 'stagger', .12)}



def appli_evts(L):
    """moments sonores d'une maquette d'appli (temps sur l'horloge du téléphone)"""
    ev = []
    for i, e in enumerate(L.get('ecrans', [])):
        s0 = e.get('at', 0)
        if i and e.get('tr', 'slide') != 'none': ev.append((s0, 'whoosh', 'écran suivant', -12))
        for el in e.get('els', []):
            if el.get('t') == 'scan':
                ev.append((s0 + el.get('a', .3), 'whoosh', 'le fond est retiré', -8)); ev.append((s0 + el.get('b', 1.2), 'ding', 'détourage fini', -6))
            elif el.get('t') == 'toast': ev.append((s0 + el.get('at', 0), 'ding', f"message « {el.get('txt', '')} »", -6))
            elif el.get('t') == 'fond':
                for q in el.get('seq', []): ev.append((s0 + q[0] + .05, 'pop', 'nouveau fond', -7))
    for tp in L.get('taps', []): ev.append((tp[0], 'clic', f"tap « {tp[3] if len(tp) > 3 else ''} »", -3))
    return ev

def events(cfg):
    ev = []
    for sc in cfg.get('scenes', []):
        t0, t1 = sc.get('t0', 0), sc.get('t1', 0)
        ev.append((t0, f"scène {sc.get('type', '')}"))
        ar = sc.get('aroll'); ar = ar if isinstance(ar, str) else (ar or {}).get('mode', '')
        z = (sc.get('aroll') or {}).get('z') if isinstance(sc.get('aroll'), dict) else None
        if cfg.get('dynamique', True) is not False and t1 - t0 >= 1.15 and not z and sc.get('punch') is not False and not sc.get('z') and (sc.get('type') not in ('motion', 'end') or ar in ('full', 'right')):
            k = .95
            while k < t1 - t0 - .15:
                ev.append((t0 + k, 'recadrage auto')); k += .95
        if sc.get('type') not in ('motion', 'end'):  # éléments que les anciennes scènes font arriver un par un
            for i, _ in enumerate(sc.get('items') or []):
                if i: ev.append((t0 + (sc.get('stagger') or .18) * i + .12, 'élément'))
            for i, L in enumerate(sc.get('lines') or []):
                at = L.get('at') if isinstance(L, dict) else None
                if i or at: ev.append((t0 + (at if at is not None else i * .25), 'ligne'))
            for i, _ in enumerate(sc.get('tiles') or []):
                if i: ev.append((t0 + i * .12, 'tuile'))
            for i, _ in enumerate(sc.get('tags') or []):
                ev.append((t0 + .5 + i * .2, 'étiquette'))
            if sc.get('stamp'): ev.append((t0 + (sc.get('stampAt') or .4), 'tampon'))
        for k in ('cam', 'zoom'):
            for key in sc.get(k, []) or []:
                if key and 0 < key[0] < t1 - t0:
                    ev.append((t0 + key[0], 'caméra'))

        def walk(o, path):
            if isinstance(o, dict):
                at = o.get('at')
                if isinstance(at, (int, float)) and 0 < at < t1 - t0:
                    ev.append((t0 + at, o.get('kind') or o.get('type') or path))
                k = o.get('kind')
                if k in STAG:
                    f, sk, dv = STAG[k]
                    n = len(o.get(f) or range(o.get('n', 3)))
                    for i in range(1, n):
                        ev.append((t0 + (o.get('at') or 0) + i * o.get(sk, dv), k))
                if k == 'flow':
                    for i, nd in enumerate(o.get('nodes', [])[1:], 1):
                        ev.append((t0 + (o.get('at') or 0) + nd.get('at', i * o.get('step', .5)), 'nœud'))
                if k == 'appli':
                    d0, a0 = o.get('depuis', 0), (o.get('at') or 0)
                    for t, *_ in appli_evts(o):
                        if 0 < a0 + t - d0 < t1 - t0: ev.append((t0 + a0 + t - d0, 'appli'))
                if k == 'detour':
                    sc0 = (o.get('scan') or [.6, 1.6])[0]
                    for d in ([sc0, sc0 + .5, sc0 + 1.0] if sc0 >= 0 else []) + [f[0] for f in o.get('fonds', [])]:
                        if 0 < (o.get('at') or 0) + d < t1 - t0: ev.append((t0 + (o.get('at') or 0) + d, 'détourage'))
                if k == 'perso':
                    for g in o.get('gestes', []) + o.get('poses', []):
                        if 0 < (o.get('at') or 0) + g[0] < t1 - t0: ev.append((t0 + (o.get('at') or 0) + g[0], 'geste du personnage'))
                if k == 'carousel':
                    st = o.get('step', .9); kk = 1
                    while (o.get('at') or 0) + kk * st < t1 - t0:
                        ev.append((t0 + (o.get('at') or 0) + kk * st, 'carrousel')); kk += 1
                if k == 'price':
                    for d in (.55, .95, 1.5):
                        ev.append((t0 + (o.get('at') or 0) + d, 'prix'))
                if k == 'typeline':
                    ev.append((t0 + (o.get('at') or 0) + .6, 'phrase'))
                for kk, v in o.items():
                    if kk not in ('at',):
                        walk(v, kk)
            elif isinstance(o, list):
                for v in o:
                    walk(v, path)
        walk({kk: v for kk, v in sc.items() if kk not in ('t0', 't1')}, '')
    end = cfg.get('duration') or max((s.get('t1', 0) for s in cfg.get('scenes', [])), default=0)
    fin = [s for s in cfg.get('scenes', []) if s.get('type') == 'end']
    if fin:  # la carte de fin reste fixe pour être lue : on ne la compte pas
        end = min(end, min(s.get('t0', end) for s in fin))
    return sorted(ev), end


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    ap.add_argument('--cible', default='addictif', choices=CIBLE)
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding='utf-8'))
    ev, end = events(cfg)
    gmax, gmoy = CIBLE[a.cible]
    ts = sorted({round(t, 2) for t, _ in ev if t < end - .05}) + [end]
    trous = [(ts[i], ts[i + 1]) for i in range(len(ts) - 1) if ts[i + 1] - ts[i] > gmax]
    moy = end / max(1, len(ts) - 1)
    print(f"{len(ts) - 1} changements visibles en {end:.1f} s : un toutes les {moy:.2f} s (cible {a.cible} : ≤ {gmoy} s, aucun trou > {gmax} s)")
    for s, e in trous:
        print(f"✗ trou de {e - s:.1f} s entre {s:.2f} et {e:.2f} s : ajoute un objet qui arrive (icône, pilule, carte, compteur), "
              f"une clé de caméra (cam / zoom), ou coupe la scène en deux")
    ok = not trous and moy <= gmoy
    print(('✓ ' if ok else '✗ ') + ('rythme tenu' if ok else 'rythme trop lent : corrige le config avant de rendre'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
