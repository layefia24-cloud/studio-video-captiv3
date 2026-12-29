#!/usr/bin/env python3
"""Prépare une face caméra pour film.html.

  python3 preparer.py ma_video.mp4 <travail> --cartes clip1.mp4 clip2.mp4 ... --plans tel=main.mp4 hall=lieu.mp4 [--detoure modele.ts]

Dans <travail> : film.html (copie à adapter) et p/
  p/r/0001.jpg…       la personne, plein cadre (1080x1920, 30 images/s)
  p/b/0001.webp…      la personne sans son fond (avec --detoure)
  p/v/0_01.jpg…       les petites vidéos qui vivent dans les cartes (14 cartes, les clips tournent s'il y en a moins)
  p/br/<nom>_001.jpg  les plans de coupe ; <nom>.jpg = leur image du milieu
--detoure : modèle Robust Video Matting au format TorchScript (rvm_mobilenetv3_fp32.torchscript), à télécharger sur
  github.com/PeterL1n/RobustVideoMatting (licence GPL-3.0, non fourni dans le kit). Demande torch et opencv.
"""
import argparse, glob, os, shutil, subprocess, sys
CADRE = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920'
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)
def detourer(modele, P):
    import cv2, numpy as np, torch
    m = torch.jit.load(modele, map_location='cpu').eval(); r = [None] * 4; F = sorted(glob.glob(P + '/r/*.jpg'))
    with torch.no_grad():
        for k in range(-6, len(F)):                                     # six images d'élan : le détourage est stable dès la première
            f = cv2.imread(F[min(abs(k), len(F) - 1)]); x = cv2.cvtColor(cv2.resize(f, (720, 1280)), cv2.COLOR_BGR2RGB)
            _, a, *r = m(torch.from_numpy(x).permute(2, 0, 1)[None].float() / 255, *r, downsample_ratio=.4)
            if k < 0: continue
            a = np.clip((cv2.resize(a[0, 0].numpy(), (1080, 1920), interpolation=cv2.INTER_CUBIC) - .12) / .78, 0, 1)
            cv2.imwrite(f'{P}/b/{k + 1:04d}.webp', np.dstack([f, (a * 255).astype('u1')]), [cv2.IMWRITE_WEBP_QUALITY, 88])
            if k % 60 == 0: print(f'détourage {k}/{len(F)}', flush=True)
def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('video'); q.add_argument('travail'); q.add_argument('--cartes', nargs='*', default=[]); q.add_argument('--plans', nargs='*', default=[]); q.add_argument('--detoure')
    a = q.parse_args(); P = os.path.join(a.travail, 'p'); ici = os.path.dirname(os.path.abspath(__file__))
    for d in 'r b v br o'.split(): os.makedirs(f'{P}/{d}', exist_ok=True)
    if not os.path.exists(a.travail + '/film.html'): shutil.copy(ici + '/film.html', a.travail)
    shutil.copy(ici + '/../../scripts/logos/claude.png', P + '/o/claude.png')
    ff('-i', a.video, '-vf', f'fps=30,{CADRE},unsharp=5:5:.5', '-q:v', 2, f'{P}/r/%04d.jpg')
    for n in range(14 if a.cartes else 0):
        c = a.cartes[n % len(a.cartes)]; ff('-ss', n // len(a.cartes) * .7, '-stream_loop', 3, '-i', c, '-vf', 'fps=15,scale=360:640:force_original_aspect_ratio=increase,crop=360:640', '-frames:v', 24, '-q:v', 3, f'{P}/v/{n}_%02d.jpg')
    for x in a.plans:
        nom, c = x.split('=', 1); ff('-stream_loop', 3, '-i', c, '-vf', f'fps=30,{CADRE}', '-frames:v', 48, '-q:v', 2, f'{P}/br/{nom}_%03d.jpg'); shutil.copy(f'{P}/br/{nom}_024.jpg', f'{P}/br/{nom}.jpg')
    if a.detoure: detourer(a.detoure, P)
    n = len(glob.glob(P + '/r/*.jpg')); print(f'✓ {n} images. Dans film.html : N_IMAGES={n}, puis SEG (morceaux de voix gardés), SUB (sous-titres) et window.image (scènes).')
if __name__ == '__main__': main()
