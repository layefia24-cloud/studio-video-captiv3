#!/usr/bin/env python3
"""Module de formation « premium » (style des modules STUDIO CAPTIV) à partir d'un enregistrement d'écran + voix.

Ce que fait le script, tout calé sur la voix :
  1. voix et image accélérées (x1,1 par défaut : plus vivant, toujours naturel) ;
  2. écran posé dans un cadre arrondi sur fond de marque, léger zoom avant différent à chaque plan,
     zoom de lecture automatique sur les téléphones, conversations et tableaux (zooms.py) ;
  3. exemples en écran partagé (« EXEMPLE FAIT AVEC LE STUDIO » + vidéo verticale dans un cadre lumineux) ;
  4. cartes animées « AU PROGRAMME », listes, « À RETENIR », « TA MISSION », cartes « MESSAGE À COPIER » ;
  5. repère de partie (« PARTIE 2 / 7 ») puis rappel discret en bas, barre de progression ;
  6. sous-titres propres (noms de marque corrigés) + fichier .srt ;
  7. son : voix + nappe musicale -20 dB + souffles discrets à l'entrée des exemples, -14 LUFS.

Usage :
  python3 module_premium.py module.json --apercu 90   # 90 premières secondes pour valider le style
  python3 module_premium.py module.json               # module complet → <sortie>.mp4 + .srt
Le module.json est décrit dans references/module-json.md ; la charte dans charte.json (même dossier).
"""
import argparse, json, os, re, subprocess, sys, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from charte import Charte, font, FB, FS
import plan_module, habillage as XR, zooms as ZM, musique

ap = argparse.ArgumentParser(); ap.add_argument('config'); ap.add_argument('--apercu', type=float, default=None)
A = ap.parse_args()
CFG = json.load(open(A.config)); BASE = os.path.dirname(os.path.abspath(A.config))
def P(p): return p if os.path.isabs(p) else os.path.join(BASE, p)
CH = Charte(P(CFG.get('charte', 'charte.json'))); XR.configurer(CH)
ACC, CREAM = CH.ACC, CH.CREAM
M = CFG['numero']; SP = float(CFG.get('vitesse', 1.1)); CLIPSP = float(CFG.get('vitesse_exemples', 1.5))
STUDIO = CFG.get('studio') or os.environ.get('STUDIO') or os.path.abspath(os.path.join(ICI, '..', '..', '..'))
W, H = 1920, 1080
PREV = A.apercu
def ff(*a): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *a], check=True)
WD = P(CFG.get('travail', f'travail/m{M}')); os.makedirs(WD + '/seg', exist_ok=True); os.makedirs(WD + '/sub', exist_ok=True)
SRC = P(CFG['source'])
TRP = P(CFG.get('transcription', f'travail/tr_m{M}.json'))
if not os.path.exists(TRP):
    subprocess.run([sys.executable, os.path.join(ICI, 'transcrire.py'), SRC, '--out', TRP], check=True)
tr = json.load(open(TRP))
LIB = {}
if CFG.get('bibliotheque'):
    lp = P(CFG['bibliotheque']); lb = os.path.dirname(lp)
    for k, v in json.load(open(lp)).items():
        LIB[k] = (v[0] if os.path.isabs(v[0]) else os.path.join(lb, v[0]), float(v[1]), v[2])
D0 = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC]))
T = D0 / SP if PREV is None else PREV

# 0. fond, cadre et masques aux couleurs de la charte
y_, x_ = np.mgrid[0:H, 0:W]
def fond(cx=.5, cy=.5):
    r = np.sqrt(((x_ - W * cx) / W) ** 2 + ((y_ - H * cy) / H) ** 2); g = np.clip(1 - r * 1.5, 0, 1) ** 1.6
    base = np.array(CH.FOND); glow = np.array(CH.HALO)
    b = base + g[..., None] * (glow - base) + np.random.default_rng(1).normal(0, 2.2, (H, W, 1))
    return Image.fromarray(np.clip(b, 0, 255).astype('uint8'))
if not os.path.exists(f'{WD}/bgc.png'):
    fond().save(f'{WD}/bgc.png')
    m_ = Image.new('L', (1600, 900), 0); ImageDraw.Draw(m_).rounded_rectangle((0, 0, 1599, 899), 22, fill=255); m_.save(f'{WD}/mask_ecran.png')
    s_ = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(s_).rounded_rectangle((150, 60, 1770, 960), 30, fill=(0, 0, 0, 190)); s_ = s_.filter(ImageFilter.GaussianBlur(30))
    ImageDraw.Draw(s_).rounded_rectangle((158, 38, 1761, 941), 24, outline=(255, 255, 255, 55), width=2); s_.save(f'{WD}/screenfx.png')

# 1. vidéo et voix accélérées
if not os.path.exists(f'{WD}/sped.mp4'):
    ff('-i', SRC, '-vf', f'setpts=PTS/{SP},fps=30', '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', f'{WD}/sped.mp4')
    ff('-i', SRC, '-vn', '-af', f'atempo={SP}', '-ac', '1', '-ar', '48000', f'{WD}/voix.wav')
# 2. plans (changements de scène)
if not os.path.exists(f'{WD}/scenes.json'):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', f'{WD}/sped.mp4', '-vf', "select='gt(scene,0.22)',showinfo", '-f', 'null', '-'], capture_output=True, text=True)
    json.dump([float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)], open(f'{WD}/scenes.json', 'w'))
cuts = json.load(open(f'{WD}/scenes.json'))
Dv = D0 / SP; b = [0.0]
for c in cuts:
    if c - b[-1] >= 2.5 and Dv - c >= 2.5: b.append(c)
b.append(Dv); scenes = []
for a, z in zip(b, b[1:]):   # découpe les plans trop longs pour garder du mouvement
    n = max(1, int((z - a) // 14)); st = (z - a) / n
    scenes += [(a + i * st, a + (i + 1) * st) for i in range(n)]
if PREV: scenes = [(a, min(z, PREV)) for a, z in scenes if a < PREV]
# 3. plans cadrés avec push-in, zoom de lecture sur les écrans
import hashlib
if not os.path.exists(f'{WD}/zooms.json'): json.dump(ZM.detect(f'{WD}/sped.mp4', cuts), open(f'{WD}/zooms.json', 'w'))
ZOOMS = json.load(open(f'{WD}/zooms.json')) if CFG.get('zooms_lecture', True) else []
segs = []
for i, (a, z) in enumerate(scenes):
    D = z - a
    z0 = [1.0, 1.05, 1.02, 1.07][i % 4]; k = min(0.035, 0.006 * D) / max(D, 0.1)
    TT = f'({a:.3f}+on/30)'; zs, xs, ys = [], [], []
    for q in ZOOMS:
        if q['b'] - 0.3 <= a or q['a'] >= z: continue
        ta = q['a'] + 0.7; p_ = f'clip(({TT}-{ta:.3f})/0.9,0,1)'; s_ = f'({p_}*{p_}*(3-2*{p_}))'
        to = q['b'] - 1.3; p2 = f'clip(({TT}-{to:.3f})/0.8,0,1)'; s_ = f'{s_}*(1-{p2}*{p2}*(3-2*{p2}))*lt({TT},{q["b"]:.3f})'
        zs.append(f"{q['Z'] - 1:.3f}*{s_}"); xs.append(f"{q['cx'] * 5 / 3 - 1600:.1f}*{s_}"); ys.append(f"{q['cy'] * 5 / 3 - 900:.1f}*{s_}")
    if zs:
        ZE = f"({z0}+{k:.6f}*on/30)*(1+{'+'.join(zs)})"
        XE = f"clip(1600+{'+'.join(xs)}-iw/zoom/2,0,iw-iw/zoom)"; YE = f"clip(900+{'+'.join(ys)}-ih/zoom/2,0,ih-ih/zoom)"
        ZE, XE, YE = (e.replace(',', '\\,') for e in (ZE, XE, YE)); tag = '_z' + hashlib.md5((ZE + XE + YE).encode()).hexdigest()[:8]
    else:
        ZE, XE, YE, tag = f'{z0}+{k:.6f}*on/30', 'iw/2-(iw/zoom/2)', 'ih/2-(ih/zoom/2)', ''
    o = f'{WD}/seg/{i:04d}_{a:.2f}_{D:.2f}{tag}.mp4'; segs.append(o)
    if os.path.exists(o): continue
    vf = (f"[3:v]scale=3200:1800:flags=lanczos,zoompan=z='{ZE}':d=1:x='{XE}':y='{YE}':s=1600x900:fps=30,format=rgba[c];"
          f"[2:v]format=gray[m];[c][m]alphamerge[cr];[0:v][1:v]overlay=0:0[bb];[bb][cr]overlay=160:40,format=yuv420p[v]")
    ff('-loop', '1', '-framerate', '30', '-i', f'{WD}/bgc.png', '-loop', '1', '-i', f'{WD}/screenfx.png', '-loop', '1', '-i', f'{WD}/mask_ecran.png',
       '-ss', f'{a:.3f}', '-t', f'{D:.3f}', '-i', f'{WD}/sped.mp4', '-filter_complex', vf, '-map', '[v]', '-t', f'{D:.3f}', '-r', '30',
       '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', o)
open(f'{WD}/segs.txt', 'w').write(''.join(f"file 'seg/{os.path.basename(s)}'\n" for s in segs))
ff('-f', 'concat', '-safe', '0', '-i', f'{WD}/segs.txt', '-c', 'copy', f'{WD}/full.mp4')
print('plans :', len(segs), flush=True)
# 4. exemples en écran partagé
SX, SY, SW, SH = 90, 200, 1200, 675; CX, CY, CW, CHh = 1370, 92, 456, 810
m_ = Image.new('L', (SW, SH), 0); ImageDraw.Draw(m_).rounded_rectangle((0, 0, SW - 1, SH - 1), 20, fill=255); m_.save(f'{WD}/mask_s.png')
m_ = Image.new('L', (CW, CHh), 0); ImageDraw.Draw(m_).rounded_rectangle((0, 0, CW - 1, CHh - 1), 32, fill=255); m_.save(f'{WD}/mask_c.png')
ins = []
for j, it in enumerate(CFG.get('inserts', [])):
    ts, key, dur = it[0], it[1], float(it[2]); leg = it[3] if len(it) > 3 else None
    a = ts / SP
    if PREV and a + dur > PREV: continue
    if key not in LIB: sys.exit(f'exemple « {key} » absent de la bibliothèque')
    path, off, lab = LIB[key]; lab = leg or lab
    fx = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.rounded_rectangle((SX, SY + 16, SX + SW, SY + SH + 26), 26, fill=(0, 0, 0, 170)); ds.rounded_rectangle((CX, CY + 16, CX + CW, CY + CHh + 26), 38, fill=(0, 0, 0, 170))
    fx.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle((CX - 4, CY - 4, CX + CW + 4, CY + CHh + 4), 36, outline=ACC + (255,), width=10)
    fx.alpha_composite(gl.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(fx)
    d.rounded_rectangle((CX - 2, CY - 2, CX + CW + 1, CY + CHh + 1), 34, outline=ACC + (255,), width=4)
    d.text((SX, 112), CH['etiquette_exemple'], font=font(FS, 24), fill=CREAM + (150,))
    d.text((SX, 140), lab, font=font(FB, 46), fill=CREAM)
    d.rounded_rectangle((SX, 188, SX + 70, 193), 3, fill=ACC)
    fx.save(f'{WD}/fx_{j}.png')
    o = f'{WD}/ins_{j}.mp4'
    fc = (f"[3:v]trim={a:.3f}:{a + dur:.3f},setpts=PTS-STARTPTS,scale={SW}:{SH},format=rgba[s];[1:v]format=gray[ms];[s][ms]alphamerge[s2];"
          f"[4:v]setpts=(PTS-STARTPTS)/{CLIPSP},fps=30,scale={CW}:{CHh}:force_original_aspect_ratio=increase,crop={CW}:{CHh},format=rgba[c];[2:v]format=gray[mc];[c][mc]alphamerge[c2];"
          f"[0:v][5:v]overlay=0:0[b0];[b0][s2]overlay={SX}:{SY}[b1];[b1][c2]overlay={CX}:'{CY}+70*pow(max(0\\,1-t/0.4)\\,3)':eval=frame,format=yuv420p[v]")
    ff('-loop', '1', '-framerate', '30', '-i', f'{WD}/bgc.png', '-loop', '1', '-i', f'{WD}/mask_s.png', '-loop', '1', '-i', f'{WD}/mask_c.png',
       '-i', f'{WD}/sped.mp4', '-stream_loop', '-1', '-ss', str(off), '-i', path, '-loop', '1', '-framerate', '30', '-i', f'{WD}/fx_{j}.png',
       '-filter_complex', fc, '-map', '[v]', '-t', f'{dur:.3f}', '-r', '30', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', o)
    ins.append((o, a, dur))
# 5. sous-titres (texte transcrit, noms de marque corrigés)
FSUB = font(FS, 40)
def png_sub(txt, out):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(txt, font=FSUB); cx, cy = W / 2, 1012
    d.rounded_rectangle((cx - w / 2 - 28, cy - 34, cx + w / 2 + 28, cy + 34), 34, fill=CH.FOND + (200,))
    d.text((cx, cy), txt, font=FSUB, fill=CREAM, anchor='mm'); im.save(out)
FIX = [(r'\bCloud Code\b', 'Claude Code'), (r'\bCloud\b', 'Claude'), (r'\bouc\b', 'hook')] + [tuple(x) for x in CFG.get('corrections', [])]
def fixt(t):
    for a, b_ in FIX: t = re.sub(a, b_, t)
    return t
subs = []
for s in tr:
    ws = [(a / SP, e / SP, t.strip()) for a, e, t in s['w'] if t.strip()]
    cur = []
    for w_ in ws:
        cur.append(w_); txt = ' '.join(x[2] for x in cur)
        if len(cur) >= 7 or len(txt) > 40 or (re.search(r'[,:;.?!]$', w_[2]) and len(cur) >= 3):
            subs.append((txt, cur[0][0], cur[-1][1])); cur = []
    if cur:
        if subs and len(cur) <= 2 and subs[-1][2] > cur[0][0] - 0.4 and len(subs[-1][0] + ' ' + ' '.join(x[2] for x in cur)) <= 48:
            t0 = subs.pop(); subs.append((t0[0] + ' ' + ' '.join(x[2] for x in cur), t0[1], cur[-1][1]))
        else: subs.append((' '.join(x[2] for x in cur), cur[0][0], cur[-1][1]))
subs = [(t, a, min(e + 0.25, subs[i + 1][1] if i + 1 < len(subs) else e + 0.25)) for i, (t, a, e) in enumerate(subs)]
subs = [(fixt(t), a, e) for t, a, e in subs]
OUT = P(CFG.get('sortie', f'Module_{M}_premium.mp4'))
if not PREV:
    def ts_(t): h, r = divmod(t, 3600); mi, s = divmod(r, 60); return f'{int(h):02d}:{int(mi):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}'
    open(os.path.splitext(OUT)[0] + '.srt', 'w').write(''.join(f'{i}\n{ts_(a)} --> {ts_(e)}\n{t}\n\n' for i, (t, a, e) in enumerate(subs, 1)))
if PREV: subs = [s for s in subs if s[2] < PREV]
Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(f'{WD}/sub/vide.png')
L_, t = [], 0.0
for j, (txt, a, e) in enumerate(subs):
    a = max(a, t)
    if a > t + 0.01: L_.append(('vide.png', a - t))
    png_sub(txt, f'{WD}/sub/{j:04d}.png'); L_.append((f'{j:04d}.png', e - a)); t = e
L_.append(('vide.png', T - t + 1))
open(f'{WD}/sub/liste.txt', 'w').write(''.join(f"file '{f}'\nduration {d:.3f}\n" for f, d in L_) + "file 'vide.png'\n")
# 5b. habillage pédagogique
os.makedirs(f'{WD}/x', exist_ok=True)
PL = plan_module.plan(CFG, tr, SP)
if PL['errs']: sys.exit(f'ancres introuvables (corrige module.json, voir la transcription .txt) : {PL["errs"]}')
cards = []
for k, c in enumerate(PL['cards']):
    if PREV and c['b'] > PREV: continue
    o = f'{WD}/x/card_{k}.mp4'; D = c['b'] - c['a']
    XR.render_card(c, D, f'{WD}/bgc.png', M, o); cards.append((o, c['a'], D))
prm = []
for k, p in enumerate(PL['prompts']):
    if PREV and p['a'] + p['d'] > PREV: continue
    o = f'{WD}/x/prompt_{k}.png'; x, y = XR.prompt_png(p, o); prm.append((o, p['a'], p['d'], x, y))
ch = PL['chaps']; nC = len(ch); LC, t = [], 0.0
Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(f'{WD}/x/vide.png')
for k, (title, a) in enumerate(ch):
    XR.chapter_pngs(k + 1, nC, title, f'{WD}/x/chb_{k}.png', f'{WD}/x/chs_{k}.png')
    if a > t: LC.append(('vide.png' if k == 0 else f'chs_{k - 1}.png', a - t))
    nxt = ch[k + 1][1] if k + 1 < nC else T + 1
    big = min(3.5, nxt - a); LC.append((f'chb_{k}.png', big)); t = a + big
    if nxt > t: LC.append((f'chs_{k}.png', min(nxt, T + 1) - t)); t = min(nxt, T + 1)
if t < T + 1: LC.append(('vide.png', T + 1 - t))
def _chunks(L, mx=0.5):
    out = []
    for f, d in L:
        while d > mx + 1e-6: out.append((f, mx)); d -= mx
        if d > 1e-6: out.append((f, d))
    return out
open(f'{WD}/x/chap.txt', 'w').write(''.join(f"file '{f}'\nduration {d:.3f}\n" for f, d in _chunks(LC)) + "file 'vide.png'\n")
XR.bar_pngs(f'{WD}/x/track.png', f'{WD}/x/bar.png')
print('habillage :', len(cards), 'cartes,', len(prm), 'messages,', nC, 'parties', flush=True)
# 6. passe finale image
a_ = ['-i', f'{WD}/full.mp4']; fc = ''; last = '[0:v]'; n_ = 0
for o, a, dur in ins + cards:
    n_ += 1; a_ += ['-itsoffset', f'{a:.3f}', '-i', o]
    fc += (f"[{n_}:v]format=rgba,fade=in:st={a:.3f}:d=0.35:alpha=1,fade=out:st={a + dur - 0.35:.3f}:d=0.35:alpha=1[i{n_}];"
           f"{last}[i{n_}]overlay=0:0:eof_action=pass:enable='between(t,{a:.3f},{a + dur:.3f})'[o{n_}];"); last = f'[o{n_}]'
for o, a, dur, x, y in prm:
    n_ += 1; a_ += ['-loop', '1', '-framerate', '30', '-t', f'{dur:.3f}', '-itsoffset', f'{a:.3f}', '-i', o]
    fc += (f"[{n_}:v]format=rgba,fade=in:st={a:.3f}:d=0.3:alpha=1,fade=out:st={a + dur - 0.4:.3f}:d=0.4:alpha=1[i{n_}];"
           f"{last}[i{n_}]overlay=x='{x}+900*pow(max(0\\,1-(t-{a:.3f})/0.45)\\,3)':y={y}:eval=frame:eof_action=pass:enable='between(t,{a:.3f},{a + dur:.3f})'[o{n_}];"); last = f'[o{n_}]'
n_ += 1; a_ += ['-f', 'concat', '-safe', '0', '-i', f'{WD}/x/chap.txt']
fc += f"[{n_}:v]fps=30,format=rgba[chp];{last}[chp]overlay=0:0:eof_action=pass[oc];"; last = '[oc]'
n_ += 1; a_ += ['-loop', '1', '-framerate', '30', '-i', f'{WD}/x/track.png']
n_ += 1; a_ += ['-loop', '1', '-framerate', '30', '-i', f'{WD}/x/bar.png']
fc += f"{last}[{n_ - 1}:v]overlay=0:1074:shortest=1[ot];[ot][{n_}:v]overlay=x='-w+w*t/{T:.3f}':y=1074:eval=frame:shortest=1[ob];"; last = '[ob]'
nS = n_ + 1; a_ += ['-f', 'concat', '-safe', '0', '-i', f'{WD}/sub/liste.txt']
fc += f'[{nS}:v]fps=30,format=rgba[st];{last}[st]overlay=0:0:shortest=1,format=yuv420p[v]'
ff(*a_, '-filter_complex', fc, '-map', '[v]', '-t', f'{T:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', f'{WD}/image.mp4')
# 7. son : voix + musique + souffles à l'entrée et à la sortie des exemples
vo, sr = sf.read(f'{WD}/voix.wav', dtype='float32'); vo = vo[:int(T * sr)]
sf.write(f'{WD}/voix_t.wav', vo, sr)
musique.generer(T + 3, f'{WD}/musique.wav')
audio_py = os.path.join(STUDIO, 'scripts', 'audio.py')
if os.path.exists(audio_py):
    subprocess.run([sys.executable, audio_py, f'{WD}/voix_t.wav', '--musique', f'{WD}/musique.wav', '--out', f'{WD}/mix.wav'], check=True)
else:   # sans le studio : mélange simple, musique 20 dB sous la voix
    mu, _ = sf.read(f'{WD}/musique.wav', dtype='float32'); v2 = np.stack([vo, vo], 1) if vo.ndim == 1 else vo
    mu = mu[:len(v2)]; v2[:len(mu)] += mu * 0.1 * np.abs(v2).max() / max(1e-6, np.abs(mu).max())
    sf.write(f'{WD}/mix.wav', v2 / max(1e-6, np.abs(v2).max()) * 0.89, sr)
mx, mr = sf.read(f'{WD}/mix.wav', dtype='float32')
if mx.ndim == 1: mx = np.stack([mx, mx], 1)
zp = os.path.join(STUDIO, 'outils/video-agent-skills/skills/short-editing/assets/sfx/zhhh.mp3')
if os.path.exists(zp):
    if not os.path.exists(f'{WD}/zhhh.wav'): ff('-i', zp, '-ac', '2', '-ar', str(mr), f'{WD}/zhhh.wav')
    z, _ = sf.read(f'{WD}/zhhh.wav', dtype='float32')
else:   # souffle synthétique
    tt = np.arange(int(0.5 * mr)) / mr; nz = np.random.default_rng(0).normal(0, 1, len(tt)) * np.sin(np.pi * tt / 0.5) ** 2
    z = np.stack([nz, nz], 1)
z = z / max(1e-6, np.abs(z).max()) * 0.14
for _, a, dur in ins:
    for tw in (a - 0.2, a + dur - 0.3):
        i0 = int(max(0, tw) * mr); i1 = min(len(mx), i0 + len(z)); mx[i0:i1] += z[:i1 - i0]
sf.write(f'{WD}/mix_sfx.wav', np.clip(mx, -0.98, 0.98), mr)
OUT = OUT if not PREV else f'{WD}/apercu.mp4'
ff('-i', f'{WD}/image.mp4', '-i', f'{WD}/mix_sfx.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT)
print('écrit', OUT, round(T, 1), 's')
