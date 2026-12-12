#!/usr/bin/env python3
"""Dossier de livraison en une commande, une fois la vidéo finale revue (après qa.py et la revue complète).

  python3 livrer.py video.mp4 --nom client_sujet --marque marque.json --words work/words.json \
      [--script voix.txt] [--legende legende.txt] [--titre "Le hook"] [--cta "Commente MOT"] \
      [--config config.json --audio son.wav] [--version 2] [--couverture 1.2] [--racine livraisons]
  → livraisons/<nom>_v<version>/ :
      <nom>_v<version>_9x16.mp4 (+ les autres formats de la marque : 4x5, 1x1, 16x9)
      <nom>_v<version>.srt et .vtt, couverture.jpg, legende.txt, zones_sures.txt + planche, LISEZMOI.txt
      avec --validation 221771234567 : validation/index.html, la page où le client laisse ses retours minutés

Les formats viennent de marque.json ("formats"), sinon 9:16 et 4:5. Rien n'est publié : on livre des fichiers.
"""
import argparse, datetime, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import FF
K = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--nom', required=True); ap.add_argument('--marque')
    ap.add_argument('--words'); ap.add_argument('--script'); ap.add_argument('--legende')
    ap.add_argument('--titre', default=''); ap.add_argument('--cta', default='')
    ap.add_argument('--config'); ap.add_argument('--audio'); ap.add_argument('--version', type=int, default=1)
    ap.add_argument('--couverture', type=float, default=1.0); ap.add_argument('--racine', default='livraisons')
    ap.add_argument('--validation', nargs='?', const='', default=None, metavar='NUMERO_WHATSAPP',
                    help='ajoute la page de validation client (validation/index.html) ; numéro qui reçoit les retours')
    a = ap.parse_args()
    m = json.load(open(a.marque)) if a.marque else {}
    nom = f'{a.nom}_v{a.version}'
    d = os.path.join(a.racine, nom)
    os.makedirs(d, exist_ok=True)
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', a.video], capture_output=True, text=True).stdout.strip().split(',')
    w, h = int(o[0]), int(o[1])
    fmt0 = {(1080, 1920): '9:16', (1080, 1350): '4:5', (1080, 1080): '1:1', (1920, 1080): '16:9'}.get((w, h), f'{w}x{h}')
    principal = os.path.join(d, f'{nom}_{fmt0.replace(":", "x")}.mp4')
    shutil.copy(a.video, principal)
    fichiers = [os.path.basename(principal)]
    lignes = []
    autres = [f for f in (m.get('formats') or ['9:16', '4:5']) if f != fmt0]
    if autres:
        cmd = [sys.executable, os.path.join(K, 'formats.py'), principal, '--vers', ','.join(autres), '--dossier', d, '--base', nom]
        for k in ('marque', 'titre', 'cta', 'config', 'audio'):
            if getattr(a, k):
                cmd += [f'--{k}', getattr(a, k)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(r.stdout.strip()); lignes += [l for l in r.stdout.splitlines() if l[:1] in '✓✗=']
        fichiers += sorted(f for f in os.listdir(d) if f.endswith('.mp4') and f not in fichiers)
    if a.words:
        cmd = [sys.executable, os.path.join(K, 'srt.py'), a.words, '--out', os.path.join(d, nom)]
        if a.script:
            cmd += ['--script', a.script]
        print(subprocess.run(cmd, capture_output=True, text=True).stdout.strip())
        fichiers += [nom + '.srt', nom + '.vtt']
    subprocess.run([FF, '-v', 'error', '-y', '-ss', str(a.couverture), '-i', principal, '-frames:v', '1', '-q:v', '2',
                    os.path.join(d, 'couverture.jpg')])
    fichiers.append('couverture.jpg')
    if a.legende:
        shutil.copy(a.legende, os.path.join(d, 'legende.txt')); fichiers.append('legende.txt')
    if fmt0 == '9:16':
        r = subprocess.run([sys.executable, os.path.join(K, 'zones_sures.py'), principal, '--out', os.path.join(d, 'zones')],
                           capture_output=True, text=True)
        open(os.path.join(d, 'zones_sures.txt'), 'w').write(r.stdout)
        fichiers += ['zones_sures.txt', 'zones_planche.jpg']
        print(r.stdout.strip())
    if a.validation is not None:
        vids = [os.path.join(d, f) for f in fichiers if f.endswith('.mp4')]
        cmd = [sys.executable, os.path.join(K, 'validation.py'), vids[0], '--nom', nom, '--out', os.path.join(d, 'validation')]
        if len(vids) > 1:
            cmd += ['--autres'] + vids[1:]
        if a.marque:
            cmd += ['--marque', a.marque]
        if a.validation:
            cmd += ['--whatsapp', a.validation]
        print(subprocess.run(cmd, capture_output=True, text=True).stdout.strip())
        fichiers.append('validation/index.html')
    # les aperçus servent à la revue, pas au client
    rev = os.path.join(d, '_revue'); os.makedirs(rev, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith('_apercu.jpg') or f.startswith('zones_'):
            shutil.move(os.path.join(d, f), os.path.join(rev, f))
    fichiers = [f if os.path.exists(os.path.join(d, f)) else '_revue/' + f for f in fichiers]
    txt = [f'{m.get("nom") or a.nom} · {a.nom} · version {a.version} · {datetime.date.today():%d/%m/%Y}', '']
    txt += ['Fichiers :'] + [f'- {f}' for f in fichiers if not f.startswith('_revue/')]
    txt += ['', 'Formats : 9x16 = Reels, TikTok, Shorts, statut WhatsApp ; 4x5 = fil Instagram/Facebook et pubs ;',
            '1x1 = carré ; 16x9 = YouTube, LinkedIn. Le .srt s\'ajoute comme fichier de sous-titres (YouTube, LinkedIn, Facebook).',
            '', 'Retours : une seule liste écrite, avec le moment de la vidéo (« à 0:12, … »).']
    open(os.path.join(d, 'LISEZMOI.txt'), 'w').write('\n'.join(txt) + '\n')
    print(f'\nLivraison prête : {d}/  ({len(fichiers) + 1} fichiers ; aperçus et zones dans _revue/, à regarder avant d\'envoyer)')


if __name__ == '__main__':
    main()
