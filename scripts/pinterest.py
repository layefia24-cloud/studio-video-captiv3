#!/usr/bin/env python3
"""Récupère des vidéos et des images d'illustration depuis Pinterest, avec la fiche de leurs sources.

Exemples :
  python3 pinterest.py https://pin.it/abc123                          # une épingle (lien court ou long)
  python3 pinterest.py https://www.pinterest.com/pin/123456789/ --out illus
  python3 pinterest.py https://www.pinterest.com/compte/mon-tableau/ --max 30   # un tableau
  python3 pinterest.py --cherche "pâtisserie vidéo verticale" --max 20          # une recherche
  python3 pinterest.py --cherche "boutique de sacs" --videos --max 10           # seulement les vidéos

Chaque fichier arrive dans le dossier de sortie (par défaut ./pinterest) sous le nom de son fichier Pinterest,
et sources.json liste pour chacun : l'épingle, son auteur, son titre et le site d'origine.
Les vidéos HLS de Pinterest sont converties en .mp4 (yt-dlp + ffmpeg).

Ces contenus appartiennent à leurs créateurs : sers-t'en comme illustration de travail ou d'inspiration,
et pour une vidéo publiée ou vendue à un client, garde le lien de l'épingle (sources.json) et
privilégie les contenus dont tu as l'accord de l'auteur ou une licence claire.

Réseau : la session doit pouvoir joindre www.pinterest.com, pinterest.com, pin.it, i.pinimg.com et v1.pinimg.com.
"""
import argparse, json, os, shutil, subprocess, sys, urllib.parse
from pathlib import Path

VIDEO_EXT = {'.mp4', '.m3u8', '.mov', '.webm'}


def ensure_tools():
    missing = [t for t in ('gallery-dl', 'yt-dlp') if not shutil.which(t)]
    if missing:
        for args in (['--break-system-packages'], []):
            r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'gallery-dl', 'yt-dlp', *args], capture_output=True)
            if r.returncode == 0: break
    missing = [t for t in ('gallery-dl', 'yt-dlp') if not shutil.which(t)]
    if missing: sys.exit('✗ outils manquants : ' + ', '.join(missing) + ' (pip install gallery-dl yt-dlp)')


def to_mp4(path: Path):
    """Pinterest sert parfois la vidéo en flux HLS : on la remet en .mp4 lisible partout."""
    if path.suffix == '.mp4': return path
    out = path.with_suffix('.mp4')
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(path), '-c', 'copy', '-movflags', '+faststart', str(out)])
    if r.returncode != 0:
        r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(path), '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', str(out)])
    if r.returncode == 0 and out.exists():
        path.unlink(missing_ok=True); return out
    return path


def main():
    ap = argparse.ArgumentParser(description='Vidéos et images d\'illustration depuis Pinterest')
    ap.add_argument('urls', nargs='*', help='liens d\'épingles, de tableaux ou de recherches Pinterest (pin.it accepté)')
    ap.add_argument('--cherche', help='mots-clés : lance une recherche Pinterest')
    ap.add_argument('--out', default='pinterest', help='dossier de sortie (défaut : ./pinterest)')
    ap.add_argument('--max', type=int, default=25, help='nombre maximum d\'épingles par lien (défaut : 25)')
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--videos', action='store_true', help='garder seulement les vidéos')
    g.add_argument('--images', action='store_true', help='garder seulement les images')
    a = ap.parse_args()

    urls = list(a.urls)
    if a.cherche:
        urls.append('https://www.pinterest.com/search/pins/?q=' + urllib.parse.quote(a.cherche))
    if not urls: ap.error('donne au moins un lien Pinterest ou --cherche "mots-clés"')
    ensure_tools()

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    meta_dir = out / '.meta'; meta_dir.mkdir(exist_ok=True)
    cmd = ['gallery-dl', '--range', f'1-{a.max}', '-D', str(out), '-f', '{filename}.{extension}',
           '--write-metadata', '-o', 'videos=' + ('false' if a.images else 'true'), '--no-mtime']
    if a.videos: cmd += ['--filter', "extension in ('mp4','m3u8','mov','webm')"]
    print('→ téléchargement depuis Pinterest…', flush=True)
    r = subprocess.run(cmd + urls)
    if r.returncode not in (0, 4):   # 4 = certaines épingles sans média, le reste est arrivé
        print('✗ gallery-dl a échoué (code', r.returncode, ') : vérifie le lien et que la session peut joindre pinterest.com et pinimg.com', file=sys.stderr)

    sources_path = out / 'sources.json'
    sources = json.loads(sources_path.read_text()) if sources_path.exists() else {}
    for js in sorted(out.glob('*.json')):
        if js.name == 'sources.json': continue
        media = out / js.name[:-5]
        try: m = json.loads(js.read_text())
        except Exception: m = {}
        js.replace(meta_dir / js.name)
        if not media.exists(): continue
        if media.suffix.lower() in VIDEO_EXT: media = to_mp4(media)
        if a.videos and media.suffix.lower() not in VIDEO_EXT: media.unlink(missing_ok=True); continue
        who = (m.get('native_creator') or m.get('origin_pinner') or m.get('pinner') or {})
        sources[media.name] = {
            'type': 'vidéo' if media.suffix.lower() in VIDEO_EXT else 'image',
            'epingle': f"https://www.pinterest.com/pin/{m['id']}/" if str(m.get('id', '')).isdigit() else None,
            'fichier_origine': m.get('url'),
            'taille': f"{m.get('width')}x{m.get('height')}" if m.get('width') else None,
            'auteur': who.get('username') or who.get('full_name'),
            'titre': (m.get('grid_title') or m.get('title') or m.get('description') or '').strip()[:140],
            'site_origine': m.get('link'),
        }
    sources_path.write_text(json.dumps(sources, ensure_ascii=False, indent=2))
    vids = sum(1 for v in sources.values() if v['type'] == 'vidéo'); imgs = len(sources) - vids
    print(f'✓ {vids} vidéo(s) et {imgs} image(s) dans {out}/ — sources dans {sources_path}')


if __name__ == '__main__':
    main()
