# Habillage pédagogique : cartes animées (vidéo), cartes « message à copier » (PNG), repères de partie, barre de progression.
# Couleurs et polices : charte.py (appeler configurer(charte) avant le rendu).
import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from charte import font, FB, FS, FM, Charte
W, H = 1920, 1080
ACC = ACC_D = CREAM = CARTE = SOMBRE = None


def configurer(ch):
    global ACC, ACC_D, CREAM, CARTE, SOMBRE
    ACC, ACC_D, CREAM = ch.ACC, ch.ACC_D, ch.CREAM
    CARTE = ch.CARTE; SOMBRE = ch.FOND
configurer(Charte())


def _fit(d, txt, fname, size, maxw):
    while size > 26 and d.textlength(txt, font=font(fname, size)) > maxw: size -= 2
    return font(fname, size)


def _glow_box(im, box, rad, col, blur=22, width=8):
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle(box, rad, outline=col + (255,), width=width)
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(blur)))


def card_base(bgc, kind, title, module, extra):
    im = Image.open(bgc).convert('RGBA').resize((W, H))
    im.alpha_composite(Image.new('RGBA', (W, H), SOMBRE + (150,)))
    x0, y0, x1, y1 = 250, 140, 1670, 940
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 20, x1, y1 + 30), 44, fill=(0, 0, 0, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
    _glow_box(im, (x0, y0, x1, y1), 44, ACC, 26, 8)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 44, fill=CARTE + (245,), outline=ACC + (255,), width=3)
    # en-tête : pastille centrée avec traits des deux côtés
    f = _fit(d, title, FB, 46, 1000); tw = d.textlength(title, font=f); cx, cy = W / 2, y0
    _glow_box(im, (cx - tw / 2 - 46, cy - 40, cx + tw / 2 + 46, cy + 40), 40, ACC, 20, 14)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((cx - tw / 2 - 46, cy - 40, cx + tw / 2 + 46, cy + 40), 40, fill=ACC)
    d.text((cx, cy), title, font=f, fill='white', anchor='mm')
    d.line((x0 + 70, cy, cx - tw / 2 - 70, cy), fill=CREAM + (150,), width=3); d.line((cx + tw / 2 + 70, cy, x1 - 70, cy), fill=CREAM + (150,), width=3)
    lab = f'MODULE {module}'
    d.text((cx, y0 + 74), lab, font=font(FS, 24), fill=CREAM + (130,), anchor='mm')
    if kind == 'mission':
        yb = y1 - 62
        d.line((x0 + 90, yb - 50, x1 - 90, yb - 50), fill=ACC + (110,), width=2)
        # horloge dessinée
        ccx, ccy, R = x0 + 130, yb, 22
        d.ellipse((ccx - R, ccy - R, ccx + R, ccy + R), outline=ACC, width=4); d.line((ccx, ccy, ccx, ccy - 13), fill=ACC, width=4); d.line((ccx, ccy, ccx + 10, ccy + 4), fill=ACC, width=4)
        d.text((ccx + 42, yb), f'Temps estimé : {extra}', font=font(FS, 32), fill=CREAM, anchor='lm')
        d.text((x1 - 90, yb), 'Mets sur pause et fais-la maintenant', font=font(FM, 28), fill=CREAM + (170,), anchor='rm')
    return im


def item_imgs(i, n, lab, kind, maxw=1160):
    """Deux versions (active / passée) d'une ligne."""
    rowh = 96 if n <= 5 else 82
    out = []
    for active in (True, False):
        im = Image.new('RGBA', (1300, rowh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        R = 31; cx, cy = 40, rowh // 2
        col = ACC if active else ACC_D
        if kind == 'mission':
            d.rounded_rectangle((cx - R, cy - R, cx + R, cy + R), 12, outline=col, width=5)
            d.text((cx, cy), str(i + 1), font=font(FB, 32), fill=CREAM if active else CREAM + (170,), anchor='mm')
        else:
            d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=col)
            if kind == 'prog':
                d.text((cx, cy), str(i + 1), font=font(FB, 32), fill='white', anchor='mm')
            else:
                d.text((cx, cy), str(i + 1), font=font(FB, 32), fill='white', anchor='mm')
        f = _fit(d, lab, FS, 48 if n <= 5 else 42, maxw)
        d.text((cx + 70, cy), lab, font=f, fill=CREAM if active else CREAM + (165,), anchor='lm')
        out.append(im)
    return out, rowh


def render_card(c, D, bgc, module, out):
    base = card_base(bgc, c['kind'], c['title'], module, c.get('extra'))
    its = c['items']; n = len(its)
    imgs = [item_imgs(i, n, lab, c['kind']) for i, (lab, _) in enumerate(its)]
    rowh = imgs[0][1] if imgs else 90
    top, bot = 250, (800 if c['kind'] == 'mission' else 900)
    gap = min(rowh + 18, (bot - top) / max(n, 1)); y_start = top + ((bot - top) - gap * n) / 2
    rel = [t - c['a'] for _, t in its]
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    nf = int(round(D * 30)); cache = {}
    for k in range(nf):
        t = k / 30
        shown = [i for i in range(n) if t >= rel[i]]
        cur = shown[-1] if shown else -1
        key = (tuple(shown), cur, tuple(min(1, round((t - rel[i]) / 0.45, 2)) for i in shown))
        if key not in cache:
            fr = base.copy()
            for i in shown:
                e = min(1.0, (t - rel[i]) / 0.45); e = 1 - (1 - e) ** 3
                im = imgs[i][0][0] if i == cur else imgs[i][0][1]
                if e < 1:
                    a = im.split()[-1].point(lambda v, e=e: int(v * e)); im = im.copy(); im.putalpha(a)
                fr.alpha_composite(im, (int(330 + 80 * (1 - e)), int(y_start + i * gap)))
            cache = {key: np.asarray(fr.convert('RGB')).tobytes()}
        p.stdin.write(cache[key])
    p.stdin.close(); p.wait()


def wrap(d, txt, f, maxw):
    lines = []
    for para in txt.split('\n'):
        cur = ''
        for w in para.split():
            t = (cur + ' ' + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines


def prompt_png(p, out):
    """Carte « message à copier » ; renvoie (x, y) de pose."""
    CW = 820; tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    multi = '\n' in p['text']
    f = font(FS, 34 if len(p['text']) < 110 else 30)
    txt = p['text'] if multi else f'« {p["text"]} »'
    lines = wrap(tmp, txt, f, CW - 90); lh = f.size + 14
    ch = 92 + lh * len(lines) + 64
    pad = 40; im = Image.new('RGBA', (CW + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + CW, pad + ch + 14), 30, fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    _glow_box(im, (pad, pad, pad + CW, pad + ch), 30, ACC, 14, 6)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + CW, pad + ch), 30, fill=CARTE + (246,), outline=ACC + (255,), width=3)
    # icône copier
    x, y = pad + 44, pad + 46
    d.rounded_rectangle((x - 4, y - 18, x + 18, y + 8), 5, outline=ACC, width=3); d.rounded_rectangle((x + 6, y - 8, x + 28, y + 18), 5, fill=CARTE, outline=ACC, width=3)
    d.text((x + 50, y), p['label'], font=font(FS, 24), fill=ACC, anchor='lm')
    yy = pad + 92
    for l in lines:
        d.text((pad + 44, yy), l, font=f, fill=CREAM); yy += lh
    d.text((pad + 44, pad + ch - 38), 'Mets sur pause pour le recopier', font=font(FM, 22), fill=CREAM + (130,), anchor='lm')
    im.save(out)
    return 1880 - CW - pad, 955 - ch - pad


def chapter_pngs(k, n, title, big_out, small_out):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f2 = _fit(d, title, FB, 46, 900); tw = d.textlength(title, font=f2)
    x0, y0, x1, y1 = 60, 846, 60 + max(tw, 260) + 64, 958
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 14), 22, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 22, fill=CARTE + (232,)); d.rounded_rectangle((x0, y0, x0 + 8, y1), 4, fill=ACC)
    d.text((x0 + 34, y0 + 30), f'PARTIE {k} / {n}', font=font(FS, 24), fill=ACC, anchor='lm')
    d.text((x0 + 34, y0 + 76), title, font=f2, fill=CREAM, anchor='lm')
    im.save(big_out)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lab = f'{k}/{n} · {title}'; f = _fit(d, lab, FS, 22, 370); tw = d.textlength(lab, font=f)
    d.rounded_rectangle((36, 1004, 36 + tw + 58, 1044), 20, fill=SOMBRE + (190,))
    d.ellipse((52, 1018, 64, 1030), fill=ACC); d.text((76, 1024), lab, font=f, fill=CREAM + (225,), anchor='lm')
    im.save(small_out)


def bar_pngs(track, bar):
    Image.new('RGBA', (W, 6), CREAM + (45,)).save(track)
    Image.new('RGBA', (W, 6), ACC + (255,)).save(bar)
