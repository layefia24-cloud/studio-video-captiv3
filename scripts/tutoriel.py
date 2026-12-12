#!/usr/bin/env python3
"""Tutoriel sur capture d'écran : zooms automatiques sur l'action, étapes numérotées, 16:9 ou 9:16.

  python3 tutoriel.py ecran.mp4 [--format 16:9|9:16|source] [--zoom 1.8] [--etapes etapes.txt]
        [--marque marque.json] [--out tuto.mp4] [--analyse]
  → tuto.mp4 (la caméra suit ce qui bouge : curseur, clic, texte tapé ; elle recule quand toute la page change)
    et tuto_zooms.txt (les plans de caméra, à relire). --analyse écrit seulement les plans, sans rendu.

etapes.txt : une étape par ligne, « 0:05 Ouvre les paramètres » (le numéro est ajouté tout seul) ;
une ligne « 0:12 zoom 0.62 0.40 2.2 » force un plan (centre x y en fractions, zoom) jusqu'au plan suivant ;
« 0:20 large » force la vue entière.
Avant de filmer : agrandis l'interface (zoom du navigateur 125 %), cache les e-mails, numéros et noms de
clients, ferme les notifications. Ensuite : voix off (ou la sienne) et sous-titres comme d'habitude, puis
revue complète (le texte doit rester lisible pendant les zooms).
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, K)
from audio import FF


def sonde(v):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                        '-show_entries', 'format=duration', '-of', 'json', v], capture_output=True, text=True)
    j = json.loads(o.stdout); s = j['streams'][0]
    a, b = s['r_frame_rate'].split('/')
    return s['width'], s['height'], float(j['format']['duration']), float(a) / float(b)


def sec(x):
    p = [float(v) for v in x.replace(',', '.').split(':')]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p)))


def lire_etapes(path):
    etapes, forces = [], []
    if not path:
        return etapes, forces
    for l in open(path):
        l = l.strip()
        m = re.match(r'(\d+(?::\d+)*(?:[.,]\d+)?)\s+(.*)', l)
        if not m:
            continue
        t, r = sec(m.group(1)), m.group(2).strip()
        z = re.match(r'zoom\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', r)
        if z:
            forces.append((t, float(z.group(1)), float(z.group(2)), float(z.group(3))))
        elif r.lower() == 'large':
            forces.append((t, .5, .5, 1.0))
        else:
            etapes.append((t, r))
    return etapes, forces


def analyser(video, W, H, D, zoom, fps=6):
    """une cible (cx, cy, z) par 1/fps s : centre de ce qui bouge, vue large si toute la page change"""
    w = 480; h = round(H * w / W)
    raw = subprocess.run([FF, '-v', 'error', '-i', video, '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    n = len(raw) // (w * h)
    fr = np.frombuffer(raw[:n * w * h], np.uint8).reshape(n, h, w).astype(np.int16)
    import cv2
    ker = np.ones((3, 3), np.uint8)
    cibles, cur, tenue, prec = [], (.5, .5, 1.0), 0.0, None
    for i in range(n):
        t = i / fps
        if i == 0:
            cibles.append((t,) + cur); continue
        m = (np.abs(fr[i] - fr[i - 1]) > 24).astype(np.uint8)
        # on garde les traits fins (texte tapé) mais pas les points isolés (bruit de compression)
        m = m & (cv2.blur(m.astype(np.float32), (3, 3)) > .2).astype(np.uint8)
        if H > W:  # téléphone : l'heure et les icônes de la barre d'état, la barre de navigation ne comptent pas
            m[:int(h * .045)] = 0; m[int(h * .96):] = 0
        aire = m.mean()
        if aire > .30:                       # la page entière change : on recule
            cur, tenue = (.5, .5, 1.0), t + .9
        elif aire > .00008 and t >= tenue:     # une action locale : on s'approche
            ys, xs = np.nonzero(m)
            x0, x1, y0, y1 = np.percentile(xs, 5), np.percentile(xs, 95), np.percentile(ys, 5), np.percentile(ys, 95)
            cx, cy = (x0 + x1) / 2 / w, (y0 + y1) / 2 / h
            # zone d'action large : on zoome moins pour tout garder
            z = min(zoom, max(1.0, .55 / max((x1 - x0) / w, (y1 - y0) / h, .01)))
            # une action doit durer (2 mesures au même endroit) : une vignette animée ou un clignotement ne suffit pas
            ok = prec is not None and abs(prec[0] - cx) < .12 and abs(prec[1] - cy) < .12
            prec = (cx, cy)
            # zone morte : on ne bouge pas pour un petit déplacement (le curseur qui tremble)
            if ok and (cur[2] == 1.0 or abs(cx - cur[0]) > .14 / cur[2] or abs(cy - cur[1]) > .14 / cur[2] or abs(z - cur[2]) > .35):
                cur, tenue = (cx, cy, z), t + .8
        else:
            prec = None if aire <= .00008 else prec
        cibles.append((t,) + cur)
    return cibles


def lisser(cibles, forces, D, fps_out, tau=.32):
    """courbe de caméra image par image : la caméra rejoint chaque cible en douceur"""
    N = int(D * fps_out)
    out, k, f = [], 0, 0
    cx, cy, z = cibles[0][1:] if cibles else (.5, .5, 1.0)
    forces = sorted(forces)
    a = 1 - np.exp(-1 / (fps_out * tau))
    for i in range(N):
        t = i / fps_out
        while k + 1 < len(cibles) and cibles[k + 1][0] <= t:
            k += 1
        tx, ty, tz = cibles[k][1:]
        fo = [x for x in forces if x[0] <= t]
        if fo:
            tx, ty, tz = fo[-1][1:]
        cx += (tx - cx) * a; cy += (ty - cy) * a; z += (tz - z) * a
        out.append((cx, cy, z))
    return out


def fenetre(cx, cy, z, W, H, ratio):
    """rectangle source (x, y, w, h) de rapport ratio, réduit par le zoom, gardé dans l'image"""
    if ratio >= W / H:
        bw = W / z; bh = bw / ratio
    else:
        bh = H / z; bw = bh * ratio
    bw, bh = min(bw, W), min(bh, H)
    x = min(max(cx * W - bw / 2, 0), W - bw); y = min(max(cy * H - bh / 2, 0), H - bh)
    return x, y, bw, bh


def pastilles(etapes, OW, OH, couleur, vertical):
    from PIL import Image, ImageDraw, ImageFont
    from marque import contraste
    F = os.path.join(K, 'fonts', 'Poppins-Bold.ttf')
    sz = int(OW * (.05 if vertical else .024))
    f = ImageFont.truetype(F, sz)
    on = '#FFFFFF' if contraste('#FFFFFF', couleur) >= contraste('#111111', couleur) else '#111111'
    ims = []
    for i, (t, txt) in enumerate(etapes, 1):
        d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        tw = d0.textlength(txt, font=f)
        while tw > OW * .8 and sz > 18:
            sz -= 2; f = ImageFont.truetype(F, sz); tw = d0.textlength(txt, font=f)
        r = int(sz * .95); pad = int(sz * .7)
        bw, bh = int(r * 2 + pad * 3 + tw), int(r * 2 + pad * 1.2)
        im = Image.new('RGBA', (bw + 12, bh + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((6, 10, bw + 6, bh + 10), bh // 2, fill=(0, 0, 0, 70))
        d.rounded_rectangle((4, 4, bw + 4, bh + 4), bh // 2, fill=(17, 17, 17, 235))
        cx0 = 4 + pad * .6 + r; cy0 = 4 + bh / 2
        d.ellipse((cx0 - r, cy0 - r, cx0 + r, cy0 + r), fill=couleur)
        d.text((cx0, cy0), str(i), font=f, fill=on, anchor='mm')
        d.text((cx0 + r + pad, cy0), txt, font=f, fill='white', anchor='lm')
        a = np.asarray(im).astype(np.float32)
        x = (OW - im.width) // 2 if vertical else int(OW * .03)
        y = int(OH * .15) if vertical else int(OH * .04)
        ims.append((t, a, x, y))
    return ims


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--format', default='source', choices=['source', '16:9', '9:16'])
    ap.add_argument('--zoom', type=float, help='zoom maximal (1,8 pour un écran d\'ordinateur, 1,4 pour un téléphone)'); ap.add_argument('--etapes'); ap.add_argument('--marque')
    ap.add_argument('--out'); ap.add_argument('--analyse', action='store_true')
    a = ap.parse_args()
    W, H, D, fps = sonde(a.video)
    a.zoom = a.zoom or (1.4 if H > W else 1.8)
    fps_out = 30
    out = a.out or os.path.splitext(a.video)[0] + '_tuto.mp4'
    etapes, forces = lire_etapes(a.etapes)
    cibles = analyser(a.video, W, H, D, a.zoom)
    # plans lisibles
    plans, prev = [], None
    for t, cx, cy, z in cibles:
        p = 'large' if z == 1.0 else (round(cx, 2), round(cy, 2), round(z, 1))
        if p != prev:
            plans.append(f'{int(t // 60)}:{t % 60:04.1f}  ' + ('large' if z == 1.0 else f'zoom {p[0]:.2f} {p[1]:.2f} {p[2]:.1f}'))
            prev = p
    open(os.path.splitext(out)[0] + '_zooms.txt', 'w').write('\n'.join(plans) + '\n')
    print(f'{len(plans)} plans de caméra → {os.path.splitext(out)[0]}_zooms.txt')
    if a.analyse:
        return
    if a.format == '9:16':
        OW, OH = 1080, 1920
    elif a.format == '16:9':
        OW, OH = 1920, 1080
    else:
        s = 1920 / max(W, H); OW, OH = int(W * s) // 2 * 2, int(H * s) // 2 * 2
    ratio = OW / OH
    cam = lisser(cibles, forces, D, fps_out)
    m = json.load(open(a.marque)) if a.marque else {}
    couleur = (m.get('couleurs') or {}).get('primaire', '#E3262D')
    pas = pastilles(etapes, OW, OH, couleur, OH > OW)
    import cv2
    dec = subprocess.Popen([FF, '-v', 'error', '-i', a.video, '-vf', f'fps={fps_out}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(fps_out),
                            '-i', '-', '-i', a.video, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'veryfast',
                            '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                            '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                           stdin=subprocess.PIPE)
    n = W * H * 3
    # écran d'ordinateur en 9:16 : vue large = l'écran entier au centre ; plus on zoome, plus le cadre devient carré
    panneau = OH > OW and W > H
    zf = max(1.01, min(a.zoom, 1.5))
    for i in range(len(cam)):
        buf = dec.stdout.read(n)
        if len(buf) < n:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        if panneau:
            z = cam[i][2]
            k = min(1, max(0, (z - 1) / (zf - 1)))
            r = (W / H) * (1 - k) + 1.0 * k
            x, y, bw, bh = fenetre(cam[i][0], cam[i][1], z, W, H, r)
            pw, ph = OW, int(OW / r) // 2 * 2
            crop = f[int(y):int(y + bh), int(x):int(x + bw)]
            pan = cv2.resize(crop, (pw, ph), interpolation=cv2.INTER_AREA if bw > pw else cv2.INTER_CUBIC)
            fond = cv2.resize(f[:, (W - H * 9 // 16) // 2:(W + H * 9 // 16) // 2], (27, 48), interpolation=cv2.INTER_AREA)
            img = (cv2.resize(cv2.GaussianBlur(fond, (0, 0), 2), (OW, OH), interpolation=cv2.INTER_LINEAR) * .42).astype(np.uint8)
            y0 = int(OH * .47 - ph / 2)
            img[y0:y0 + ph] = pan
        else:
            x, y, bw, bh = fenetre(*cam[i], W, H, ratio)
            crop = f[int(y):int(y + bh), int(x):int(x + bw)]
            img = cv2.resize(crop, (OW, OH), interpolation=cv2.INTER_AREA if bw > OW else cv2.INTER_CUBIC)
        t = i / fps_out
        for j, (ts, pa, px, py) in enumerate(pas):
            te = pas[j + 1][0] if j + 1 < len(pas) else ts + 5
            if ts <= t < te:
                k = min(1, (t - ts) / .25, (te - t) / .25)
                hh, ww = pa.shape[:2]
                dy = int((1 - k) * 20)
                y0, x0 = py + dy, px
                reg = img[y0:y0 + hh, x0:x0 + ww].astype(np.float32)
                al = pa[:reg.shape[0], :reg.shape[1], 3:4] / 255 * k
                img = img.copy()
                img[y0:y0 + hh, x0:x0 + ww] = (reg * (1 - al) + pa[:reg.shape[0], :reg.shape[1], :3] * al).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(img).tobytes())
        if i % 90 == 0:
            print(f'\r{int(i / len(cam) * 100)} %', end='', flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()
    print(f'\nTutoriel : {out} ({OW}×{OH}, {len(etapes)} étapes, zoom max {a.zoom})')


if __name__ == '__main__':
    main()
