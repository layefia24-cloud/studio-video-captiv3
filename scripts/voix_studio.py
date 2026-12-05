#!/usr/bin/env python3
"""Voix off de qualité avec VoiceStudio (github.com/debpalash/VoiceStudio), installé à part.

VoiceStudio est une application libre (AGPL-3.0) qui fait tourner des moteurs de voix
sur ta machine. Ce script ne contient rien de VoiceStudio : il lui envoie ton texte
par son API locale (http://127.0.0.1:3900) et récupère le fichier audio.

Moteur par défaut : VoxCPM2 (OpenBMB, licence Apache-2.0, usage commercial permis),
français et 29 autres langues, son 48 kHz, et création d'une voix à partir d'une
simple description (« voix de femme chaleureuse, ton publicitaire »).

ATTENTION licence : le moteur « omnivoice » (celui par défaut dans VoiceStudio, et celui
de tts.py) a des poids sous licence CC-BY-NC : interdit pour une pub ou une vidéo qui vend.

Installation de VoiceStudio : voir references/voicestudio.md (outils/voicestudio/).

Exemples :
  python3 voix_studio.py --sante
  python3 voix_studio.py --liste-voix
  python3 voix_studio.py voix.txt --decrire "jeune femme, voix chaleureuse et souriante, ton publicitaire" --seed 7
  python3 voix_studio.py voix.txt --voix "Ma voix" --sortie work/voix_ia.wav
  python3 voix_studio.py --voix-pretes
  python3 voix_studio.py voix.txt --voix-prete captiv_femme_pub --sortie work/voix_ia.wav
  python3 voix_studio.py --texte "Savais-tu que..." --decrire "homme, voix grave et posée" --essai
"""
import argparse, json, os, re, subprocess, sys, tempfile, urllib.request, urllib.error

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get('VOICESTUDIO_URL', 'http://127.0.0.1:3900').rstrip('/')
NON_COMMERCIAL = {'omnivoice', 'omnivoice-gguf', 'omnivoice-subprocess', 'audiocpp'}


def appel(chemin, data=None, timeout=900):
    req = urllib.request.Request(URL + chemin, data=data, method='POST' if data is not None else 'GET')
    if data is not None:
        req.add_header('Content-Type', 'application/json')
    tok = os.environ.get('VOICESTUDIO_TOKEN')
    if tok:
        req.add_header('Authorization', 'Bearer ' + tok)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(), r.headers.get('Content-Type', '')
    except urllib.error.HTTPError as e:
        corps = e.read().decode('utf-8', 'replace')[:800]
        sys.exit(f'VoiceStudio a répondu {e.code} : {corps}')
    except urllib.error.URLError as e:
        sys.exit(f'VoiceStudio ne répond pas à {URL} ({e.reason}).\n'
                 'Lance-le d\'abord (application ouverte, ou outils/voicestudio/demarrer.sh), '
                 'ou donne son adresse avec VOICESTUDIO_URL.')


DOSSIER_PRETES = os.path.join(KIT, 'voix-pretes', 'voicestudio')


def voix_pretes():
    f = os.path.join(DOSSIER_PRETES, 'voix.json')
    if not os.path.exists(f):
        return {}
    return {k: v for k, v in json.load(open(f, encoding='utf-8')).items() if not k.startswith('_')}


def voix_enregistrees():
    corps, _ = appel('/v1/audio/voices', timeout=30)
    d = json.loads(corps)
    return [v for v in d.get('voices', d if isinstance(d, list) else []) if v.get('type') != 'openai_alias']


def envoyer_profil(champs, fichier):
    """POST /profiles en multipart (sans bibliothèque externe)."""
    lim = '----voixstudio' + os.urandom(8).hex()
    corps = b''
    for k, v in champs.items():
        corps += (f'--{lim}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n').encode('utf-8')
    corps += (f'--{lim}\r\nContent-Disposition: form-data; name="ref_audio"; '
              f'filename="{os.path.basename(fichier)}"\r\nContent-Type: audio/wav\r\n\r\n').encode('utf-8')
    corps += open(fichier, 'rb').read() + f'\r\n--{lim}--\r\n'.encode('utf-8')
    req = urllib.request.Request(URL + '/profiles', data=corps, method='POST')
    req.add_header('Content-Type', 'multipart/form-data; boundary=' + lim)
    tok = os.environ.get('VOICESTUDIO_TOKEN')
    if tok:
        req.add_header('Authorization', 'Bearer ' + tok)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        sys.exit(f'VoiceStudio a refusé la voix prête ({e.code}) : {e.read().decode("utf-8", "replace")[:500]}')
    except urllib.error.URLError as e:
        sys.exit(f'VoiceStudio ne répond pas à {URL} ({e.reason}). Lance outils/voicestudio/demarrer.sh.')


def preparer_voix_prete(nom):
    """Enregistre la voix prête dans VoiceStudio si elle n'y est pas encore ; renvoie son nom."""
    pretes = voix_pretes()
    if nom not in pretes:
        sys.exit(f'Voix prête inconnue : {nom}. Disponibles : {", ".join(pretes) or "aucune"}')
    v = pretes[nom]
    cible = v['nom_voicestudio']
    for e in voix_enregistrees():
        if cible in (e.get('name'), e.get('voice_id')):
            return cible
    print(f'Enregistrement de la voix prête « {cible} » dans VoiceStudio…', file=sys.stderr)
    envoyer_profil({'name': cible, 'ref_text': v['texte_reference'], 'language': v.get('langue', 'fr'),
                    'engine': 'voxcpm2'}, os.path.join(DOSSIER_PRETES, v['reference']))
    return cible


def prononciation(texte, genre=None):
    f = os.path.join(KIT, 'voix-pretes', 'prononciation.json')
    if os.path.exists(f):
        for mot, dit in json.load(open(f, encoding='utf-8')).items():
            if mot.startswith('_'):
                continue
            if isinstance(dit, dict):  # {"femme": …, "homme": …}
                dit = (genre and dit.get(genre)) or dit.get('femme') or dit.get('homme') or mot
            texte = re.sub(r'(?<!\w)' + re.escape(mot) + r'(?!\w)', dit, texte)
    return texte


def morceaux(texte, maxi):
    """Coupe un long texte en morceaux de phrases entières (l'API accepte 4096 caractères)."""
    phrases = re.split(r'(?<=[.!?…])\s+', texte.strip())
    out, cur = [], ''
    for p in phrases:
        if cur and len(cur) + 1 + len(p) > maxi:
            out.append(cur)
            cur = p
        else:
            cur = (cur + ' ' + p).strip()
    if cur:
        out.append(cur)
    return out


def duree(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fichier', nargs='?', help='texte de la voix off (voix.txt)')
    ap.add_argument('--texte', help='texte directement dans la commande')
    ap.add_argument('--sortie', default='work/voix_ia.wav')
    ap.add_argument('--moteur', default='voxcpm2', help='voxcpm2 (défaut, Apache-2.0), moss-tts-nano, kittentts… ou omnivoice (non commercial)')
    ap.add_argument('--voix', default='default', help='nom ou identifiant d\'une voix enregistrée dans VoiceStudio')
    ap.add_argument('--voix-prete', help='voix prête du kit (voix-pretes/voicestudio/voix.json), même voix à chaque fois')
    ap.add_argument('--voix-pretes', action='store_true', help='liste les voix prêtes du kit')
    ap.add_argument('--decrire', help='crée la voix à partir d\'une description (VoxCPM2 seulement)')
    ap.add_argument('--style', help='consigne de ton : « enthousiaste », « calme et posé »…')
    ap.add_argument('--langue', default='fr')
    ap.add_argument('--vitesse', type=float, default=1.0)
    ap.add_argument('--seed', type=int, default=None, help='rapproche les essais, sans garantir la même voix (VoxCPM2 varie) : pour une voix fixe, --voix-prete ou --voix')
    ap.add_argument('--essai', action='store_true', help='seulement la première phrase, pour écouter vite')
    ap.add_argument('--max', type=int, default=600, help='caractères par morceau pour un long texte')
    ap.add_argument('--sante', action='store_true', help='vérifie que VoiceStudio tourne')
    ap.add_argument('--liste-voix', action='store_true', help='voix enregistrées dans VoiceStudio')
    a = ap.parse_args()

    if a.sante:
        corps, _ = appel('/health', timeout=15)
        print(corps.decode('utf-8', 'replace'))
        return
    if a.voix_pretes:
        for k, v in voix_pretes().items():
            print(f"{k}\t{v.get('genre', '')}\t{v.get('ton', '')}\t(écouter : voix-pretes/voicestudio/{k}.mp3)")
        return
    if a.liste_voix:
        for v in voix_enregistrees():
            print(f"{v.get('voice_id')}\t{v.get('name')}\t{v.get('language') or ''}\t{v.get('type') or ''}")
        return

    if a.texte:
        texte = a.texte
    elif a.fichier:
        texte = open(a.fichier, encoding='utf-8').read()
    else:
        ap.error('donne un fichier texte ou --texte')
    genre = None
    if a.voix_prete:
        if a.decrire:
            ap.error('--voix-prete et --decrire ne vont pas ensemble')
        genre = voix_pretes().get(a.voix_prete, {}).get('genre')
        a.voix = preparer_voix_prete(a.voix_prete)
        a.moteur = 'voxcpm2'
    texte = prononciation(' '.join(texte.split()), genre)
    if a.moteur.lower() in NON_COMMERCIAL:
        print(f'⚠ Le moteur « {a.moteur} » a des poids sous licence NON COMMERCIALE : '
              'pas pour une pub ni une vidéo qui vend. Utilise voxcpm2.', file=sys.stderr)
    if a.decrire and a.moteur.lower() != 'voxcpm2':
        print('⚠ --decrire ne marche qu\'avec le moteur voxcpm2.', file=sys.stderr)

    parts = morceaux(texte, a.max)
    if a.essai:
        parts = morceaux(parts[0], 1)[:1]
    if len(parts) > 1 and a.decrire and a.seed is None:
        a.seed = 7
        print('⚠ Texte en plusieurs morceaux avec --decrire : la voix peut changer d\'un morceau à l\'autre. '
              'Pour une voix stable, utilise --voix-prete ou une voix enregistrée (--voix).', file=sys.stderr)

    os.makedirs(os.path.dirname(os.path.abspath(a.sortie)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='voix_studio_')
    fichiers = []
    for k, p in enumerate(parts, 1):
        req = {'model': a.moteur, 'input': p, 'voice': a.voix, 'language': a.langue,
               'response_format': 'wav', 'speed': a.vitesse}
        if a.decrire:
            req['description'] = a.decrire
        if a.style:
            req['instruct'] = a.style
        if a.seed is not None:
            req['seed'] = a.seed
        print(f'[{k}/{len(parts)}] {p[:70]}{"…" if len(p) > 70 else ""}', file=sys.stderr)
        corps, ctype = appel('/v1/audio/speech', json.dumps(req).encode('utf-8'))
        if not corps.startswith(b'RIFF'):
            sys.exit(f'Réponse inattendue ({ctype}) : {corps[:300]!r}')
        f = os.path.join(tmp, f'{k:03d}.wav')
        open(f, 'wb').write(corps)
        fichiers.append(f)

    if len(fichiers) == 1:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fichiers[0], a.sortie], check=True)
    else:
        liste = os.path.join(tmp, 'liste.txt')
        with open(liste, 'w') as L:
            for f in fichiers:
                L.write(f"file '{f}'\n")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, a.sortie], check=True)
    d = duree(a.sortie)
    if d <= 0:
        sys.exit('Le fichier produit ne se lit pas : vérifie le journal de VoiceStudio.')
    print(f'Voix off : {a.sortie} ({d:.1f} s, moteur {a.moteur}). '
          f'Vérifie qu\'elle ne crie pas : python3 {KIT}/scripts/voix_cri.py {a.sortie}')


if __name__ == '__main__':
    main()
