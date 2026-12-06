#!/usr/bin/env python3
"""Transcrit l'enregistrement d'un module avec les mots minutés (faster-whisper, français).

Usage : python3 transcrire.py enregistrements/m02.mp4 --out travail/tr_m02.json [--modele medium]
Sortie : [{"s": début, "e": fin, "t": "phrase", "w": [[début, fin, "mot"], ...]}, ...] en temps SOURCE
(avant accélération). Écrit aussi un .txt lisible (une phrase par ligne, numérotée) pour écrire les ancres.
"""
import argparse, json, os
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('--out', required=True)
ap.add_argument('--modele', default='medium'); ap.add_argument('--langue', default='fr')
ap.add_argument('--vocabulaire', default='Claude, Claude Code, look book, hook, script, studio, module',
                help='mots à bien écrire (marques, outils), séparés par des virgules')
a = ap.parse_args()
m = WhisperModel(a.modele, device='cpu', compute_type='int8')
segs, _ = m.transcribe(a.src, language=a.langue, word_timestamps=True, vad_filter=True,
                       initial_prompt=a.vocabulaire)
out = []
for s in segs:
    out.append(dict(s=round(s.start, 2), e=round(s.end, 2), t=s.text.strip(),
                    w=[[round(w.start, 2), round(w.end, 2), w.word] for w in (s.words or [])]))
    print(f'{s.start:7.1f}  {s.text.strip()}', flush=True)
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
json.dump(out, open(a.out, 'w'), ensure_ascii=False)
open(os.path.splitext(a.out)[0] + '.txt', 'w').write(''.join(f'{i}\t{s["s"]:.1f}\t{s["t"]}\n' for i, s in enumerate(out)))
print('écrit', a.out, len(out), 'phrases')
