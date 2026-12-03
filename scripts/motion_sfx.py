#!/usr/bin/env python3
"""Feuille de sons (cue sheet) tirée d'un config.json : chaque événement visible -> un bruitage.

  python3 motion_sfx.py config.json --out bruitages.json [--feuille feuille_sons.md]
  python3 sfx.py son.wav bruitages.json --out son.wav

Lit les scènes "motion" (transitions tin, calques) et pose :
  whoosh  sur une transition (zoomblur, whip, wipeup, slideup)
  pop     quand une carte, une icône, un badge, une pilule, un avatar ou un disque arrive
  clic    quand un trait relie deux nœuds ou pointe une annotation, quand un prompt s'envoie
  tic     quand un compteur, une courbe ou un anneau se remplit
  ding    sur la dernière étape d'une liste ou d'un pipeline, et quand le prix de lancement apparaît
La feuille .md (temps, ce qu'on voit, son) se montre à l'utilisateur avant d'ajouter les sons.
Règle : au plus un son toutes les 0,12 s ; rien pour le visage ni pour chaque mot des sous-titres.
"""
import argparse, json

POP = {'card', 'icon', 'pill', 'image', 'orbit', 'clock', 'prompt', 'script', 'chart', 'word', 'grid'}
TRANS = {'zoomblur': 'whoosh', 'whip': 'whoosh', 'wipeup': 'whoosh', 'slideup': 'whoosh', 'pop': 'pop', 'flash': 'whoosh'}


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


def cues(cfg):
    out = []
    for sc in cfg.get('scenes', []):
        t0 = sc.get('t0', 0)
        if sc.get('tin') in TRANS:
            out.append((t0, TRANS[sc['tin']], f"transition {sc['tin']}", -6))
        for L in sc.get('layers', []):
            k, at = L.get('kind'), t0 + L.get('at', 0)
            if k in POP:
                out.append((at, 'pop', f"{k} arrive", -4))
            elif k == 'funnel':
                for i, it in enumerate(L.get('items', ['', '', ''])):
                    out.append((at + i * L.get('stagger', .35) + .2, 'pop', f"disque « {it} »", -4))
            elif k == 'badges':
                n = len(L.get('items') or range(L.get('n', 5)))
                for i in range(n):
                    out.append((at + .1 + i * L.get('stagger', .12), 'pop', f"badge {i + 1}", -6))
            elif k == 'flow':
                nodes = L.get('nodes', [])
                for i, nd in enumerate(nodes):
                    ta = at + nd.get('at', i * L.get('step', .5))
                    out.append((ta, 'ding' if i == len(nodes) - 1 and i else ('clic' if i else 'pop'), f"nœud {nd.get('label') or nd.get('icon', '')}", -4))
            elif k == 'crowd':
                out.append((at, 'whoosh', 'la foule apparaît', -10))
                if L.get('q') is not None:
                    out.append((at + L['q'], 'pop', 'point d’interrogation', -3))
            elif k in ('counter', 'donut'):
                out.append((at + .1, 'tic', f"{k} qui monte", -8))
            elif k == 'callout':
                out.append((at + .1, 'clic', f"annotation « {L.get('text', '')} »", -8))
            elif k == 'appli':
                d0, dur = L.get('depuis', 0), sc.get('t1', 1e9) - t0 - L.get('at', 0)
                for t, son, lab, g in appli_evts(L):
                    if 0 <= t - d0 < dur: out.append((at + t - d0, son, lab, g))
            elif k == 'detour':
                sc0 = (L.get('scan') or [.6, 1.6])[0]
                if sc0 >= 0: out.append((at + sc0, 'whoosh', 'le fond est retiré', -7)); out.append((at + sc0 + 1.0, 'ding', 'produit détouré', -6))
                for f in L.get('fonds', []):
                    out.append((at + f[0], 'pop', f"nouveau fond {f[2] if len(f) > 2 else ''}", -5))
            elif k == 'perso':
                out.append((at, 'whoosh', 'le personnage entre', -9))
                SON = {'saut': ('pop', -5), 'punch': ('clic', -5), 'tremble': ('whoosh', -11), 'glisse': ('whoosh', -11), 'flip': ('whoosh', -12), 'penche': ('clic', -12)}
                for g in L.get('gestes', []):
                    if g[1] in SON: out.append((at + g[0], SON[g[1]][0], f"geste {g[1]}", SON[g[1]][1]))
                for pz in L.get('poses', []):
                    out.append((at + pz[0], "pop", "nouvelle pose", -5))
            elif k == 'carousel':
                out.append((at, 'whoosh', 'carrousel', -10))
            elif k == 'price':
                out.append((at + .55, 'clic', 'ancien prix barré', -6))
                out.append((at + 1.0, 'ding', f"prix {L.get('now', '')} {L.get('cur', '')}", -3))
            elif k == 'title':
                out.append((at, 'whoosh', 'titre', -14))
        if sc.get('title'):
            out.append((t0 + .05, 'whoosh', 'titre cinématique', -14))
    out.sort()
    res, last = [], -1
    for t, s, quoi, db in out:
        if t - last >= .12:
            res.append((round(t, 2), s, quoi, db)); last = t
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    ap.add_argument('--out', default='bruitages.json')
    ap.add_argument('--feuille', default='feuille_sons.md')
    a = ap.parse_args()
    c = cues(json.load(open(a.config, encoding='utf-8')))
    json.dump([[t, s, db] for t, s, _, db in c], open(a.out, 'w'), indent=0)
    with open(a.feuille, 'w', encoding='utf-8') as f:
        f.write('| Temps | Ce qu’on voit | Son |\n|---|---|---|\n')
        for t, s, quoi, _ in c:
            f.write(f'| {t:.2f} s | {quoi} | {s} |\n')
    print(f'{len(c)} sons -> {a.out} ; feuille -> {a.feuille}')


if __name__ == '__main__':
    main()
