#!/usr/bin/env python3
"""Traduction et doublage d'une vidéo (anglais, espagnol, arabe… : les langues de VoxCPM2 dans VoiceStudio).

  1) python3 traduire.py preparer <entrée> --langue en [--out dossier]
       <entrée> = le config d'une vidéo dynamique (proj/<nom>.json : la vidéo sera refaite, textes compris)
                  ou une vidéo .mp4 (face caméra, court tiré d'un live… : sous-titres traduits, voix doublée en option)
       → dossier/phrases.tsv : une ligne par phrase « n, début, fin, texte d'origine, traduction » ;
         dossier/textes.tsv (vidéo dynamique) : chaque texte affiché à l'écran et sa traduction.
     Remplis la dernière colonne de chaque fichier (c'est toi qui traduis : naturel, parlé, aussi court
     que l'original ; le mot à commenter peut rester tel quel). Ligne vide = phrase non traduite.
  2) python3 traduire.py fabriquer dossier [--voix captiv_femme_pub] [--sans-voix] [--fond fond.wav]
                                          [--masque .60,.72] [--voix-origine .12]
       vidéo dynamique : nouvelle voix, phrase par phrase, calée sur le temps de la phrase d'origine
         (accélérée jusqu'à ×1,25 ; au-delà, la phrase est signalée ⚠ : raccourcis la traduction),
         sous-titres et textes traduits, mêmes animations et bruitages → proj/<nom>_<langue>.mp4 + qa + planches.
       vidéo .mp4 : sous-titres traduits incrustés + .srt/.vtt ; avec la voix (par défaut) le son d'origine passe
         sous la voix doublée (--voix-origine, 12 % par défaut) ou est remplacé par --fond (son sans la voix) ;
         --sans-voix : sous-titres seuls. --masque floute la bande des anciens sous-titres ou du titre (fractions de la hauteur ;
         plusieurs bandes : --masque ".04,.10;.60,.72").

Une personne réelle à l'écran garde sa propre voix : on ne clone pas sa voix pour la doubler sans son accord écrit.
Wolof : VoxCPM2 ne le parle pas ; garde la voix d'origine et fais seulement les sous-titres (--sans-voix).
"""
import argparse, csv, json, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
K = os.path.dirname(os.path.abspath(__file__))
FF = 'ffmpeg'
CLES_TEXTE = {'text', 'title', 'sub', 'word', 'a', 'b', 'label', 'name', 'caption', 'msg', 'old', 'new', 'tag', 't', 'price'}


def phrases_de(W):
    """découpe des mots minutés [[mot, début, fin]] en phrases (ponctuation forte, pause > 0,7 s ou 16 mots)"""
    P, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        gap = W[i + 1][1] - w[2] if i + 1 < len(W) else 9
        if re.search(r'[.!?…]$', w[0]) or gap > .7 or len(cur) >= 16:
            P.append(cur); cur = []
    if cur: P.append(cur)
    return [dict(debut=p[0][1], fin=p[-1][2], texte=' '.join(x[0] for x in p)) for p in P]


def textes_affiches(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in CLES_TEXTE and isinstance(v, str) and re.search(r'[^\W\d_]', v) and not re.search(r'\.(png|jpe?g|webp|svg|mp4)$', v, re.I):
                out.append(v)
            else:
                textes_affiches(v, out)
    elif isinstance(o, list):
        for v in o: textes_affiches(v, out)
    return out


def remplacer(o, T):
    if isinstance(o, dict):
        return {k: (T.get(v, v) if k in CLES_TEXTE and isinstance(v, str) else remplacer(v, T)) for k, v in o.items()}
    if isinstance(o, list):
        return [remplacer(v, T) for v in o]
    return o


def transcrire_mp4(video, langue):
    from faster_whisper import WhisperModel
    import numpy as np
    raw = subprocess.run([FF, '-v', 'error', '-i', video, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout
    seg, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(np.frombuffer(raw, np.float32), language=langue,
                                                                              word_timestamps=True, vad_filter=True)
    W = []
    for s in seg:
        for w in s.words:
            t = w.word.strip()
            if not t: continue
            if W and t[0] in "'-":
                W[-1][0] += t; W[-1][2] = round(w.end, 2)
            else:
                W.append([t, round(w.start, 2), round(w.end, 2)])
    return W


def preparer(a):
    e = os.path.abspath(a.entree)
    nom = os.path.splitext(os.path.basename(e))[0]
    out = os.path.abspath(a.out or os.path.join(os.path.dirname(e), f'{nom}_{a.langue}'))
    os.makedirs(out, exist_ok=True)
    if e.endswith('.json'):
        cfg = json.load(open(e)); W = cfg['words']; typ = 'dyn'; duree = cfg['duration']
        vus = []
        for t in textes_affiches(cfg['beats'], []):
            if t not in vus: vus.append(t)
        with open(os.path.join(out, 'textes.tsv'), 'w', newline='') as f:
            w = csv.writer(f, delimiter='\t'); w.writerow(['texte affiché', f'traduction ({a.langue})'])
            for t in vus: w.writerow([t, ''])
    else:
        print('transcription…'); W = transcrire_mp4(e, a.source); typ = 'mp4'
        duree = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', e],
                                     capture_output=True, text=True).stdout)
    P = phrases_de(W)
    with open(os.path.join(out, 'phrases.tsv'), 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t'); w.writerow(['n', 'debut', 'fin', 'origine', f'traduction ({a.langue})'])
        for i, p in enumerate(P, 1): w.writerow([i, p['debut'], p['fin'], p['texte'], ''])
    json.dump(dict(type=typ, entree=e, nom=nom, langue=a.langue, duree=duree), open(os.path.join(out, 'source.json'), 'w'), indent=1)
    print(f'{len(P)} phrases → {out}/phrases.tsv' + (f' ; {len(vus)} textes affichés → textes.tsv' if typ == 'dyn' else ''))
    print('Remplis la colonne traduction (phrases aussi courtes que l\'original), puis :')
    print(f'  python3 {__file__} fabriquer {out}')


def lire_tsv(p):
    with open(p, newline='') as f:
        r = list(csv.reader(f, delimiter='\t'))[1:]
    return r


def duree_wav(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def voix_phrases(P, d, a, langue, total):
    """une voix par phrase, posée au début de la phrase d'origine ; renvoie (wav, mots minutés, alertes)"""
    tmp = os.path.join(d, 'phrases'); os.makedirs(tmp, exist_ok=True)
    W, alertes, morceaux, fin_prec = [], [], [], 0.0
    for i, p in enumerate(P):
        brut, net = os.path.join(tmp, f'{i + 1:02d}_brut.wav'), os.path.join(tmp, f'{i + 1:02d}.wav')
        if not os.path.exists(brut):
            # un mot en majuscules (HYDRA) est épelé ou mal lu : on l'envoie à la voix en « Hydra »
            dit = re.sub(r"\b([A-ZÀ-Ý]{3,})\b", lambda m: m.group(1).capitalize(), p['trad'])
            r = subprocess.run([sys.executable, os.path.join(K, 'voix_studio.py'), '--texte', dit, '--voix-prete', a.voix,
                                '--langue', langue, '--sortie', brut], capture_output=True, text=True)
            if r.returncode or not os.path.exists(brut):
                sys.exit(f'✗ voix de la phrase {i + 1} non faite (VoiceStudio tourne-t-il ?)\n{r.stdout[-300:]}{r.stderr[-300:]}')
        # silences du début et de la fin enlevés
        subprocess.run([FF, '-v', 'error', '-y', '-i', brut, '-af',
                        'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                        '-ar', '48000', '-ac', '1', net], check=True)
        dur = duree_wav(net)
        slot = (P[i + 1]['debut'] if i + 1 < len(P) else total - .2) - p['debut'] - .08
        if dur > slot > 0:
            f = min(1.25, dur / slot)
            subprocess.run([FF, '-v', 'error', '-y', '-i', net, '-af', f'atempo={f:.3f}', net + '.t.wav'], check=True)
            os.replace(net + '.t.wav', net); dur = duree_wav(net)
            if dur > slot + .3:
                alertes.append(f'⚠ phrase {i + 1} : {dur:.1f} s pour {slot:.1f} s → raccourcis « {p["trad"]} »')
        debut = max(p['debut'], fin_prec + .06)
        morceaux.append((net, debut)); fin_prec = debut + dur
        # mots répartis selon leur longueur sur le temps parlé
        mots = p['trad'].split(); poids = [len(m) + 2 for m in mots]; t = debut; s = sum(poids)
        for m, w in zip(mots, poids):
            e = t + dur * w / s; W.append([m, round(t, 2), round(e - .02, 2)]); t = e
    sortie = os.path.join(d, 'voix_finale.wav')
    ins = sum([['-i', m] for m, _ in morceaux], [])
    filt = ''.join(f'[{k}]adelay={int(t * 1000)}:all=1[d{k}];' for k, (_, t) in enumerate(morceaux))
    filt += ''.join(f'[d{k}]' for k in range(len(morceaux))) + f'amix=inputs={len(morceaux)}:normalize=0,apad=whole_dur={total}[o]'
    subprocess.run([FF, '-v', 'error', '-y', *ins, '-filter_complex', filt, '-map', '[o]', '-t', str(total), '-ar', '48000', sortie], check=True)
    if subprocess.run([sys.executable, os.path.join(K, 'voix_cri.py'), sortie], capture_output=True).returncode:
        print('  zones criées : calme.sh'); subprocess.run(['bash', os.path.join(K, 'calme.sh'), sortie], capture_output=True)
    return sortie, W, alertes


def ass(W, out, Wd, Hd, couleur='#FFD400'):
    c = lambda h: f'&H00{h[5:7]}{h[3:5]}{h[1:3]}'.upper()
    t = lambda s: f'{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}'
    fs = int(.058 * Hd) if Hd > Wd else int(.06 * Hd)
    y = int(Hd * (.66 if Hd > Wd else .86))
    L = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {Wd}', f'PlayResY: {Hd}', 'WrapStyle: 0', '', '[V4+ Styles]',
         'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, '
         'ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
         f'Style: Sub,Poppins,{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{max(3, fs // 18)},2,5,60,60,0',
         '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    G, g = [], []
    for w in W:
        if g and (len(g) >= 3 or w[1] - g[-1][2] > .5 or re.search(r'[.!?,;:]$', g[-1][0])):
            G.append(g); g = []
        g.append(w)
    if g: G.append(g)
    for gi, g in enumerate(G):
        fin_g = min(G[gi + 1][0][1] if gi + 1 < len(G) else g[-1][2] + .4, g[-1][2] + .6)
        for k, w in enumerate(g):
            s = w[1] if k else g[0][1]; e = g[k + 1][1] if k + 1 < len(g) else fin_g
            txt = ' '.join((f'{{\\c{c(couleur)}}}{x[0]}{{\\c&H00FFFFFF&}}' if j == k else x[0]) for j, x in enumerate(g))
            L.append(f'Dialogue: 0,{t(s)},{t(max(e, s + .05))},Sub,,0,0,0,,{{\\pos({Wd // 2},{y})}}{txt}')
    open(out, 'w').write('\n'.join(L) + '\n')


def fabriquer(a):
    d = os.path.abspath(a.dossier); S = json.load(open(os.path.join(d, 'source.json'))); lg = S['langue']
    rows = lire_tsv(os.path.join(d, 'phrases.tsv'))
    P = [dict(debut=float(r[1]), fin=float(r[2]), orig=r[3], trad=(r[4] if len(r) > 4 else '').strip()) for r in rows]
    manque = [i + 1 for i, p in enumerate(P) if not p['trad']]
    if manque:
        sys.exit(f'✗ traduction manquante : phrases {manque} (dernière colonne de phrases.tsv)')
    from srt import ecrire as ecrire_srt
    if S['type'] == 'dyn':
        cfg = json.load(open(S['entree'])); proj = os.path.dirname(S['entree']); nom = f"{S['nom']}_{lg}"
        T = {}
        if os.path.exists(os.path.join(d, 'textes.tsv')):
            for r in lire_tsv(os.path.join(d, 'textes.tsv')):
                if len(r) > 1 and r[1].strip(): T[r[0]] = r[1].strip()
            reste = [r[0] for r in lire_tsv(os.path.join(d, 'textes.tsv')) if len(r) < 2 or not r[1].strip()]
            if reste: print(f'  textes laissés tels quels ({len(reste)}) : ' + ' | '.join(reste[:6]))
        wav, W, alertes = voix_phrases(P, d, a, lg, cfg['duration'])
        # mots surlignés : les mêmes qu'à l'origine (le mot à commenter), à leur dernière apparition
        nn = lambda x: re.sub(r'\W', '', x).lower()
        avant = {nn(cfg['words'][i][0]) for i in cfg.get('hl', []) if i < len(cfg['words'])}
        cfg = remplacer(cfg, T); cfg['words'] = W
        cfg['hl'] = sorted({max(i for i, w in enumerate(W) if nn(w[0]) == m) for m in avant if any(nn(w[0]) == m for w in W)})
        json.dump(cfg, open(os.path.join(proj, f'{nom}.json'), 'w'), ensure_ascii=False, indent=0)
        sfx = os.path.join(proj, f"{S['nom']}_sfx.json")
        os.chdir(proj)
        subprocess.run([sys.executable, os.path.join(K, 'audio.py'), wav, '--out', f'voix_{nom}.wav'], capture_output=True)
        if os.path.exists(sfx):
            subprocess.run([sys.executable, os.path.join(K, 'sfx.py'), f'voix_{nom}.wav', sfx, '--out', f'son_{nom}.wav'], capture_output=True)
        else:
            shutil.copy(f'voix_{nom}.wav', f'son_{nom}.wav')
        r = subprocess.run(['node', os.path.join(K, 'render.mjs'), '--engine', 'dyn.html', '--config', f'{nom}.json', '--out', f'{nom}.mp4',
                            '--audio', f'son_{nom}.wav'], capture_output=True, text=True)
        if not os.path.exists(f'{nom}.mp4'): sys.exit('✗ rendu raté : ' + r.stderr[-500:])
        open(os.path.join(d, 'voix.txt'), 'w').write('\n'.join(p['trad'] for p in P) + '\n')
        q = subprocess.run([sys.executable, os.path.join(K, 'qa.py'), f'{nom}.mp4', '--format', '9:16', '--lang', lg,
                            '--script', os.path.join(d, 'voix.txt')], capture_output=True, text=True).stdout
        print('  ' + '\n  '.join(l for l in q.splitlines() if '✗' in l or '/1' in l))
        ecrire_srt(W, os.path.join(proj, nom), 42, 2, 0)
        planches(f'{nom}.mp4', nom)
        out = os.path.join(proj, f'{nom}.mp4')
    else:
        src = S['entree']; nom = f"{S['nom']}_{lg}"
        Wd, Hd = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                          '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(','))
        alertes = []
        if a.sans_voix:
            W = []
            for p in P:
                mots = p['trad'].split(); poids = [len(m) + 2 for m in mots]; s = sum(poids); t = p['debut']; dur = p['fin'] - p['debut']
                for m, w in zip(mots, poids):
                    e = t + dur * w / s; W.append([m, round(t, 2), round(e - .02, 2)]); t = e
        else:
            wav, W, alertes = voix_phrases(P, d, a, lg, S['duree'])
        coul = '#FFD400'
        if a.marque:
            from marque import lisible
            m = json.load(open(a.marque)); coul = lisible([m['couleurs'].get('accent'), m['couleurs'].get('primaire')], ['#000000'], 4.5)
        ass(W, os.path.join(d, 'sous_titres.ass'), Wd, Hd, coul)
        vf = []
        for k, bande in enumerate(x for x in (a.masque or '').split(';') if x.strip()):
            y0, y1 = [float(x) for x in bande.split(',')]
            vf.append(f"split[mo{k}][mb{k}];[mb{k}]crop=iw:ih*{y1 - y0}:0:ih*{y0},gblur=sigma=28:steps=3,eq=brightness=-.08[mf{k}];[mo{k}][mf{k}]overlay=0:H*{y0}")
        vf.append(f"subtitles=sous_titres.ass:fontsdir={os.path.join(K, 'fonts')}")
        out = os.path.join(d, f'{nom}.mp4'); os.chdir(d)
        cmd = [FF, '-v', 'error', '-y', '-i', src]
        if a.sans_voix:
            cmd += ['-filter_complex', f"[0:v]{','.join(vf)}[v]", '-map', '[v]', '-map', '0:a?', '-c:a', 'copy']
        else:
            # son : d'abord le mélange (voix doublée + son d'origine baissé, ou --fond), mis à -14 LUFS, puis la vidéo
            fond = a.fond or src
            vol = 1 if a.fond else a.voix_origine
            mix = os.path.join(d, 'son_mix.wav')
            subprocess.run([FF, '-v', 'error', '-y', '-i', fond, '-i', wav, '-filter_complex',
                            f"[0:a]volume={vol}[af];[1:a]volume=1[av];[af][av]amix=inputs=2:normalize=0:duration=longest[a]",
                            '-map', '[a]', '-t', str(S['duree']), '-ar', '48000', mix], check=True)
            subprocess.run([sys.executable, os.path.join(K, 'audio.py'), mix, '--out', mix[:-4] + '_n.wav'], capture_output=True, check=True)
            os.replace(mix[:-4] + '_n.wav', mix)
            cmd += ['-i', mix, '-filter_complex', f"[0:v]{','.join(vf)}[v]", '-map', '[v]', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
        cmd += ['-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
        subprocess.run(cmd, check=True)
        ecrire_srt(W, os.path.join(d, nom), 42, 2, 0)
        planches(out, nom)
    for x in alertes: print('  ' + x)
    print(f'→ {out}')


def planches(video, nom):
    dd = os.path.dirname(os.path.abspath(video)); rv = os.path.join(dd, f'rv_{nom}')
    shutil.rmtree(rv, ignore_errors=True); os.makedirs(rv)
    subprocess.run([FF, '-v', 'error', '-i', video, '-vf', 'fps=4,scale=180:-2', f'{rv}/%04d.jpg'], check=True)
    import glob
    from PIL import Image
    fs = sorted(glob.glob(f'{rv}/*.jpg')); w, h = Image.open(fs[0]).size
    for p in range(0, len(fs), 24):
        im = Image.new('RGB', (w * 8, h * 3), 'white')
        for i, f in enumerate(fs[p:p + 24]): im.paste(Image.open(f), ((i % 8) * w, (i // 8) * h))
        im.save(os.path.join(dd, f'planche_{nom}_{p // 24}.jpg'), quality=85)
    print(f'  {len(fs)} images de revue dans planche_{nom}_*.jpg')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('preparer'); q.add_argument('entree'); q.add_argument('--langue', required=True)
    q.add_argument('--source', default='fr', help='langue parlée dans la vidéo .mp4'); q.add_argument('--out')
    q = sp.add_parser('fabriquer'); q.add_argument('dossier'); q.add_argument('--voix', default='captiv_femme_pub')
    q.add_argument('--sans-voix', action='store_true'); q.add_argument('--fond'); q.add_argument('--masque')
    q.add_argument('--voix-origine', type=float, default=.12); q.add_argument('--marque')
    a = ap.parse_args()
    preparer(a) if a.cmd == 'preparer' else fabriquer(a)
