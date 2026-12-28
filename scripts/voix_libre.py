#!/usr/bin/env python3
"""Voix IA et clonage de voix SANS carte graphique ni huggingface.co : marche aussi dans un compte Claude gratuit.
Moteur : Pocket TTS de Kyutai (un des moteurs de Voice Studio), poids CC-BY-4.0 : usage commercial permis en citant
« Voix : Pocket TTS, Kyutai ». Compte environ 2 s de calcul par seconde de voix.

  python3 voix_libre.py --installer                                    une fois par conversation (environ 360 Mo)
  python3 voix_libre.py --voix-pretes                                  la liste des voix
  python3 voix_libre.py voix.txt --voix homme_pub --sortie voix.wav    toute la voix off (une phrase par ligne)
  python3 voix_libre.py --cloner note.ogg --nom ma_voix --accord       ajoute ta voix, puis --voix ma_voix
--accord veut dire : c'est ma voix, ou la personne m'a donné son accord. Pour un essai d'écoute : --essai (1re phrase).
Si la commande affiche « RELANCE », relance la même : les phrases déjà faites sont gardées.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time, urllib.request
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRETES = os.path.join(K, 'voix-pretes', 'voicestudio')
M = os.environ.get('VOIX_LIBRE_DIR', os.path.expanduser('~/.cache/studio-captiv/pocket-fr'))
DEPOT = os.environ.get('VOIX_LIBRE_DEPOT', 'https://github.com/layefia24-cloud/studio-video-captiv3')
BRANCHE = os.environ.get('VOIX_LIBRE_BRANCHE', 'moteur-voix')
HF = 'https://huggingface.co/haex-space/pocket-tts-sherpa-onnx/resolve/main/fr/'
SOMMES = {'decoder.int8.onnx': 'b329ff3de3aa95455d2dee1cf371943dec269dd8711008017501ca129cb18d8c',
          'encoder.onnx': 'fed43e6e829b5f9b0be670276862a194034323e5786c5f3c4f3203b3827fada4',
          'lm_flow.int8.onnx': 'd340c549d5a1e0e7b88a0fb26fcae53c3b76486872f4418398a395bb1bc88701',
          'lm_main.int8.onnx': '6130a6b98fae175147d82752263e250fb7b8483c1ef5373753ad335c16f4a129',
          'text_conditioner.onnx': 'bc74572507e07d9a9fe5d6950552eea79e49b5c503ba268820db9c5fc39f859a',
          'vocab.json': None, 'token_scores.json': None}

def pret(): return all(os.path.exists(os.path.join(M, f)) for f in SOMMES)
def somme(f):
    h = hashlib.sha256()
    with open(f, 'rb') as o:
        for b in iter(lambda: o.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def installer():
    try: import sherpa_onnx, soundfile, numpy  # noqa
    except ImportError:
        base = [sys.executable, '-m', 'pip', 'install', '-q', 'sherpa-onnx', 'soundfile', 'numpy']
        if subprocess.run(base + ['--break-system-packages'], capture_output=True).returncode: subprocess.run(base, capture_output=True)
        try: __import__('importlib').invalidate_caches(); import sherpa_onnx  # noqa
        except ImportError: sys.exit('✗ voix IA : pip bloqué. Active l’accès réseau dans Paramètres → Capacités, puis ouvre une nouvelle conversation.')
    if not pret():
        tmp = M + '.tmp'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(os.path.dirname(M), exist_ok=True)
        r = subprocess.run(['git', 'clone', '-q', '--depth', '1', '-b', BRANCHE, DEPOT, tmp], capture_output=True, text=True)
        if r.returncode == 0:
            shutil.rmtree(os.path.join(tmp, '.git'), ignore_errors=True)
            for f in SOMMES:   # les gros fichiers sont en morceaux de moins de 100 Mo
                parts = sorted(x for x in os.listdir(tmp) if x.startswith(f + '.part'))
                if parts:
                    with open(os.path.join(tmp, f), 'wb') as o:
                        for x in parts:
                            with open(os.path.join(tmp, x), 'rb') as i: shutil.copyfileobj(i, o)
                            os.remove(os.path.join(tmp, x))
        else:                  # réseau ouvert : la source d'origine
            shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
            try:
                for f in SOMMES: urllib.request.urlretrieve(HF + f, os.path.join(tmp, f))
            except Exception as e: shutil.rmtree(tmp, ignore_errors=True); sys.exit(f'✗ voix IA : moteur introuvable ({e}).')
        for f, s in SOMMES.items():
            p = os.path.join(tmp, f)
            if not os.path.exists(p) or (s and somme(p) != s): shutil.rmtree(tmp, ignore_errors=True); sys.exit(f'✗ voix IA : fichier abîmé ({f}). Relance la commande.')
        shutil.rmtree(M, ignore_errors=True); os.rename(tmp, M)
    print('✓ voix IA et clonage de voix (Pocket TTS)')

def fiches(): return {k: v for k, v in json.load(open(os.path.join(PRETES, 'voix.json'), encoding='utf-8')).items()
                      if k[0] != '_' and os.path.exists(os.path.join(PRETES, v['reference']))}

def cloner(a):
    if not a.accord: sys.exit('Ajoute --accord si c’est ta voix, ou si la personne t’a donné son accord.')
    if not a.nom or not re.fullmatch(r'[a-z0-9_]+', a.nom): sys.exit('--nom : lettres minuscules, chiffres et _ seulement (ex. ma_voix)')
    j = os.path.join(PRETES, 'voix.json'); d = json.load(open(j, encoding='utf-8'))
    if a.nom in d and not a.remplacer: sys.exit(f'« {a.nom} » existe déjà : choisis un autre nom ou ajoute --remplacer')
    dest = os.path.join(PRETES, a.nom + '.wav')
    # silences du début enlevés, 15 s au plus, même volume pour toutes les voix
    f = 'highpass=f=70,silenceremove=start_periods=1:start_threshold=-42dB,atrim=0:15,afade=t=out:st=14.8:d=0.2,loudnorm=I=-20:TP=-3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.cloner, '-af', f, '-ac', '1', '-ar', '24000', dest], check=True)
    import soundfile as sf
    n = sf.info(dest).duration
    if n < 4: os.remove(dest); sys.exit(f'Enregistrement trop court ({n:.0f} s) : il faut 8 à 15 s de parole au calme.')
    d[a.nom] = {'nom_voicestudio': a.nom, 'genre': a.genre or 'femme', 'ton': a.ton or 'ma voix', 'langue': 'fr', 'reference': a.nom + '.wav', 'clone': 'voix réelle, utilisée avec accord'}
    json.dump(d, open(j, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'✓ voix « {a.nom} » ajoutée ({n:.0f} s). Garde {dest} : à renvoyer dans une nouvelle conversation, rien n’y est conservé.')

def phrases(t):
    r = []
    for p in re.split(r'(?<=[.!?…])\s+|\n+', t):
        p = p.strip()
        if not p: continue
        if r and min(len(r[-1]), len(p)) < 45 and len(r[-1]) + len(p) < 190: r[-1] += ' ' + p    # une phrase courte dite seule sort mal
        else: r.append(p)
    return r

def lire(a):
    import numpy as np, soundfile as sf, sherpa_onnx as so
    F = fiches()
    if a.voix not in F: sys.exit(f'Voix inconnue : {a.voix}. Voix : ' + ', '.join(F))
    ref = os.path.join(PRETES, F[a.voix]['reference']); x, sr = sf.read(ref, dtype='float32'); x = x if x.ndim == 1 else x.mean(1)
    ech = ref[:-4] + '.mp3'
    if not F[a.voix].get('clone') and os.path.exists(ech):   # l'échantillon, plus long que la référence, donne une diction plus sûre
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', ech, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True).stdout
        x = np.frombuffer(r, 'float32')
    P = phrases(open(a.fichier, encoding='utf-8').read())
    if a.essai: P = P[:1]
    pj = os.path.join(K, 'voix-pretes', 'prononciation.json'); pron = json.load(open(pj, encoding='utf-8')) if os.path.exists(pj) else {}
    def dit(p):
        for k, v in pron.items():
            v = v.get(F[a.voix].get('genre'), k) if isinstance(v, dict) else v
            if k[0] != '_': p = re.sub(rf'\b{re.escape(k)}\b', v, p)
        return p
    mf = lambda f: os.path.join(M, f)
    T = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(num_threads=os.cpu_count() or 2, pocket=so.OfflineTtsPocketModelConfig(
        lm_flow=mf('lm_flow.int8.onnx'), lm_main=mf('lm_main.int8.onnx'), encoder=mf('encoder.onnx'), decoder=mf('decoder.int8.onnx'),
        text_conditioner=mf('text_conditioner.onnx'), vocab_json=mf('vocab.json'), token_scores_json=mf('token_scores.json')))))
    g = so.GenerationConfig(); g.reference_audio = x; g.reference_sample_rate = sr; g.num_steps = a.pas; g.extra = {'temperature': '0.6'}
    C = a.sortie + '.morceaux'; os.makedirs(C, exist_ok=True); t0 = time.time(); fs = T.sample_rate; sons = []
    def serre(y):   # bords coupés, silences internes ramenés à 0,35 s
        n = int(.02 * fs); e = np.array([np.sqrt((y[i:i + n] ** 2).mean()) for i in range(0, len(y) - n, n)]); s = e > max(e.max() * .012, 1e-4)
        if not s.any(): return y[:0]
        i0, i1 = np.argmax(s), len(s) - np.argmax(s[::-1]); o, vide = [], 0
        for i in range(max(0, i0 - 5), min(len(s), i1 + 7)):
            vide = 0 if s[i] else vide + 1
            if vide <= 17: o.append(y[i * n:(i + 1) * n])
        return np.concatenate(o)
    for i, p in enumerate(P):
        cle = hashlib.md5(f'{p}|{a.pas}|{a.reprise}|{somme(ref)}'.encode()).hexdigest()[:10]; f = os.path.join(C, f'{i:02d}_{cle}.wav')
        if not os.path.exists(f):
            if time.time() - t0 > a.budget: print(f'RELANCE la même commande : {i}/{len(P)} phrases faites.'); return
            vu = len(re.findall(r'\w', p)) / 13.5; best = None
            for _ in range(3):   # trop long ou trop court = mots répétés ou avalés : on refait
                y = serre(np.array(T.generate(dit(p), g).samples, dtype='float32')); q = len(y) / fs / max(vu, .6); e = abs(np.log(max(q, .01)))
                if best is None or e < best[0]: best = (e, y, q)
                if .62 < q < 1.6: break
            if not .62 < best[2] < 1.6: print(f'⚠ phrase {i + 1} à écouter : {p}')
            sf.write(f, best[1], fs)
        sons += [sf.read(f, dtype='float32')[0], np.zeros(int(a.pause * fs), 'float32')]
    brut = os.path.join(C, 'tout.wav'); sf.write(brut, np.concatenate(sons[:-1]), fs)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', brut, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    db = -15.5 - float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', m)[-1])      # même gain partout : le ton ne bouge pas
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', brut, '-af', f'atempo={a.vitesse},highpass=f=55,volume={db}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=false',
                    '-ar', '48000', '-ac', '1', a.sortie], check=True)
    print(f'✓ {a.sortie} ({sf.info(a.sortie).duration:.1f} s, voix {a.voix}). Voix : Pocket TTS, Kyutai (CC-BY-4.0).')

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('fichier', nargs='?'); ap.add_argument('--voix', default='captiv_femme_pub'); ap.add_argument('--sortie', default='voix_ia.wav')
ap.add_argument('--installer', action='store_true'); ap.add_argument('--voix-pretes', action='store_true'); ap.add_argument('--essai', action='store_true')
ap.add_argument('--cloner'); ap.add_argument('--nom'); ap.add_argument('--genre', choices=['femme', 'homme']); ap.add_argument('--ton'); ap.add_argument('--accord', action='store_true')
ap.add_argument('--remplacer', action='store_true'); ap.add_argument('--vitesse', type=float, default=1.0, help='1.1 = un peu plus vite')
ap.add_argument('--pause', type=float, default=.18); ap.add_argument('--pas', type=int, default=5, help='qualité : 5 (défaut), 10 plus fin et plus lent')
ap.add_argument('--reprise', type=int, default=0, help='1, 2… : refait une autre prise'); ap.add_argument('--budget', type=float, default=80, help='secondes avant de demander une relance')
if __name__ == '__main__':
    a = ap.parse_args()
    if a.voix_pretes: [print(f"{k:24} {v['genre']:6} {v['ton']}") for k, v in fiches().items()]; sys.exit()
    installer()
    if a.cloner: cloner(a)
    if a.fichier: lire(a)
