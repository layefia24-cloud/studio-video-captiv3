#!/usr/bin/env python3
"""Une vidéo, tous les formats : 9:16 (Reels, TikTok, Shorts, statut), 4:5 (fil et pubs), 1:1, 16:9 (YouTube, LinkedIn).

  python3 formats.py video.mp4 --vers 4:5,1:1,16:9 [--marque marque.json] [--titre "Le hook"] [--cta "Commente SKILLS"]
  python3 formats.py video.mp4 --vers 4:5 --config proj/skills.json --moteur dyn --audio proj/son_skills.wav
  → video_4x5.mp4, video_1x1.mp4, video_16x9.mp4 + une image d'aperçu par format (video_<f>_apercu.jpg)

Deux façons de faire, choisies format par format :
- **rendu natif** (avec --config et --audio) : le moteur refait la vidéo à la nouvelle taille, les éléments
  se replacent. Utilisé là où les moteurs le font bien : engine.html en 4:5 et 1:1, dyn.html en 4:5.
- **cadre** (sinon) : la vidéo entière, sans rien couper, posée sur son propre fond flouté et assombri,
  avec un liseré à la couleur de la marque ; dans la place libre, le titre (--titre), l'appel (--cta)
  et le @compte de la marque. `--mode recadre --centre 0.4` coupe au lieu d'encadrer (vidéo face caméra
  16:9 → 9:16 : garder le visage).
Regarde toujours les aperçus (texte coupé, visage hors cadre) avant de livrer.
"""
import argparse, json, os, subprocess, sys, tempfile, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import FF

K = os.path.dirname(os.path.abspath(__file__))
TAILLES = {'9:16': (1080, 1920), '4:5': (1080, 1350), '1:1': (1080, 1080), '16:9': (1920, 1080)}
NATIF = {'engine': {'4:5', '1:1', '9:16'}, 'dyn': {'4:5', '9:16'}}
POLICE = os.path.join(K, 'fonts', 'Poppins-Bold.ttf')


def sonde(v):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-show_entries', 'format=duration', '-of', 'json', v], capture_output=True, text=True)
    j = json.loads(o.stdout)
    return j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])


def habillage(W, H, fx, fy, fw, fh, couleur, titre, cta, handle, path):
    """PNG transparent : liseré autour de la vidéo + textes dans la place libre"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    e = 6
    d.rounded_rectangle([fx - e, fy - e, fx + fw + e - 1, fy + fh + e - 1], radius=18, outline=couleur, width=e)

    from marque import contraste
    encre = lambda fond: '#FFFFFF' if contraste('#FFFFFF', fond) >= contraste('#111111', fond) else '#111111'

    def bloc(txt, x0, y0, x1, y1, taille, fond=None):
        if not txt or x1 - x0 < 260:
            return False
        for t in range(taille, 21, -2):
            f = ImageFont.truetype(POLICE, t)
            mots, lignes = txt.split(), ['']
            for mo in mots:
                essai = (lignes[-1] + ' ' + mo).strip()
                if d.textlength(essai, font=f) <= x1 - x0 - (t if fond else 0) or not lignes[-1]:
                    lignes[-1] = essai
                else:
                    lignes.append(mo)
            hl = t * 1.25
            if len(lignes) * hl <= (y1 - y0) and all(d.textlength(l, font=f) <= x1 - x0 - (t if fond else 0) for l in lignes):
                break
        else:
            return False
        y = (y0 + y1) / 2 - (len(lignes) - 1) * hl / 2
        for l in lignes:
            w = d.textlength(l, font=f)
            cx = (x0 + x1) / 2
            if fond:
                d.rounded_rectangle([cx - w / 2 - t * .55, y - t * .78, cx + w / 2 + t * .55, y + t * .78], radius=t * .78, fill=fond)
            d.text((cx, y), l, font=f, fill=encre(fond) if fond else '#FFFFFF', anchor='mm')
            y += hl
        return True

    m = 40
    if fx > 120:  # place à gauche et à droite
        bloc(titre, m, H * .18, fx - m, H * .7, 72)
        bloc(cta, fx + fw + m, H * .3, W - m, H * .6, 60, couleur)
        bloc(handle, fx + fw + m, H * .75, W - m, H * .88, 40)
    elif fy > 120:  # place en haut et en bas
        bloc(titre, m, m, W - m, fy - m * .6, 72)
        bas = H - (fy + fh)
        if cta and handle and bas > 200:
            bloc(cta, m, fy + fh + m * .6, W - m, fy + fh + bas * .62, 56, couleur)
            bloc(handle, m, fy + fh + bas * .62, W - m, H - m * .6, 36)
        else:
            bloc(cta or handle, m, fy + fh + m * .6, W - m, H - m * .6, 52, couleur if cta else None)
    im.save(path)


def cadre(src, dst, W, H, couleur, titre, cta, handle, mode, centre):
    sw, sh, _ = sonde(src)
    if mode == 'recadre':
        # on coupe : la vidéo remplit tout ; centre = position du centre de la fenêtre (0 = haut/gauche, 1 = bas/droite)
        sc = max(W / sw, H / sh)
        nw, nh = round(sw * sc / 2) * 2, round(sh * sc / 2) * 2
        cx = round(max(0, min(nw - W, nw * centre - W / 2))) if nw > W else 0
        cy = round(max(0, min(nh - H, nh * centre - H / 2))) if nh > H else 0
        vf = f'scale={nw}:{nh},crop={W}:{H}:{cx}:{cy},setsar=1'
        cmd = [FF, '-v', 'error', '-y', '-i', src, '-vf', vf]
    else:
        marge = .9 if (titre or cta or handle) else 1.0
        sc = min(W / sw, H / sh) * (marge if abs(W / H - sw / sh) < .3 else 1)
        if abs(W / H - sw / sh) >= .3:
            sc = min(W / sw, H / sh)
            # vertical dans du large (ou l'inverse) : on garde un peu d'air pour le liseré
            sc *= .94
        fw, fh = round(sw * sc / 2) * 2, round(sh * sc / 2) * 2
        fx, fy = (W - fw) // 2, (H - fh) // 2
        png = tempfile.mktemp(suffix='.png')
        habillage(W, H, fx, fy, fw, fh, couleur, titre, cta, handle, png)
        fc = (f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:3,'
              f'eq=brightness=-0.28:saturation=0.8[bg];[0:v]scale={fw}:{fh}[fg];'
              f'[bg][fg]overlay={fx}:{fy}[v1];[v1][1:v]overlay=0:0,setsar=1[v]')
        cmd = [FF, '-v', 'error', '-y', '-i', src, '-loop', '1', '-i', png, '-filter_complex', fc, '-map', '[v]',
               '-map', '0:a?', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', dst]
    subprocess.run(cmd, check=True)


def natif(cfg_path, moteur, audio, dst, W, H):
    cfg = json.load(open(cfg_path))
    cfg['width'], cfg['height'] = W, H
    d = os.path.dirname(os.path.abspath(cfg_path))
    tmp = os.path.join(d, f'_format_{W}x{H}.json')
    json.dump(cfg, open(tmp, 'w'), ensure_ascii=False)
    eng = 'dyn.html' if moteur == 'dyn' else 'engine.html'
    subprocess.run(['node', os.path.join(K, 'render.mjs'), '--engine', eng, '--config', os.path.basename(tmp),
                    '--out', os.path.abspath(dst), '--audio', os.path.abspath(audio)], cwd=d, check=True,
                   stdout=subprocess.DEVNULL)
    os.remove(tmp)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--vers', default='4:5,1:1,16:9')
    ap.add_argument('--marque'); ap.add_argument('--titre', default=''); ap.add_argument('--cta', default='')
    ap.add_argument('--config'); ap.add_argument('--moteur', choices=['engine', 'dyn']); ap.add_argument('--audio')
    ap.add_argument('--mode', choices=['cadre', 'recadre'], default='cadre'); ap.add_argument('--centre', type=float, default=.5)
    ap.add_argument('--dossier'); ap.add_argument('--base', help='nom des fichiers (sinon celui de la vidéo)')
    a = ap.parse_args()
    m = json.load(open(a.marque)) if a.marque else {}
    couleur = (m.get('couleurs') or {}).get('primaire', '#FFFFFF')
    handle = m.get('handle', '')
    base = a.base or os.path.splitext(os.path.basename(a.video))[0]
    dossier = a.dossier or os.path.dirname(os.path.abspath(a.video))
    os.makedirs(dossier, exist_ok=True)
    moteur = a.moteur
    if a.config and not moteur:
        moteur = 'dyn' if 'beats' in json.load(open(a.config)) else 'engine'
    sw, sh, _ = sonde(a.video)
    for f in [x.strip() for x in a.vers.split(',') if x.strip()]:
        if f not in TAILLES:
            print(f'✗ format inconnu : {f} (choix : {", ".join(TAILLES)})'); continue
        W, H = TAILLES[f]
        dst = os.path.join(dossier, f'{base}_{f.replace(":", "x")}.mp4')
        if (sw, sh) == (W, H):
            print(f'= {f} : la vidéo est déjà à ce format'); continue
        if a.config and a.audio and f in NATIF.get(moteur, ()):
            natif(a.config, moteur, a.audio, dst, W, H); how = f'rendu natif ({moteur})'
        else:
            cadre(a.video, dst, W, H, couleur, a.titre, a.cta, handle, a.mode, a.centre); how = a.mode
        _, _, dur = sonde(dst)
        ap_ = dst.replace('.mp4', '_apercu.jpg')
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{dur * .4:.2f}', '-i', dst, '-frames:v', '1', ap_])
        print(f'✓ {f} {W}×{H} ({how}) → {dst}  · aperçu {ap_}')


if __name__ == '__main__':
    main()
