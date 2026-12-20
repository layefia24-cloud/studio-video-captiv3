#!/usr/bin/env python3
"""Voix off IA gratuite en français ou en wolof avec OmniVoice (k2-fsa, plus de 600 langues).
Licence : le code est en Apache 2.0, mais le modèle pré-entraîné est en CC-BY-NC (fiche k2-fsa/OmniVoice
sur Hugging Face) : pas d'usage commercial. Pour une pub ou une vidéo client, utilise voix_studio.py (voxcpm2).

Usage :
  python3 tts.py voix.txt                       (français, voix féminine par défaut -> work/voix_ia.wav)
  python3 tts.py voix.txt --lang wo --words     (wolof)
Puis :  python3 prepare.py work/voix_ia.wav --audio-only            (crée work/voix.wav normalisée)
  - français : ajoute --words à prepare.py pour les mots minutés (faster-whisper) ;
  - wolof : faster-whisper ne connaît pas le wolof, donc garde le work/words.json écrit ici par --words
    (temps estimés à partir du texte, phrase par phrase).

Faire choisir la voix à l'utilisateur (6 échantillons sur le début de SON texte, ~2 à 3 min sans carte graphique) :
  python3 tts.py voix.txt --catalogue femme      (ou homme)  -> voix/01_….wav + voix/01_….pt, etc.
  Fais écouter les .wav, l'utilisateur choisit un numéro, puis :
  python3 tts.py voix.txt --voix voix/03_….pt    -> toute la voix off avec exactement la voix choisie.
  Garde le .pt choisi : la même voix resservira pour toutes ses vidéos.

Voix prêtes du kit (choisies par STUDIO CAPTIV, dossier voix-pretes/, échantillon .mp3 à côté de chaque voix) :
  python3 tts.py --liste-voix                          liste les voix prêtes
  python3 tts.py voix.txt --voix homme_fr_pub_adulte   toute la voix off avec cette voix
  La langue, l'accent et la vitesse de chaque voix sont appliqués automatiquement (--lang / --speed restent possibles).
  Les voix « _wo_ » parlent wolof : le texte doit être en wolof.

Choisir la voix soi-même (la même voix est gardée sur toutes les phrases) :
  (rien)                         voix féminine française par défaut : "female, young adult, moderate pitch", --seed 0
  --instruct "female, low pitch" voix décrite, attributs en anglais séparés par des virgules :
                                 male / female ; child, teenager, young adult, middle-aged, elderly ;
                                 very low pitch … very high pitch ; whisper. Moins stable en wolof : écoute avant de livrer.
  --seed 7                       autre voix pour la même description
  --ref ma_voix.wav --ref-text "texte exact dit dans l'extrait"
                                 voix clonée depuis un extrait de 3 à 10 s, de préférence dans la même langue.
                                 UNIQUEMENT avec l'accord de la personne dont c'est la voix.
  --garder-voix voix_marque.pt   enregistre la voix obtenue ; --voix voix_marque.pt la réutilise sur les vidéos suivantes.

Dépendances : pip install omnivoice soundfile   (installe aussi PyTorch, plusieurs Go)
              ou :  bash setup.sh
Au premier lancement, le modèle (~3,1 Go) est téléchargé depuis huggingface.co dans ~/.cache/huggingface/.
Si Hugging Face est bloqué : export HF_ENDPOINT="https://hf-mirror.com", sinon voix enregistrée par l'utilisateur.
Sans carte graphique, compte environ 5 s de calcul par seconde de voix (--steps 16 : deux fois plus rapide).
Écris les nombres en lettres. Une voix IA doit rester générique : jamais la voix d'une vraie personne sans son accord écrit.
"""
import argparse, os, re, sys

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('texte', nargs='?', help='fichier texte (ou le texte lui-même)')
ap.add_argument('--out', default='work/voix_ia.wav')
ap.add_argument('--lang', default=None, help='fr (français), wo (wolof), ou tout code pris en charge par OmniVoice')
ap.add_argument('--instruct', default='female, young adult, moderate pitch', help='description de la voix (en anglais), ex. "male, low pitch"')
ap.add_argument('--ref', help='extrait audio de 3 à 10 s à cloner (avec accord de la personne)')
ap.add_argument('--ref-text', help="texte exact dit dans l'extrait --ref")
ap.add_argument('--voix', help='nom d\'une voix prête (voir --liste-voix) ou voix enregistrée avec --garder-voix (.pt)')
ap.add_argument('--liste-voix', action='store_true', help='liste les voix prêtes du kit')
ap.add_argument('--garder-voix', help='enregistre la voix utilisée dans ce fichier .pt')
ap.add_argument('--speed', type=float, default=None, help='> 1 plus rapide, < 1 plus lent')
ap.add_argument('--pause', type=float, default=None, help='silence entre les phrases (s) ; par défaut celui de la voix prête, sinon 0,15')
ap.add_argument('--steps', type=int, default=32, help='étapes de calcul (16 = deux fois plus rapide, un peu moins net)')
ap.add_argument('--seed', type=int, default=0, help='change la voix choisie automatiquement')
ap.add_argument('--words', action='store_true', help='écrit aussi words.json (temps des mots estimés) à côté de --out')
ap.add_argument('--catalogue', choices=['femme', 'homme'], help='écrit 6 échantillons de voix dans --out (dossier, par défaut voix/) pour faire choisir')
ap.add_argument('--model', default='k2-fsa/OmniVoice')
a = ap.parse_args()
import json
PRETES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voix-pretes')
CAT = json.load(open(os.path.join(PRETES, 'voix.json'), encoding='utf-8')) if os.path.exists(os.path.join(PRETES, 'voix.json')) else {}
if a.liste_voix:
    for nom, v in CAT.items(): print(f"{nom:42} {v['description']}  (échantillon : voix-pretes/{nom}.mp3)")
    sys.exit(0)
if not a.texte:
    ap.error('texte manquant')
if a.voix and not os.path.exists(a.voix):
    nom = os.path.basename(a.voix).removesuffix('.pt')
    if nom not in CAT:
        sys.exit(f'voix inconnue : {a.voix}  (voir  tts.py --liste-voix)')
    a.voix = os.path.join(PRETES, nom + '.pt')
    TEXTE_FR = CAT[nom]['langue'] == 'français'
    HOMME = CAT[nom].get('genre') == 'homme'
    if a.lang is None: a.lang = CAT[nom]['lang']
    if a.speed is None: a.speed = CAT[nom]['speed']
    if a.pause is None: a.pause = CAT[nom].get('pause')
    print(f"Voix prête : {nom} — {CAT[nom]['description']}", flush=True)
a.lang = a.lang or 'fr'; a.speed = a.speed or 1.0
if a.pause is None: a.pause = 0.15
if 'TEXTE_FR' not in dir(): TEXTE_FR = a.lang == 'fr'
# Voix d'homme ou de femme : sert à choisir l'écriture phonétique (« plusse » / « pluce »). Fichier .pt inconnu : homme.
if 'HOMME' not in dir(): HOMME = bool(a.voix) or bool(re.search(r'\bmale\b', a.instruct))
if a.ref and not a.ref_text:
    sys.exit("--ref demande --ref-text (le texte exact dit dans l'extrait)")

txt = open(a.texte, encoding='utf-8').read().strip() if os.path.exists(a.texte) else a.texte.strip()
parts = [p.strip() for p in re.split(r'(?<=[.!?…])\s+|\n+', txt) if p.strip()]
if not parts:
    sys.exit('texte vide')

# Prononciation : seul le texte envoyé à la voix change, les sous-titres (words.json) gardent l'orthographe.
# « plus » : le moteur dit toujours « plu ». Quand le « s » s'entend (davantage, en plus, de plus, plus de…),
# on l'écrit « pluce » (voix de femme) ou « plusse » (voix d'homme), les écritures retenues à l'écoute.
# Autres mots mal dits : voix-pretes/prononciation.json  {"mot": "écriture"} ou {"mot": {"femme": "…", "homme": "…"}}.
PRON = {}
_pf = os.path.join(PRETES, 'prononciation.json')
if os.path.exists(_pf):
    PRON = {k: v for k, v in json.load(open(_pf, encoding='utf-8')).items() if not k.startswith('_')}
_APO = "'’"
_NEG_APRES = {'jamais', 'rien', 'personne', 'aucun', 'aucune', 'guère'}
_S_APRES = {'de', 'des', 'du', 'que', "d'", "qu'"}
_PRONOMS = {'il', 'elle', 'ils', 'elles', 'je', "j'", 'tu', 'on', 'nous', 'vous', "c'", 'ce', 'ça', 'cela',
            'le', 'la', 'les', "l'", 'un', 'une', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son', 'sa', 'ses',
            'notre', 'nos', 'votre', 'vos', 'leur', 'leurs', 'et', 'mais', 'si', 'tout', 'toute', 'tous'}

def _casse(modele, mot):
    if modele.isupper() and len(modele) > 1: return mot.upper()
    if modele[:1].isupper(): return mot[:1].upper() + mot[1:]
    return mot

def _plus_s(av, ap):
    # av : mots avant « plus » dans la proposition ; ap : mots après (minuscules, apostrophe gardée).
    for j in range(len(av) - 1, -1, -1):            # « ne … plus » / « n'… plus » : négation, pas de s
        if av[j] in ('pas', 'jamais', 'rien', 'point'): break
        if av[j] in ('ne', "n'"): return False
    prec = av[-1] if av else ''
    if prec == 'non': return False                  # « non plus »
    if not ap: return True                          # fin de proposition : « j'en veux plus », « en plus »
    suiv = ap[0]
    if suiv in _NEG_APRES: return False             # « plus jamais », « plus rien »
    if suiv in _S_APRES or suiv[:1].isdigit(): return True
    if prec in ('en', 'de') and suiv in _PRONOMS: return True   # « et en plus il… »
    return False                                    # « plus grand », « plus tard », « plus important »

def prononcer(p, homme):
    if not TEXTE_FR: return p
    ecrit = 'plusse' if homme else 'pluce'
    morceaux = re.split(r'([,;:.!?…—–()"«»\n]+)', p)
    for k in range(0, len(morceaux), 2):
        prop = morceaux[k]
        mots = [(m.start(), m.end(), m.group().lower().replace('’', "'"))
                for m in re.finditer(r"[\w]+[" + _APO + r"]?", prop)]
        rep = []
        for i, (d, f, w) in enumerate(mots):
            if w == 'plus' and _plus_s([x[2] for x in mots[:i]], [x[2] for x in mots[i + 1:]]):
                rep.append((d, f, _casse(prop[d:f], ecrit)))
        for d, f, r in reversed(rep):
            prop = prop[:d] + r + prop[f:]
        morceaux[k] = prop
    p = ''.join(morceaux)
    for mot, v in PRON.items():
        if isinstance(v, dict): v = v.get('homme' if homme else 'femme') or next(iter(v.values()))
        p = re.sub(r'(?<!\w)' + re.escape(mot) + r'(?!\w)', lambda m: _casse(m.group(), v), p, flags=re.I)
    return p

a_dire = [prononcer(p, HOMME) for p in parts]
for p, q in zip(parts, a_dire):
    if p != q: print('prononcé :', q, flush=True)

try:
    import numpy as np, soundfile as sf, torch
    from omnivoice import OmniVoice, VoiceClonePrompt
except ImportError:
    sys.exit('OmniVoice absent : lance  bash setup.sh  (ou pip install omnivoice soundfile)')

if torch.cuda.is_available(): dev, dt = 'cuda:0', torch.float16
elif getattr(torch.backends, 'mps', None) and torch.backends.mps.is_available(): dev, dt = 'mps', torch.float16
else: dev, dt = 'cpu', torch.float32
torch.manual_seed(a.seed); np.random.seed(a.seed)
print(f'Chargement du modèle OmniVoice ({dev})…', flush=True)
m = OmniVoice.from_pretrained(a.model, device_map=dev, dtype=dt)
sr = m.sampling_rate
opts = dict(language=a.lang, speed=a.speed, num_step=a.steps)

CATALOGUE = {
    'femme': [('01_jeune_moyenne', 'female, young adult, moderate pitch', 0),
              ('02_jeune_aigue', 'female, young adult, high pitch', 0),
              ('03_jeune_grave', 'female, young adult, low pitch', 0),
              ('04_adulte_moyenne', 'female, middle-aged, moderate pitch', 0),
              ('05_adulte_grave', 'female, middle-aged, low pitch', 0),
              ('06_jeune_moyenne_bis', 'female, young adult, moderate pitch', 7)],
    'homme': [('01_jeune_moyenne', 'male, young adult, moderate pitch', 0),
              ('02_jeune_grave', 'male, young adult, low pitch', 0),
              ('03_adulte_moyenne', 'male, middle-aged, moderate pitch', 1),
              ('04_adulte_grave', 'male, middle-aged, very low pitch', 0),
              ('05_senior', 'male, elderly, moderate pitch', 0),
              ('06_jeune_moyenne_bis', 'male, young adult, moderate pitch', 3)],
}
if a.catalogue:
    # Échantillon = début du texte de l'utilisateur (1 à 2 phrases, 25 mots au plus).
    ech, n = [], 0
    for p in parts:
        if ech and n + len(p.split()) > 25: break
        ech.append(p); n += len(p.split())
    ech = ' '.join(ech)
    d = a.out if a.out != 'work/voix_ia.wav' else 'voix'
    os.makedirs(d, exist_ok=True)
    def voisee(x):
        # Part du temps où la voix est « parlée » (pas chuchotée) : un tirage raté tombe sous 40 %.
        try:
            import librosa
            y = librosa.resample(x, orig_sr=sr, target_sr=16000)
            return float(librosa.pyin(y, fmin=60, fmax=600, sr=16000)[1].mean())
        except Exception:
            return 1.0
    for nom, ins, seed in CATALOGUE[a.catalogue]:
        print('Échantillon', nom, '…', flush=True)
        for essai in range(3):
            torch.manual_seed(seed + 10 * essai); np.random.seed(seed + 10 * essai)
            s = np.asarray(m.generate(text=prononcer(ech, bool(re.search(r'\bmale\b', ins))), instruct=ins, **opts)[0], dtype=np.float32)
            if voisee(s) >= 0.4: break
            print('  voix chuchotée, nouvel essai', flush=True)
        sf.write(os.path.join(d, nom + '.wav'), np.asarray(s, dtype=np.float32), sr)
        m.create_voice_clone_prompt(ref_audio=(torch.from_numpy(np.asarray(s, dtype=np.float32)), sr), ref_text=ech).save(os.path.join(d, nom + '.pt'))
    print(f'{len(CATALOGUE[a.catalogue])} voix dans {d}/ : fais écouter les .wav, puis  tts.py <texte> --voix {d}/<numéro choisi>.pt')
    sys.exit(0)

# Voix : enregistrée, clonée, ou fixée à partir de la première phrase pour rester identique sur toute la vidéo.
prompt, out, first = None, [], None
if a.voix:
    prompt = VoiceClonePrompt.load(a.voix)
elif a.ref:
    prompt = m.create_voice_clone_prompt(ref_audio=a.ref, ref_text=a.ref_text)
else:
    print(f'[1/{len(parts)}]', parts[0], flush=True)
    first = m.generate(text=a_dire[0], instruct=a.instruct, **opts)[0]
    prompt = m.create_voice_clone_prompt(ref_audio=(torch.from_numpy(first), sr), ref_text=a_dire[0])
if a.garder_voix:
    prompt.save(a.garder_voix); print('Voix enregistrée :', a.garder_voix)

def phrase_ok(x, p):
    # Durée parlée attendue : une voix normale tient 20 à 30 lettres par seconde parlée ; au-delà de 45, la phrase a été avalée.
    lettres = len(re.sub(r'[^\w]', '', p))
    f = max(1, int(sr * 0.05)); n = len(x) // f
    if n == 0: return False
    rms = np.sqrt((x[:n * f].reshape(n, f) ** 2).mean(1))
    parle = (rms > max(0.02, 0.25 * float(np.percentile(rms, 95)))).sum() * 0.05
    return parle >= lettres / 45 / max(a.speed, 0.5)

def rogner(x, marge=0.06):
    # Chaque phrase sort avec son propre silence au début et à la fin (souvent 0,1 à 0,25 s) :
    # on le retire, en gardant une petite marge pour ne pas couper les finales douces (s, f, ch),
    # afin que l'écart entre deux phrases soit seulement --pause.
    f = max(1, int(sr * 0.01)); n = len(x) // f
    if n == 0: return x
    rms = np.sqrt((x[:n * f].reshape(n, f) ** 2).mean(1))
    voix = np.nonzero(rms > max(0.005, 0.03 * float(rms.max())))[0]
    if not len(voix): return x
    # Fin : certaines voix (surtout décontractées) finissent la phrase par un souffle ou une traîne
    # de 0,3 à 0,6 s ; on coupe après la dernière syllabe nette (30 % du niveau de la voix) + 0,1 s, en fondu.
    nette = np.nonzero(rms > 0.3 * float(np.percentile(rms, 95)))[0]
    m_ = int(sr * marge)
    fin = min((voix[-1] + 1) * f + m_, (nette[-1] + 1) * f + int(sr * 0.1)) if len(nette) else (voix[-1] + 1) * f + m_
    # Début : même chose pour l'inspiration avant la phrase (on garde 0,1 s avant la première syllabe nette).
    debut = max(voix[0] * f - m_, nette[0] * f - int(sr * 0.1)) if len(nette) else voix[0] * f - m_
    # Hauteur de la voix : un gloussement (bien plus aigu que la voix) ou un souffle (non voisé) en fin
    # de phrase est assez fort pour passer le seuil d'énergie ; on coupe 0,15 s après la dernière
    # syllabe voisée à hauteur normale (assez pour une consonne finale : s, k, t), et 0,15 s avant la première.
    try:
        import librosa
        h = 512; y16 = librosa.resample(x, orig_sr=sr, target_sr=16000)
        f0, v, _ = librosa.pyin(y16, fmin=60, fmax=700, sr=16000, hop_length=h)
        med = float(np.nanmedian(f0[v])) if v.any() else 0
        ok = np.nonzero(v & (f0 > med / 1.6) & (f0 < med * 1.6))[0] if med else []
        if len(ok):
            fin = min(fin, int(((ok[-1] + 1) * h / 16000 + 0.15) * sr))
            debut = max(debut, int((ok[0] * h / 16000 - 0.15) * sr))
    except Exception:
        pass
    y = x[max(0, debut): min(len(x), fin)].copy()
    k = min(len(y), int(sr * 0.03)); y[len(y) - k:] *= np.linspace(1, 0, k, dtype=np.float32)
    return y

segs, t = [], 0.0
for i, (p, q) in enumerate(zip(parts, a_dire)):
    if i == 0 and first is not None:
        s = first
    else:
        print(f'[{i + 1}/{len(parts)}]', p, flush=True)
        s = m.generate(text=q, voice_clone_prompt=prompt, **opts)[0]
        # Contrôle : une phrase avalée (trop courte ou presque muette) est refaite avec un autre tirage,
        # puis, pour un texte français lu avec un accent marqué, avec l'accent léger (langue fr).
        for essai in range(3):
            if phrase_ok(np.asarray(s, dtype=np.float32), q): break
            o = dict(opts)
            if essai == 2:
                if not (TEXTE_FR and a.lang != 'fr'): break
                o['language'] = 'fr'
            print('  phrase mal lue, nouvel essai', flush=True)
            torch.manual_seed(a.seed + 100 + essai); np.random.seed(a.seed + 100 + essai)
            s = m.generate(text=q, voice_clone_prompt=prompt, **o)[0]
    s = rogner(np.asarray(s, dtype=np.float32))
    segs.append((p, t, t + len(s) / sr)); t += len(s) / sr + a.pause
    out += [s, np.zeros(int(sr * a.pause), dtype=np.float32)]

os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
sf.write(a.out, np.concatenate(out), sr)
print('Voix écrite :', a.out, f'({t:.1f} s, langue {a.lang})')

if a.words:
    # Temps des mots estimés : chaque phrase est répartie selon la longueur des mots (le début et la fin de phrase sont exacts).
    W = []
    for p, t0, t1 in segs:
        ws = p.split(); pad = min(0.12, (t1 - t0) * 0.05)
        a0, a1 = t0 + pad, t1 - pad; tot = sum(len(w) + 1 for w in ws); c = a0
        for w in ws:
            d = (a1 - a0) * (len(w) + 1) / tot
            W.append([w, round(c, 2), round(c + d, 2)]); c += d
    import json
    wp = os.path.join(os.path.dirname(a.out) or '.', 'words.json')
    json.dump(W, open(wp, 'w'), ensure_ascii=False)
    print('mots :', len(W), '->', wp)
