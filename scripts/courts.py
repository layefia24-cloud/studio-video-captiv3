#!/usr/bin/env python3
"""Une vidéo longue (live, podcast, interview, webinaire, formation) → plusieurs courts verticaux prêts à publier.

  1) python3 courts.py transcrire long.mp4 [--out courts] [--lang fr] [--modele small]
     → courts/mots.json (mots minutés), courts/transcription.txt (une phrase par ligne, avec l'heure)
       et courts/candidats.md (passages de 20 à 60 s classés par un repère : chiffres, questions,
       erreurs, conseils, contre-pieds). Lis toute la transcription : le repère aide, il ne choisit pas.
  2) écris courts/moments.json (un objet par court, 5 à 10 en général) :
       [{"nom": "erreur_prix", "de": "12:04.5", "a": "12:52", "titre": "L'erreur qui tue tes ventes"}, …]
     "titre" = le hook écrit à l'écran les 3 premières secondes (3 à 7 mots). Commence sur une phrase forte
     (pas « alors », « euh », « donc »), finis sur une phrase complète. Montre la liste avant de fabriquer.
  3) python3 courts.py fabriquer long.mp4 courts/moments.json [--marque marque.json] [--pauses 0.35]
       [--centre auto|0.5] [--sans-titre] [--sans-sous-titres]
     → courts/<nom>.mp4 (1080×1920), courts/<nom>.srt, et courts/planche_<nom>.jpg pour la revue.

Pour chaque court : coupe aux mots, pauses de plus de 0,35 s retirées, cadrage vertical sur le visage
(détecté toutes les 0,5 s, position médiane, pas de saut), sous-titres mot à mot à la couleur de la marque
(au-dessus de la zone de l'interface), titre en haut pendant les 3 premières secondes, son à -14 LUFS.
Ensuite : revue complète comme pour toute vidéo, puis livrer.py pour les autres formats.
"""
import argparse, json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import FF
K = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(K, 'fonts')


def sonde(v):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-show_entries', 'format=duration', '-of', 'json', v], capture_output=True, text=True)
    j = json.loads(o.stdout)
    return j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])


def hms(s):
    return f'{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{s % 60:04.1f}'


def secondes(x):
    if isinstance(x, (int, float)):
        return float(x)
    p = [float(v) for v in str(x).replace(',', '.').split(':')]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p)))


# ---------- 1. transcription ----------
MOTS_FORTS = re.compile(r"\b(erreur|secret|personne ne|jamais|toujours|arrête|stop|vérité|problème|astuce|conseil|"
                        r"voilà pourquoi|le plus|première|premier|exemple|résultat|j'ai appris|leçon|piège|"
                        r"gratuit|argent|clients?|ventes?|million|mille|pourcent|%)\b", re.I)


def transcrire(a):
    os.makedirs(a.out, exist_ok=True)
    from faster_whisper import WhisperModel
    import numpy as np
    raw = subprocess.run([FF, '-v', 'error', '-i', a.video, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                         capture_output=True, check=True).stdout
    m = WhisperModel(a.modele, device='cpu', compute_type='int8')
    seg, _ = m.transcribe(np.frombuffer(raw, np.float32), language=a.lang, word_timestamps=True, vad_filter=True)
    W, phrases = [], []
    for s in seg:
        for w in s.words:
            t = w.word.strip()
            if not t:
                continue
            if W and (t.startswith("'") or t.startswith('-')):
                W[-1][0] += t; W[-1][2] = round(w.end, 2)
            else:
                W.append([t, round(w.start, 2), round(w.end, 2)])
        print(f'\r{hms(s.end)}', end='', flush=True)
    print()
    json.dump(W, open(os.path.join(a.out, 'mots.json'), 'w'), ensure_ascii=False)
    # phrases
    cur = []
    for w in W:
        cur.append(w)
        if re.search(r'[.!?…]$', w[0]) or (len(cur) > 40):
            phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)
    with open(os.path.join(a.out, 'transcription.txt'), 'w') as f:
        for p in phrases:
            f.write(f"[{hms(p[0][1])}] {' '.join(x[0] for x in p)}\n")
    # candidats : fenêtres de phrases entre 20 et 60 s
    cands = []
    for i in range(len(phrases)):
        txt, n = [], 0
        for j in range(i, len(phrases)):
            d = phrases[j][-1][2] - phrases[i][0][1]
            if d > 60:
                break
            txt.append(' '.join(x[0] for x in phrases[j]))
            if d >= 20:
                t = ' '.join(txt)
                first = ' '.join(x[0] for x in phrases[i])
                sc = (len(MOTS_FORTS.findall(t)) * 2 + len(re.findall(r'\d', t)) + t.count('?') * 2
                      + (3 if MOTS_FORTS.search(first) or '?' in first else 0)
                      - (3 if re.match(r"(?i)(alors|euh|donc|et|mais|bon)\b", first) else 0)
                      + (2 if 25 <= d <= 45 else 0))
                cands.append((sc, phrases[i][0][1], phrases[j][-1][2], first, t))
    cands.sort(key=lambda c: -c[0])
    pris = []
    for c in cands:
        if all(c[2] <= p[1] or c[1] >= p[2] for p in pris):
            pris.append(c)
        if len(pris) >= 15:
            break
    with open(os.path.join(a.out, 'candidats.md'), 'w') as f:
        f.write('# Passages candidats (repère automatique : à relire, pas à prendre tels quels)\n\n')
        for k, (sc, s, e, first, t) in enumerate(sorted(pris, key=lambda c: c[1]), 1):
            f.write(f'## {k}. {hms(s)} → {hms(e)} ({e - s:.0f} s, repère {sc})\n**Début :** {first}\n\n{t}\n\n')
    print(f'{len(W)} mots, {len(phrases)} phrases → {a.out}/transcription.txt, candidats.md ({len(pris)} passages)')


# ---------- 2. fabrication ----------
def visage_x(video, de, a_, W, H):
    """centre horizontal du visage (fraction), médiane sur le passage ; 0,5 si aucun visage"""
    import cv2, numpy as np
    casc = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml'))
    w = 640; h = round(H * w / W)
    raw = subprocess.run([FF, '-v', 'error', '-ss', str(de), '-t', str(a_ - de), '-i', video, '-vf', f'fps=2,scale={w}:{h}',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    xs = []
    for i in range(len(raw) // (w * h)):
        g = np.frombuffer(raw[i * w * h:(i + 1) * w * h], np.uint8).reshape(h, w)
        f = casc.detectMultiScale(g, 1.15, 5, minSize=(w // 14, w // 14))
        if len(f):
            x, y, fw, fh = max(f, key=lambda r: r[2] * r[3])
            xs.append((x + fw / 2) / w)
    if xs:
        return float(np.median(xs)), len(xs)
    # pas de visage : on suit la zone où l'image vit (colonnes qui changent le plus), pas le centre
    fr = np.frombuffer(raw[:(len(raw) // (w * h)) * w * h], np.uint8).reshape(-1, h, w).astype(np.float32)
    if len(fr) < 2:
        return .5, 0
    act = fr.std(axis=0).mean(axis=0)
    cw = int(h * 9 / 16)
    cs = np.convolve(act, np.ones(cw), 'valid')
    return float((cs.argmax() + cw / 2) / w), -1


def garder(W, de, a_, pause):
    """segments à garder (pauses > pause retirées) et mots recalés sur le nouveau temps"""
    mots = [w for w in W if w[1] >= de - .05 and w[2] <= a_ + .05]
    if not mots:
        return [(de, a_)], []
    segs, s0, prev = [], max(de, mots[0][1] - .08), mots[0][2]
    for w in mots[1:]:
        if w[1] - prev > pause:
            segs.append((s0, prev + .12)); s0 = w[1] - .08
        prev = w[2]
    segs.append((s0, min(a_, prev + .25)))
    new, off, k = [], 0.0, 0
    for s, e in segs:
        while k < len(mots) and mots[k][1] < e:
            new.append([mots[k][0], round(mots[k][1] - s + off, 3), round(min(mots[k][2], e) - s + off, 3)]); k += 1
        off += e - s
    return segs, new


def ass(mots, titre, couleur, out, W=1080, H=1920, sous_titres=True):
    """sous-titres mot à mot (le mot dit en couleur, 3 mots à la fois) + titre en haut 3 s"""
    def c(h):  # #RRGGBB → &H00BBGGRR
        return f'&H00{h[5:7]}{h[3:5]}{h[1:3]}'.upper()

    def t(s):
        return f'{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}'
    L = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', 'WrapStyle: 0', '',
         '[V4+ Styles]',
         'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, '
         'Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
         # sous-titres centrés vers 66 % de la hauteur : au-dessus de la zone du bas de Reels/TikTok
         f'Style: Sub,Poppins,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,5,60,60,0',
         f'Style: Titre,Poppins,84,&H00111111,&H00111111,{c(couleur)},&H00000000,-1,0,0,0,100,100,0,0,3,22,0,8,90,90,{int(H * .14)}',
         '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    if titre:
        L.append(f'Dialogue: 1,{t(0)},{t(3.0)},Titre,,0,0,0,,{{\\fad(150,200)}}{titre}')
    if sous_titres:
        groupes, g = [], []
        for w in mots:
            if g and (len(g) >= 3 or w[1] - g[-1][2] > .5 or re.search(r'[.!?,;:]$', g[-1][0])):
                groupes.append(g); g = []
            g.append(w)
        if g:
            groupes.append(g)
        y = int(H * .66)
        for gi, g in enumerate(groupes):
            fin_g = groupes[gi + 1][0][1] if gi + 1 < len(groupes) else g[-1][2] + .4
            fin_g = min(fin_g, g[-1][2] + .6)
            for k, w in enumerate(g):
                s = w[1] if k else g[0][1]
                e = g[k + 1][1] if k + 1 < len(g) else fin_g
                txt = ' '.join((f'{{\\c{c(couleur)}}}{x[0]}{{\\c&H00FFFFFF&}}' if j == k else x[0]) for j, x in enumerate(g))
                L.append(f'Dialogue: 0,{t(s)},{t(max(e, s + .05))},Sub,,0,0,0,,{{\\pos({W // 2},{y})}}{txt}')
    open(out, 'w').write('\n'.join(L) + '\n')


def fabriquer(a):
    W, H, D = sonde(a.video)
    M = json.load(open(a.moments))
    mots_all = json.load(open(os.path.join(os.path.dirname(os.path.abspath(a.moments)), 'mots.json')))
    marque = json.load(open(a.marque)) if a.marque else {}
    couleur = (marque.get('couleurs') or {}).get('primaire', '#FFD400')
    from marque import lisible
    couleur = lisible([couleur, (marque.get('couleurs') or {}).get('accent')], ['#111111', '#FFFFFF'], 2.0) \
        if couleur else '#FFD400'
    out = os.path.dirname(os.path.abspath(a.moments))
    from srt import ecrire as ecrire_srt
    for m in M:
        de, a_ = secondes(m['de']), min(D, secondes(m['a']))
        nom = re.sub(r'[^a-z0-9_-]+', '_', m.get('nom', f'court_{de:.0f}').lower())
        segs, mots = garder(mots_all, de, a_, a.pauses)
        # cadrage 9:16
        if abs(W / H - 9 / 16) < .02:
            crop = f'scale=1080:1920'
            info = 'déjà vertical'
        else:
            cw = round(H * 9 / 16 / 2) * 2
            if a.centre == 'auto':
                cx, n = visage_x(a.video, de, a_, W, H); info = f'visage {cx:.2f} ({n} détections)' if n > 0 else f'aucun visage : zone qui bouge {cx:.2f}'
            else:
                cx = float(a.centre); info = f'centre {cx:.2f}'
            x0 = int(max(0, min(W - cw, cx * W - cw / 2)))
            crop = f'crop={cw}:{H}:{x0}:0,scale=1080:1920'
        tmp = tempfile.mkdtemp()
        # concat des segments gardés
        fc, n = [], len(segs)
        for i, (s, e) in enumerate(segs):
            fc.append(f'[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS[a{i}]')
        fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[vc][ac]')
        assf = os.path.join(tmp, 's.ass')
        ass(mots, '' if a.sans_titre else m.get('titre', ''), couleur, assf, sous_titres=not a.sans_sous_titres)
        fc.append(f'[vc]{crop},setsar=1,ass={assf}:fontsdir={FONTS}[v]')
        brut = os.path.join(tmp, 'brut.mp4')
        # -ss avant -i décale les temps : on retire le décalage dans les trims
        off = max(0, de - 1)
        fc2 = [x.replace(f'trim={s:.3f}:{e:.3f}', f'trim={s - off:.3f}:{e - off:.3f}') for x, (s, e) in zip(fc[:n], segs)] + fc[n:]
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{off:.3f}', '-i', a.video, '-filter_complex', ';'.join(fc2),
                        '-map', '[v]', '-map', '[ac]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-r', '30', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                        '-color_trc', 'bt709', '-c:a', 'pcm_s16le', brut], check=True)
        son = os.path.join(tmp, 'son.wav')
        subprocess.run([sys.executable, os.path.join(K, 'audio.py'), brut, '--out', son], capture_output=True, check=True)
        dst = os.path.join(out, f'{nom}.mp4')
        subprocess.run([FF, '-v', 'error', '-y', '-i', brut, '-i', son, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', dst], check=True)
        ecrire_srt(mots, os.path.join(out, nom))
        dur = sum(e - s for s, e in segs)
        # planche de revue : 2 images par seconde
        subprocess.run([FF, '-v', 'error', '-y', '-i', dst, '-vf', 'fps=2,scale=150:-1,tile=12x' + str(max(1, int(dur * 2 / 12) + 1)),
                        '-frames:v', '1', os.path.join(out, f'planche_{nom}.jpg')])
        print(f'✓ {nom}.mp4 : {hms(de)} → {hms(a_)}, {dur:.1f} s après {len(segs) - 1} pauses retirées ({a_ - de - dur:.1f} s), {info}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('transcrire'); q.add_argument('video'); q.add_argument('--out', default='courts')
    q.add_argument('--lang', default='fr'); q.add_argument('--modele', default='small')
    q = sp.add_parser('fabriquer'); q.add_argument('video'); q.add_argument('moments'); q.add_argument('--marque')
    q.add_argument('--pauses', type=float, default=.35); q.add_argument('--centre', default='auto')
    q.add_argument('--sans-titre', action='store_true'); q.add_argument('--sans-sous-titres', action='store_true')
    a = ap.parse_args()
    transcrire(a) if a.cmd == 'transcrire' else fabriquer(a)
