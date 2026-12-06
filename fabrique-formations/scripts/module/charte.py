# Charte graphique partagée par tous les scripts de la fabrique (couleurs, polices, textes de marque).
# Les valeurs viennent de charte.json (dans le dossier de la formation) ; sans fichier, charte STUDIO CAPTIV.
import json, os
from PIL import ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(ICI, 'fonts') + '/'
DEFAUT = {
    "marque": "STUDIO CAPTIV",
    "signature": "Studio Captiv · Formation vidéo avec Claude",
    "accent": "#F2553D",
    "creme": "#FFF3EE",
    "fond": "#100908",
    "halo": "#601A12",
    "nuit": "#12172E",
    "etiquette_exemple": "EXEMPLE FAIT AVEC LE STUDIO",
    "fin_fiche": "Dis-moi en commentaire ce que tu as fabriqué !",
}


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Charte:
    def __init__(self, chemin=None):
        d = dict(DEFAUT)
        if chemin and os.path.exists(chemin): d.update(json.load(open(chemin)))
        self.d = d
        self.ACC = rgb(d['accent']); self.CREAM = rgb(d['creme'])
        self.FOND = rgb(d['fond']); self.HALO = rgb(d['halo']); self.NUIT = rgb(d['nuit'])
        self.ACC_D = tuple(int(c * 0.62) for c in self.ACC)
        self.CARTE = tuple(min(255, int(c * 1.25) + 4) for c in self.FOND)   # fond des cartes, un peu plus clair que le fond

    def __getitem__(self, k): return self.d[k]


def font(nom, taille): return ImageFont.truetype(FD + nom, taille)
FB, FS, FM = 'InterDisplay-Bold.otf', 'Inter-SemiBold.otf', 'Inter-Medium.otf'
