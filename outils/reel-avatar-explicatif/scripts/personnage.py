#!/usr/bin/env python3
"""Dessine le personnage neutre du kit (petit robot original) : une pose = un fichier SVG transparent dans moteur/personnage/.
  python3 scripts/personnage.py
Changer les couleurs C ou ajouter une ligne dans P, puis relancer. Le nom d'une nouvelle pose s'ajoute aussi dans moteur/avatar.js."""
import os
C = dict(coque='#e9eef4', ombre='#bcc7d3', ecran='#141a23', oeil='#ffffff', corps='#46515f', bras='#5a6776', trait='#1b222c', gris='#8d9aa8')
T = f'stroke="{C["trait"]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
def L(d, w, c, x=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
def yeux(k):
    o, a, b, y = C['oeil'], 352, 448, 158
    e = lambda x, rx, ry: f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{o}"/>'
    arc = lambda x, s: L(f'M{x-19} {y+7*s}Q{x} {y-19*s} {x+19} {y+7*s}', 10, o)
    return {'ouverts': e(a, 14, 19) + e(b, 14, 19), 'grands': e(a, 23, 28) + e(b, 23, 28), 'rieurs': arc(a, 1) + arc(b, 1), 'fermes': arc(a, -1) + arc(b, -1),
            'clin': e(a, 14, 19) + arc(b, 1), 'plisses': L(f'M{a-19} {y}H{a+19}M{b-19} {y}H{b+19}', 11, o),
            'faches': L(f'M{a-20} {y-24}L{a+16} {y-10}M{b+20} {y-24}L{b-16} {y-10}', 9, o) + e(a, 13, 13) + e(b, 13, 13),
            'tristes': L(f'M{a-18} {y-14}L{a+14} {y-28}M{b+18} {y-14}L{b-14} {y-28}', 8, o) + e(a, 13, 15) + e(b, 13, 15),
            'cote': f'<g transform="translate(-13 -10)">{e(a,14,19)}{e(b,14,19)}</g>' + L(f'M{b-20} {y-42}Q{b} {y-52} {b+16} {y-42}', 8, o), 'bas': f'<g transform="translate(-6 14)">{L(f"M{a-18} {y}Q{a} {y+13} {a+18} {y}M{b-18} {y}Q{b} {y+13} {b+18} {y}", 10, o)}</g>'}[k]
def bouche(k):
    o = C['oeil']; return {'sourire': L('M379 200Q400 217 421 200', 8, o), 'droite': L('M384 206H416', 8, o), 'triste': L('M381 213Q400 197 419 213', 8, o), 'rond': f'<ellipse cx="400" cy="211" rx="12" ry="15" fill="{o}"/>', 'rire': f'<path d="M374 197Q400 203 426 197Q422 226 400 226T374 197z" fill="{o}"/>', 'moue': L('M388 209Q402 200 415 207', 8, o)}[k]
def doigts(L_, ep=17):
    """doigts = liste (x, y du bout), dessinés avec leur contour puis la paume"""
    d = ''.join(f'M{x*.35:.0f} -6L{x} {y}' for x, y in L_); return L(d, ep + 9, C['trait']) + L(d, ep, C['coque'])
def main(k):
    paume = f'<circle r="27" fill="{C["coque"]}" {T}/>'; plis = L('M-12 -3V9M1 -5V10M13 -3V9', 4, C['ombre']); pouce = lambda x=30, y=-10: doigts([(x, y)], 16)
    return {'poing': paume + plis, 'pouce': doigts([(4, -44)], 27) + paume + L('M-8 -3H16M-8 9H14', 4, C['ombre']), 'doigt': doigts([(0, -66)]) + paume + plis,
            'deux': doigts([(-17, -62), (17, -62)]) + paume + plis, 'trois': doigts([(-28, -54), (0, -66), (28, -54)]) + paume + plis,
            'ouverte': doigts([(-30, -46), (-10, -60), (12, -60), (32, -46), (46, -12)], 16) + paume, 'plate': doigts([(-14, -60), (2, -64), (17, -58), (36, -26)], 16) + paume}[k]
def membre(b, quoi='tout'):
    """bras : (coude x, y, main x, y, forme, rotation) ; None = le long du corps ; quoi = bras, main ou tout"""
    g, c = b; sx = 312 if g else 488
    if c is None: c = (sx + (-34 if g else 34), 440, sx + (-28 if g else 28), 560, 'poing', 180)
    ex, ey, hx, hy, k, r = c; d = f'M{sx} 350Q{ex} {ey} {hx} {hy}'
    B = L(d, 57, C['trait']) + L(d, 47, C['bras']); return (B if quoi != 'main' else '') + ('' if quoi == 'bras' else f'<g transform="translate({hx} {hy}) rotate({r})">{main(k)}</g>')
CORPS = f'<rect x="366" y="252" width="68" height="76" fill="{C["gris"]}" {T}/><path d="M286 640V372Q286 306 352 300H448Q514 306 514 372V640z" fill="{C["corps"]}" {T}/><path d="M352 300Q400 334 448 300" fill="none" {T}/><circle cx="400" cy="392" r="17" fill="{C["ecran"]}" {T}/><circle cx="400" cy="392" r="6" fill="{C["oeil"]}"/>'
def tete(y, b, r): return f'<g transform="rotate({r} 400 270)"><path d="M400 62V34" {T}/><circle cx="400" cy="26" r="13" fill="{C["gris"]}" {T}/><rect x="276" y="128" width="30" height="72" rx="13" fill="{C["gris"]}" {T}/><rect x="494" y="128" width="30" height="72" rx="13" fill="{C["gris"]}" {T}/><rect x="294" y="60" width="212" height="210" rx="74" fill="{C["coque"]}" {T}/><path d="M306 206Q318 262 372 267H428Q482 262 494 206Q470 246 400 246T306 206z" fill="{C["ombre"]}"/><rect x="313" y="98" width="174" height="140" rx="52" fill="{C["ecran"]}" {T}/><path d="M338 122Q350 110 372 109" fill="none" stroke="#ffffff" stroke-opacity=".28" stroke-width="7" stroke-linecap="round"/>{yeux(y)}{bouche(b)}</g>'
def boite(x, y, w, h, r, c, plus='', rx=12): return f'<g transform="translate({x} {y}) rotate({r})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="{rx}" fill="{c}" {T}/>{plus}</g>'
TEL = lambda x, y, r: boite(x, y, 66, 124, r, '#222b37', '<circle cx="-16" cy="-42" r="7" fill="#8d9aa8"/>')
LIVRE = f'<path d="M222 372Q276 352 322 378Q368 352 424 372V462Q368 444 322 468Q276 444 222 462z" fill="#3f63d8" {T}/><path d="M234 364Q280 346 322 370Q364 346 412 364" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/><path d="M322 378V466" {T}/>'
TASSE = f'<path d="M236 372q-34 2-30 30t34 24" fill="none" {T}/><path d="M232 352H312V408Q312 434 286 434H258Q232 434 232 408z" fill="#f4e6cf" {T}/>' + L('M258 332q-10-14 0-26M284 332q-10-14 0-26', 6, '#ffffff', 'opacity=".6"')
ORDI = f'<path d="M196 366H396L412 486H180z" fill="#aab5c1" {T}/><circle cx="296" cy="426" r="11" fill="#e9eef4"/>'
CARNET = boite(300, 440, 150, 104, -8, '#f4efe2', L('M-52 -20H40M-52 2H46M-52 24H14', 5, '#a9b2bc'))
CRAYON = f'<g transform="translate(262 404) rotate(28)"><rect x="-8" y="-62" width="16" height="84" rx="4" fill="#f5b83d" {T}/><path d="M-8 22L0 42L8 22z" fill="#1b222c"/></g>'
# nom : yeux, bouche, inclinaison, bras gauche, bras droit, objet derrière les mains
P = {
 'neutre': ('ouverts', 'sourire', 0, None, None), 'sourire': ('rieurs', 'sourire', 2, None, None), 'joie': ('rieurs', 'rire', -3, (212, 400, 236, 296, 'ouverte', -22), (588, 400, 566, 296, 'ouverte', 14)),
 'serieux': ('plisses', 'droite', 0, None, None), 'colere': ('faches', 'triste', 3, (222, 440, 300, 470, 'poing', 90), (578, 440, 500, 470, 'poing', -90)), 'triste': ('tristes', 'triste', 6, None, None),
 'choc': ('grands', 'rond', 0, (240, 420, 288, 262, 'plate', 14), (560, 420, 512, 262, 'plate', -34)), 'reflechi': ('cote', 'moue', -5, (250, 460, 366, 300, 'doigt', 8), None),
 'clin': ('clin', 'sourire', 6, (220, 440, 226, 330, 'pouce', -6), None), 'dodo': ('fermes', 'rond', 11, None, None), 'bras_croises': ('ouverts', 'sourire', -3, (266, 440, 432, 424, 'poing', 80), (534, 440, 372, 398, 'poing', -80)),
 'pointe': ('ouverts', 'sourire', -4, (232, 430, 186, 322, 'doigt', -34), None), 'doigt': ('ouverts', 'sourire', 3, (214, 430, 232, 304, 'doigt', 0), None), 'deux': ('ouverts', 'sourire', 3, (214, 430, 232, 304, 'deux', 0), None), 'trois': ('ouverts', 'sourire', 3, (214, 430, 232, 304, 'trois', 0), None),
 'pouce': ('rieurs', 'sourire', 4, (216, 440, 226, 330, 'pouce', -6), None), 'stop': ('plisses', 'droite', 0, (210, 430, 210, 306, 'ouverte', -8), None), 'explique': ('ouverts', 'rire', -3, (220, 450, 168, 344, 'plate', -42), None),
 'presente': ('rieurs', 'sourire', -5, (230, 440, 146, 336, 'plate', -72), None), 'victoire': ('rieurs', 'rire', -4, (188, 380, 224, 232, 'poing', 0), (612, 380, 578, 232, 'poing', 0)), 'accueil': ('rieurs', 'rire', 0, (216, 450, 184, 350, 'plate', -50), (584, 450, 616, 350, 'plate', 20)),
 'telephone': ('bas', 'sourire', -6, (232, 480, 284, 424, 'poing', 20), (560, 480, 370, 444, 'poing', -30), TEL(312, 372, -8)), 'appel': ('ouverts', 'sourire', -8, (212, 420, 270, 226, 'poing', 10), None, TEL(284, 188, 10)),
 'lecture': ('bas', 'sourire', -4, (232, 470, 234, 436, 'poing', 40), (560, 480, 414, 436, 'poing', -40), LIVRE), 'ordinateur': ('bas', 'droite', -4, None, None, '', ORDI), 'ecrit': ('bas', 'moue', -5, (216, 470, 262, 424, 'poing', 20), (560, 490, 372, 462, 'poing', -60), CARNET + CRAYON),
 'tasse': ('rieurs', 'sourire', 4, (226, 470, 236, 398, 'poing', 70), None, TASSE),
}
if __name__ == '__main__':
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../moteur/personnage'); os.makedirs(D, exist_ok=True)
    for n, (y, b, r, g, d, *o) in P.items():
        o += ['', '']; derriere = ''.join(membre((c, b)) for c, b in ((1, g), (0, d)) if not b or (not c and b[2] > 500)); devant = [(c, b) for c, b in ((0, d), (1, g)) if b and (c or b[2] <= 500)]
        corps = derriere + CORPS + tete(y, b, r) + ''.join(membre(x, 'bras') for x in devant) + o[0] + ''.join(membre(x, 'main') for x in devant) + o[1]
        open(f'{D}/{n}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="640" viewBox="0 0 720 640">{corps}</svg>')
    print(len(P), 'poses')
