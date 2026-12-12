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
  python3 voix_studio.py --figer voix/essai_a.wav --nom homme_grave --genre homme --ton "grave, posé" --decrire "…"
  python3 voix_studio.py --cloner ma_voix.ogg --nom ma_voix --genre femme --accord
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


PHRASE_DEMO = 'Avec Studio Captive, tu crées des vidéos qui arrêtent le scroll, juste avec ton téléphone.'


def preparer_reference(source, dest, maxi=20.0):
    """Audio quelconque (wav, mp3, m4a, note vocale WhatsApp .ogg…) → wav mono propre, ≤ maxi s, coupé sur un silence."""
    import numpy as np
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', source, '-ac', '1', '-ar', '24000',
                        '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
                               'silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                        '-f', 's16le', '-'], capture_output=True)
    if r.returncode or not r.stdout:
        sys.exit(f'Impossible de lire {source} : {r.stderr.decode("utf-8", "replace")[:300]}')
    x = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768
    sr = 24000
    if len(x) < 3 * sr:
        sys.exit('Enregistrement trop court : il faut au moins 3 s de voix (idéal : 8 à 15 s, une seule personne, sans musique).')
    if len(x) > maxi * sr:  # coupe au silence le plus proche avant maxi
        fen = int(0.05 * sr)
        lo, hi = int((maxi - 6) * sr), int(maxi * sr)
        en = [float(np.sqrt(np.mean(x[i:i + fen] ** 2))) for i in range(lo, hi - fen, fen)]
        x = x[:lo + fen * int(np.argmin(en)) + fen // 2]
    pic = float(np.max(np.abs(x)))
    if pic > 0:
        x = x * (0.89 / pic)
    import wave
    with wave.open(dest, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    return len(x) / sr


def transcrire(wav, langue):
    import numpy as np
    from faster_whisper import WhisperModel
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                       capture_output=True, check=True)
    x = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768
    segs, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(x, language=langue, beam_size=5)
    return ' '.join(sg.text.strip() for sg in segs).strip()


def ajouter_voix_prete(a, clone):
    nom = re.sub(r'[^a-z0-9_]+', '_', (a.nom or '').lower()).strip('_')
    if not nom:
        sys.exit('Donne un nom à la voix : --nom ma_voix')
    if clone and not a.accord:
        sys.exit('Cloner une voix : seulement TA voix, ou une voix dont tu as l\'accord écrit.\n'
                 'Relance avec --accord pour confirmer.')
    f = os.path.join(DOSSIER_PRETES, 'voix.json')
    fiche = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    if nom in fiche and not a.remplacer:
        sys.exit(f'La voix prête « {nom} » existe déjà. Choisis un autre --nom, ou ajoute --remplacer.')
    os.makedirs(DOSSIER_PRETES, exist_ok=True)
    ref = os.path.join(DOSSIER_PRETES, nom + '.wav')
    d = preparer_reference(a.cloner or a.figer, ref)
    print(f'Référence : {ref} ({d:.1f} s). Transcription…', file=sys.stderr)
    texte_ref = a.texte_ref or transcrire(ref, a.langue)
    if not texte_ref:
        sys.exit('Aucune parole reconnue dans l\'enregistrement.')
    nom_vs = 'Kit ' + nom.replace('_', ' ')
    entree = {'nom_voicestudio': nom_vs, 'genre': a.genre or '', 'ton': a.ton or '', 'langue': a.langue,
              'reference': nom + '.wav', 'texte_reference': texte_ref}
    if clone:
        entree['clone'] = 'voix réelle, utilisée avec accord'
    if a.decrire:
        entree['description'] = a.decrire
    fiche[nom] = entree
    json.dump(fiche, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(f, 'a').write('\n')
    if a.remplacer:
        for e in voix_enregistrees():
            if e.get('name') == nom_vs:
                req = urllib.request.Request(URL + '/profiles/' + e['voice_id'], method='DELETE')
                urllib.request.urlopen(req, timeout=30).read()
    print(f'Texte reconnu : « {texte_ref} »', file=sys.stderr)
    return nom


def crie(wav):
    """True si voix_cri.py trouve une zone criée, False sinon, None s'il ne peut pas juger."""
    r = subprocess.run([sys.executable, os.path.join(KIT, 'scripts', 'voix_cri.py'), wav], capture_output=True, text=True)
    if 'aucune zone criée' in r.stdout:
        return False
    return True if r.returncode == 0 and r.stdout.strip() else None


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
    ap.add_argument('--cloner', metavar='ENREGISTREMENT', help='ajoute une voix prête à partir d\'un enregistrement réel (avec --nom et --accord)')
    ap.add_argument('--figer', metavar='ESSAI', help='ajoute un essai --decrire réussi aux voix prêtes (avec --nom)')
    ap.add_argument('--nom', help='nom de la voix prête à créer (--cloner, --figer)')
    ap.add_argument('--genre', choices=['femme', 'homme'], help='pour --cloner/--figer (prononciations)')
    ap.add_argument('--ton', help='pour --cloner/--figer : « dynamique, souriant »…')
    ap.add_argument('--texte-ref', help='texte exact dit dans l\'enregistrement (sinon transcrit automatiquement)')
    ap.add_argument('--accord', action='store_true', help='je confirme : c\'est ma voix, ou j\'ai l\'accord écrit de la personne')
    ap.add_argument('--remplacer', action='store_true', help='remplace une voix prête du même nom')
    ap.add_argument('--decrire', help='crée la voix à partir d\'une description (VoxCPM2 seulement)')
    ap.add_argument('--style', help='consigne de ton : « enthousiaste », « calme et posé »…')
    ap.add_argument('--langue', default='fr')
    ap.add_argument('--vitesse', type=float, default=1.0)
    ap.add_argument('--seed', type=int, default=None, help='rapproche les essais, sans garantir la même voix (VoxCPM2 varie) : pour une voix fixe, --voix-prete ou --voix')
    ap.add_argument('--essai', action='store_true', help='seulement la première phrase, pour écouter vite')
    ap.add_argument('--max', type=int, default=600, help='caractères par morceau pour un long texte')
    ap.add_argument('--essais-cri', type=int, default=3, help='régénère un morceau qui crie, jusqu\'à N fois (1 = jamais)')
    ap.add_argument('--sante', action='store_true', help='vérifie que VoiceStudio tourne')
    ap.add_argument('--liste-voix', action='store_true', help='voix enregistrées dans VoiceStudio')
    a = ap.parse_args()

    if a.sante:
        corps, _ = appel('/health', timeout=15)
        print(corps.decode('utf-8', 'replace'))
        return
    if a.voix_pretes:
        pretes = sorted(voix_pretes().items(), key=lambda kv: not kv[1].get('recommandee'))
        for k, v in pretes:
            ex = f" + pub complète : voix-pretes/voicestudio/{v['exemple']}" if v.get('exemple') else ''
            print(f"{'★ ' if v.get('recommandee') else '  '}{k}\t{v.get('genre', '')}\t{v.get('ton', '')}\t(écouter : voix-pretes/voicestudio/{k}.mp3{ex})")
        print('★ = à proposer en premier')
        return
    if a.liste_voix:
        for v in voix_enregistrees():
            print(f"{v.get('voice_id')}\t{v.get('name')}\t{v.get('language') or ''}\t{v.get('type') or ''}")
        return

    if a.cloner or a.figer:
        nom = ajouter_voix_prete(a, clone=bool(a.cloner))
        a.voix_prete, a.decrire, a.seed = nom, None, None
        texte = a.texte or PHRASE_DEMO
        if a.sortie == ap.get_default('sortie'):
            a.sortie = os.path.join(DOSSIER_PRETES, nom + '.mp3')
        print('Échantillon de la nouvelle voix…', file=sys.stderr)
    elif a.texte:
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
    # les corrections de prononciation sont écrites pour le français
    texte = prononciation(' '.join(texte.split()), genre) if a.langue == 'fr' else ' '.join(texte.split())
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
        f = os.path.join(tmp, f'{k:03d}.wav')
        for essai in range(1, a.essais_cri + 1):
            corps, ctype = appel('/v1/audio/speech', json.dumps(req).encode('utf-8'))
            if not corps.startswith(b'RIFF'):
                sys.exit(f'Réponse inattendue ({ctype}) : {corps[:300]!r}')
            open(f, 'wb').write(corps)
            if crie(f) is False:
                break
            if essai < a.essais_cri:
                print(f'   voix trop forte par endroits : je régénère ce morceau ({essai + 1}/{a.essais_cri})', file=sys.stderr)
            else:
                print('   ⚠ ce morceau crie encore un peu : écoute-le, ou relance.', file=sys.stderr)
        fichiers.append(f)

    mp3 = ['-b:a', '128k'] if a.sortie.lower().endswith('.mp3') else []
    if len(fichiers) == 1:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fichiers[0], *mp3, a.sortie], check=True)
    else:
        liste = os.path.join(tmp, 'liste.txt')
        with open(liste, 'w') as L:
            for f in fichiers:
                L.write(f"file '{f}'\n")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, *mp3, a.sortie], check=True)
    d = duree(a.sortie)
    if d <= 0:
        sys.exit('Le fichier produit ne se lit pas : vérifie le journal de VoiceStudio.')
    print(f'Voix off : {a.sortie} ({d:.1f} s, moteur {a.moteur}). Contrôle « cri » fait morceau par morceau.')


if __name__ == '__main__':
    main()
