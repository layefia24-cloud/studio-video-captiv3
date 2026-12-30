#!/usr/bin/env python3
"""Rendu d'une vidéo dynamique dans un compte Claude gratuit, où une commande trop longue est coupée.
Même travail que dyn_rendu.sh (son, bruitages, vidéo, contrôle qa.py, planches), mais la vidéo est faite par morceaux
de 3 s gardés sur le disque : si la commande s'arrête, relance EXACTEMENT la même, elle reprend où elle en était.

  python3 rendu_gratuit.py <dossier> <nom> [--budget 100]
<dossier>/<nom>/ : voix_finale.wav (facultatif), voix.txt, work/words.json, build.py ; <dossier>/proj/ : images citées, et mascotte/ si la personne a son personnage.
Sortie : proj/<nom>.mp4 et proj/planche_<nom>_N.jpg (4 images par seconde, à regarder toutes)."""
import argparse, glob, hashlib, json, math, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('dossier'); ap.add_argument('nom'); ap.add_argument('--budget', type=int, default=100, help='secondes de rendu par commande')
o = ap.parse_args(); K = os.path.dirname(os.path.abspath(__file__)); d = os.path.abspath(o.dossier); n = o.nom; T0 = time.time()
os.environ['PATH'] = os.path.expanduser('~/.local/bin') + ':' + os.environ['PATH']; PY = sys.executable
def run(c, **k):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f'✗ {os.path.basename(str(c[1]))} : {(r.stderr or r.stdout)[-900:]}')
    return r.stdout
P = f'{d}/proj'; os.makedirs(P, exist_ok=True)
if not os.path.exists(f'{d}/{n}/build.py') and os.path.exists(f'{d}/{n}/config.json'):      # styles écrits en config.json (Douceur, Papier) : pas besoin de build.py
    open(f'{d}/{n}/build.py', 'w').write(f"import shutil, subprocess, sys\nshutil.copy('config.json', '../proj/{n}.json')\nsubprocess.run([sys.executable, {K + '/motion_sfx.py'!r}, 'config.json', '--out', '../proj/{n}_sfx.json'], check=True)\n")
print(run([PY, 'build.py'], cwd=f'{d}/{n}').strip()); os.chdir(P)
cfg = json.load(open(f'{n}.json')); D = cfg['duration']
ENG = cfg.get('engine') or ('dyn.html' if 'beats' in cfg else 'engine.html')  # engine.html (styles Douceur et Papier), dyn.html, cine.html (famille C), affiche.html (famille D) ou studio.html (famille K)
L, H = cfg.get('width', 1080), cfg.get('height', 1920); FMT = {(1920, 1080): '16:9', (1080, 1920): '9:16', (1080, 1350): '4:5', (1080, 1080): ''}.get((L, H), ''); LONG = L > H
manque = [x for x in {v for b in cfg.get('beats', []) for w in b.get('w', []) for v in (w.get('src'), w.get('img'), w.get('a'), w.get('b')) if isinstance(v, str) and '.' in v} if not os.path.exists(x)]
if manque: sys.exit('✗ images introuvables dans proj/ : ' + ', '.join(manque))
def etat(x):                                     # une image ou un extrait remplacé sous le même nom relance aussi le rendu
    if isinstance(x, dict): return b''.join(map(etat, x.values()))
    if isinstance(x, list): return b''.join(map(etat, x))
    if not isinstance(x, str) or not x or len(x) > 300 or '\n' in x: return b''
    f = f'{x}/ok.txt' if os.path.isfile(f'{x}/ok.txt') else x
    return f'{f} {os.path.getsize(f)} {os.path.getmtime(f)}'.encode() if os.path.isfile(f) else b''
h = hashlib.md5(open(f'{n}.json', 'rb').read() + open(f'{K}/{ENG}', 'rb').read() + (open(f'{K}/studio_plus.js', 'rb').read() if ENG == 'studio.html' else b'') + etat(json.load(open(f'{n}.json')))).hexdigest()[:8]; M = f'morceaux_{n}/{h}'
for v in glob.glob(f'morceaux_{n}/*'):
    if v != M: shutil.rmtree(v)
os.makedirs(M, exist_ok=True)
parts = [(i, i * 3, min(i * 3 + 3, D)) for i in range(math.ceil(D / 3 - .02))]; parts[-1] = (parts[-1][0], parts[-1][1], D + 1)
def rendre(p):
    f = f'{M}/{p[0]:03}.mp4'
    if os.path.exists(f) or time.time() - T0 > o.budget: return
    tmp = f'{M}/en_cours_{p[0]}.mp4'
    r = subprocess.run(['node', f'{K}/render.mjs', '--engine', ENG, '--config', f'{n}.json', '--de', str(p[1]), '--a', str(p[2]), '--out', tmp], capture_output=True, text=True)
    if r.returncode or 'ERREUR' in r.stdout or not os.path.exists(tmp): return (r.stdout + r.stderr)[-700:]
    os.replace(tmp, f)
with ThreadPoolExecutor(max(1, min(4, len(os.sched_getaffinity(0)) - (len(os.sched_getaffinity(0)) > 2)))) as ex: err = [e for e in ex.map(rendre, parts) if e]
if err: sys.exit('✗ rendu : ' + err[0])
fait = [p for p in parts if os.path.exists(f'{M}/{p[0]:03}.mp4')]
if len(fait) < len(parts): print(f'… {len(fait)}/{len(parts)} morceaux prêts. RELANCE la même commande pour continuer.'); sys.exit(0)
if os.path.exists(f'{d}/{n}/voix_finale.wav'):
    run([PY, f'{K}/audio.py', f'{d}/{n}/voix_finale.wav', '--out', f'voix_{n}.wav'])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'voix_{n}.wav', '-af', f'apad=whole_dur={D}', f'voix_{n}_p.wav'])
else:                          # pas de voix : bruitages seuls
    run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', D, f'voix_{n}_p.wav'])
run([PY, f'{K}/sfx.py', f'voix_{n}_p.wav', f'{n}_sfx.json', '--out', f'son_{n}.wav'])
if not os.path.exists(f'{d}/{n}/voix_finale.wav'):      # bruitages seuls : remontés au volume normal, les pointes retenues
    lu = lambda f: float(subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split()[0])
    g = max(0, min(24, -11.8 - lu(f'son_{n}.wav')))
    for _ in range(9):         # les pointes retenues font perdre un peu de volume : on corrige
        run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'son_{n}.wav', '-af', f'volume={g}dB,aresample=192000,alimiter=limit=0.74:level=false:attack=2:release=60,aresample=48000', f'son_{n}_f.wav'])
        g = min(44, g + 1.3 * max(0, -14 - lu(f'son_{n}_f.wav')))
    os.replace(f'son_{n}_f.wav', f'son_{n}.wav')
open(f'{M}/liste.txt', 'w').write(''.join(f"file '{p[0]:03}.mp4'\n" for p in parts))
run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-i', f'{M}/liste.txt', '-i', f'son_{n}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
     '-af', 'apad', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', D, '-movflags', '+faststart', f'{n}.mp4'])
q = subprocess.run([PY, f'{K}/qa.py', f'{n}.mp4', *(['--format', FMT] if FMT else []), '--rythme', 'dynamique', *(['--cible', 'youtube'] if LONG else [])], capture_output=True, text=True)
print('\n'.join(l for l in q.stdout.splitlines() if '✗' in l or '/12' in l) or 'qa.py : ' + q.stderr[-300:])
from PIL import Image
w, h, c, r = (320, 180, 5, 5) if LONG else (180, round(180 * H / L), 8, 3)      # planches : taille d'une image, colonnes, lignes
shutil.rmtree(f'rv_{n}', ignore_errors=True); os.makedirs(f'rv_{n}'); [os.remove(x) for x in glob.glob(f'planche_{n}_*.jpg')]
run(['ffmpeg', '-loglevel', 'error', '-i', f'{n}.mp4', '-vf', f'fps=4,scale={w}:{h}', f'rv_{n}/%04d.jpg']); fs = sorted(glob.glob(f'rv_{n}/*.jpg'))
for p in range(0, len(fs), c * r):
    im = Image.new('RGB', (c * w, r * h), 'white')
    for i, f in enumerate(fs[p:p + c * r]): im.paste(Image.open(f), ((i % c) * w, (i // c) * h))
    im.save(f'planche_{n}_{p // (c * r)}.jpg', quality=85)
print(f'✓ {P}/{n}.mp4 ({D} s). Regarde maintenant toutes les planches : planche_{n}_0.jpg à planche_{n}_{(len(fs) - 1) // (c * r)}.jpg')
