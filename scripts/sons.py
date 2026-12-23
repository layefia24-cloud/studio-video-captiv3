#!/usr/bin/env python3
"""Trouver ou fabriquer un vrai bruitage, libre pour un usage commercial. Trois sources :

  python3 sons.py ui                                   liste des sons d'interface (UI SFX, déjà dans le kit)
  python3 sons.py ui success --pack minimal --out ok.mp3
  python3 sons.py creer "a cash register" --out caisse.wav       un son décrit en ANGLAIS (Earshot, à installer
                                                       une fois : bash outils/sons/installer.sh)
  python3 sons.py openverse "door slam"                recherche en ligne (Openverse), numérotée
  python3 sons.py openverse "door slam" --prendre 2 --out porte.mp3
  python3 sons.py openverse "dakar market" --images --prendre 1 --out marche.jpg

Openverse : par défaut, seulement le domaine public et CC0 (usage commercial, aucun nom à citer). --credit ajoute
CC BY et CC BY-SA : usage commercial permis, mais il faut CITER l'auteur (la ligne à copier est écrite dans
credits_sons.txt, à côté du fichier). Les licences « non commercial » et « pas de modification » ne sont jamais
proposées. Openverse limite le nombre de recherches sans compte : pour un quota à soi, mettre OPENVERSE_CLIENT_ID et
OPENVERSE_CLIENT_SECRET dans les variables de l'environnement.
Le fichier obtenu se pose sur la vidéo avec sfx.py : [[1.2, "caisse.wav"], [3.4, "ui:minimal/success"]]
"""
import argparse, json, os, shutil, subprocess, sys, urllib.error, urllib.parse, urllib.request
ICI = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(ICI, '..', 'outils', 'sons', 'uisfx')
API = os.environ.get('OPENVERSE_API', 'https://api.openverse.org/v1')
AGENT = {'User-Agent': 'studio-video/1.0'}


def chemin_ui(pack, nom):
    """fichier d'un son UI SFX ; arrêt avec la liste si le nom n'existe pas"""
    m = json.load(open(os.path.join(UI, 'manifest.json')))
    noms = [c['name'] for c in m['cues']]; packs = sorted({a['pack'] for a in m['assets']})
    if pack not in packs: raise SystemExit(f"pack inconnu : {pack} ({', '.join(packs)})")
    if nom not in noms: raise SystemExit(f"son UI SFX inconnu : {nom} ({', '.join(noms)})")
    return os.path.join(UI, 'sounds', pack, nom + '.mp3')


def ouvrir(url, data=None, entetes=None):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={**AGENT, **(entetes or {})}), timeout=30)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise SystemExit("✗ Openverse : trop de recherches pour le moment (limite sans compte). Réessaie plus tard, "
                             "ou utilise « sons.py creer » ou « sons.py ui », qui marchent sans internet.")
        raise SystemExit(f"✗ {urllib.parse.urlsplit(url).netloc} a répondu {e.code}")
    except (urllib.error.URLError, TimeoutError) as e:
        raise SystemExit(f"✗ {urllib.parse.urlsplit(url).netloc} injoignable : {getattr(e, 'reason', e)}")


def openverse(a):
    ent = {}
    cid, sec = os.environ.get('OPENVERSE_CLIENT_ID'), os.environ.get('OPENVERSE_CLIENT_SECRET')
    if cid and sec:
        d = urllib.parse.urlencode({'grant_type': 'client_credentials', 'client_id': cid, 'client_secret': sec}).encode()
        ent = {'Authorization': 'Bearer ' + json.load(ouvrir(API + '/auth_tokens/token/', d))['access_token']}
    permis = ['cc0', 'pdm'] + (['by', 'by-sa'] if a.credit else [])
    q = {'q': a.quoi, 'license': ','.join(permis), 'page_size': 15}
    res = json.load(ouvrir(f"{API}/{'images' if a.images else 'audio'}/?" + urllib.parse.urlencode(q), entetes=ent)).get('results', [])
    res = [r for r in res if r.get('license') in permis and str(r.get('url', '')).startswith('https://')]  # licence revérifiée ici
    if not res: raise SystemExit("aucun résultat : essaie d'autres mots en anglais" + ('' if a.credit else ', ou --credit'))
    if not a.prendre:
        for i, r in enumerate(res, 1):
            d = f"{r['duration'] / 1000:.1f} s" if r.get('duration') else f"{r.get('width')}x{r.get('height')}"
            print(f"{i:2}. {r.get('title')} | {d} | {r['license']} | {r.get('creator')} | {r.get('foreign_landing_url')}")
        return print('→ ajoute --prendre N --out fichier')
    if not 1 <= a.prendre <= len(res): raise SystemExit(f"--prendre : entre 1 et {len(res)}")
    r = res[a.prendre - 1]; out = a.out or ('image.jpg' if a.images else 'son.mp3')
    rep = ouvrir(r['url']); typ = rep.headers.get('Content-Type', '')
    if not typ.startswith(('image/',) if a.images else ('audio/', 'application/ogg', 'application/octet-stream')):
        raise SystemExit(f"✗ le lien ne donne pas le bon type de fichier ({typ})")
    with open(out, 'wb') as f: shutil.copyfileobj(rep, f)
    citer = r['license'] in ('by', 'by-sa')
    txt = r.get('attribution') or f"\"{r.get('title')}\" par {r.get('creator')}, licence {r['license']}"
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), 'credits_sons.txt'), 'a') as f:
        f.write(f"{os.path.basename(out)} | {'À CITER' if citer else 'aucune citation obligatoire'} | {txt} | {r.get('foreign_landing_url')}\n")
    print(f"✓ {out} ({r['license']})" + (f"\n⚠ à citer dans la description : {txt}" if citer else ''))


def creer(a):
    base = os.environ.get('STUDIO_SONS', os.path.expanduser('~/.local/share/studio-sons'))
    exe = os.path.join(base, 'earshot', 'bin', 'earshot')
    if not os.path.exists(exe): raise SystemExit("Earshot n'est pas installé : bash outils/sons/installer.sh")
    r = subprocess.run([exe, 'make', a.quoi, '-o', a.out or 'son.wav'] + (['--sound', a.son] if a.son else []), capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    if r.returncode: sys.exit(r.returncode)
    if 'earshot makes no' in r.stdout: print("⚠ ce son n'existe pas dans Earshot : le fichier n'est que le plus proche. Change les mots ou cherche dans Openverse.")
    if ', clean)' not in r.stdout: print('⚠ défaut signalé dans le son : à refaire')


def ui(a):
    m = json.load(open(os.path.join(UI, 'manifest.json')))
    if not a.quoi:
        for c in m['categories']: print(f"{c['id']:14} " + ', '.join(x['name'] for x in m['cues'] if x['category'] == c['id']))
        return print('packs : ' + ', '.join(sorted({x['pack'] for x in m['assets']})))
    src = chemin_ui(a.pack, a.quoi); out = a.out or f'{a.quoi}.mp3'; shutil.copyfile(src, out); print(f'✓ {out} (CC0)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('ui'); p.add_argument('quoi', nargs='?'); p.add_argument('--pack', default='minimal'); p.add_argument('--out')
    p = sp.add_parser('creer'); p.add_argument('quoi'); p.add_argument('--son', help='choisir un modèle précis (id donné sur la ligne « also »)'); p.add_argument('--out')
    p = sp.add_parser('openverse'); p.add_argument('quoi'); p.add_argument('--images', action='store_true')
    p.add_argument('--credit', action='store_true', help='accepter aussi CC BY et CC BY-SA (auteur à citer)')
    p.add_argument('--prendre', type=int, metavar='N'); p.add_argument('--out')
    a = ap.parse_args(); {'ui': ui, 'creer': creer, 'openverse': openverse}[a.cmd](a)
