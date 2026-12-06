#!/usr/bin/env python3
"""Fiches mémo PDF (une page A4 par module) : parties avec minutage, à retenir, listes, messages à copier
(texte sélectionnable), mission avec cases à cocher.

Usage : python3 fiches.py module_02.json module_03.json … --out Fiches_memo.pdf [--titre "Ma formation · Fiches mémo"]
Les couleurs et la signature viennent de charte.json (à côté des module.json).
"""
import argparse, json, os, sys
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from charte import Charte
import plan_module

FD = os.path.join(ICI, 'fonts') + '/'
for nom, f in (('PB', 'Poppins-Bold.ttf'), ('PM', 'Poppins-Medium.ttf'), ('PR', 'Poppins-Regular.ttf')):
    pdfmetrics.registerFont(TTFont(nom, FD + f))
W, H = A4; MX = 46
def mmss(t): return f'{int(t // 60):02d}:{int(t % 60):02d}'
def c01(rgb): return tuple(v / 255 for v in rgb)


def page(c, chemin, CH):
    S = json.load(open(chemin)); base = os.path.dirname(os.path.abspath(chemin))
    sp = S.get('vitesse', 1.1); tr = json.load(open(S['transcription'] if os.path.isabs(S['transcription']) else os.path.join(base, S['transcription'])))
    T = tr[-1]['e'] / sp; P = plan_module.plan(S, tr, sp); M = S['numero']
    NOIR, OR, NUIT, CR, GR = c01(CH.FOND), c01(CH.ACC), c01(CH.NUIT), c01(CH.CREAM), (0.35, 0.3, 0.3)
    c.setFillColorRGB(*NOIR); c.rect(0, H - 150, W, 150, fill=1, stroke=0)
    c.setFillColorRGB(*OR); c.rect(0, H - 154, W, 4, fill=1, stroke=0)
    c.roundRect(MX, H - 52, 150, 24, 12, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1); c.setFont('PB', 10.5); c.drawCentredString(MX + 75, H - 44, f'MODULE {M} · FICHE MÉMO')
    c.setFont('PM', 9); c.setFillColorRGB(*CR); c.drawRightString(W - MX, H - 44, CH['marque'])
    c.setFont('PB', 21); c.setFillColorRGB(1, 1, 1); y = H - 88
    for l in simpleSplit(S.get('titre') or f'Module {M}', 'PB', 21, W - 2 * MX): c.drawString(MX, y, l); y -= 26
    c.setFont('PR', 9.5); c.setFillColorRGB(*CR); c.drawString(MX, H - 140, f'Durée de la vidéo : {mmss(T)}  ·  Garde cette fiche à côté de toi pendant le module.')
    y = H - 182

    def titre(t, yy):
        c.setFillColorRGB(*OR); c.rect(MX, yy - 2, 4, 14, fill=1, stroke=0)
        c.setFont('PB', 12.5); c.setFillColorRGB(*NOIR); c.drawString(MX + 12, yy, t); return yy - 22
    ch = P['chaps']
    if ch:
        y = titre('LES PARTIES DU MODULE', y); half = (len(ch) + 1) // 2; colw = (W - 2 * MX) / 2
        for i, (t, a) in enumerate(ch):
            x = MX + (colw if i >= half else 0); yy = y - (i % half) * 15
            c.setFont('PB', 9.5); c.setFillColorRGB(*OR); c.drawString(x, yy, mmss(a))
            c.setFont('PM', 9.5); c.setFillColorRGB(*NOIR); c.drawString(x + 38, yy, f'{i + 1}. {t}')
        y -= half * 15 + 12
    if S.get('a_retenir'):
        y = titre('À RETENIR', y)
        for i, (lab, _) in enumerate(S['a_retenir']['items']):
            c.setFillColorRGB(*OR); c.circle(MX + 8, y + 3.5, 8, fill=1, stroke=0)
            c.setFillColorRGB(1, 1, 1); c.setFont('PB', 9); c.drawCentredString(MX + 8, y + 0.5, str(i + 1))
            c.setFillColorRGB(*NOIR); c.setFont('PM', 10.5); c.drawString(MX + 24, y, lab); y -= 18
    for L in S.get('listes', []):
        t = L['titre']; y -= 6; c.setFont('PB', 9.5); c.setFillColorRGB(*NUIT); c.drawString(MX, y, t.capitalize() if t.isupper() else t); y -= 15
        c.setFont('PR', 9.5); c.setFillColorRGB(*GR)
        for l in simpleSplit('  ·  '.join(lab for lab, _ in L['items']), 'PR', 9.5, W - 2 * MX): c.drawString(MX, y, l); y -= 13
    y -= 8
    if S.get('messages'):
        y = titre('MESSAGES À COPIER', y)
        for m in S['messages']:
            lines = []
            for para in m['texte'].split('\n'): lines += simpleSplit(para, 'PM', 10, W - 2 * MX - 28)
            lab = m.get('label'); h = 13 * len(lines) + (30 if lab else 16)
            c.setFillColorRGB(0.99, 0.95, 0.92); c.setStrokeColorRGB(*OR); c.setLineWidth(0.8)
            c.roundRect(MX, y - h + 10, W - 2 * MX, h, 8, fill=1, stroke=1); yy = y - 4
            if lab: c.setFont('PB', 7.5); c.setFillColorRGB(*OR); c.drawString(MX + 14, yy, lab); yy -= 14
            c.setFont('PM', 10); c.setFillColorRGB(*NOIR)
            for l in lines: c.drawString(MX + 14, yy, l); yy -= 13
            y -= h + 6
        y -= 4
    if S.get('mission'):
        mi = S['mission']; y = titre(f"TA MISSION  ·  temps estimé : {mi.get('duree', '15 min')}", y)
        for lab, _ in mi['items']:
            c.setStrokeColorRGB(*OR); c.setLineWidth(1.4); c.roundRect(MX + 1, y - 2, 12, 12, 2.5, fill=0, stroke=1)
            c.setFillColorRGB(*NOIR); c.setFont('PM', 10.5); c.drawString(MX + 24, y, lab); y -= 18
    c.setFillColorRGB(*NUIT); c.rect(0, 0, W, 34, fill=1, stroke=0)
    c.setFont('PM', 8.5); c.setFillColorRGB(*CR)
    c.drawString(MX, 13, CH['signature']); c.drawRightString(W - MX, 13, CH['fin_fiche'])
    if y < 40: print(f'⚠ module {M} : la fiche déborde ({y:.0f}) : raccourcis les messages ou les listes')
    c.showPage()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('modules', nargs='+'); ap.add_argument('--out', default='Fiches_memo.pdf')
    ap.add_argument('--titre', default=None); ap.add_argument('--charte', default=None)
    a = ap.parse_args()
    CH = Charte(a.charte or os.path.join(os.path.dirname(os.path.abspath(a.modules[0])), 'charte.json'))
    c = canvas.Canvas(a.out, pagesize=A4); c.setTitle(a.titre or f"{CH['marque']} · Fiches mémo")
    for m in a.modules: page(c, m, CH)
    c.save(); print('écrit', a.out)
