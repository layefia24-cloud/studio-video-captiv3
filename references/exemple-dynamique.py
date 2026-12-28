# Exemple complet : la vidéo « 5 codes photo » (palette néon). Lancé par scripts/dyn_rendu.sh <dossier> photo.
import sys; sys.path.insert(0, '<studio>/scripts')
from dyn_lib import *
D = '/chemin/vers/projets'  # contient photo/ (voix_finale.wav, work/words.json, build.py) et proj/ (images, et mascotte/ si tu as ton personnage)
W = mots(f'{D}/photo/work/words.json', fusions=[(['slash', 'identity', 'lock'], '/identitylock'), (['slash', 'studio', 'quality'], '/studioquality'),
         (['slash', 'upscale'], '/upscale'), (['slash', 'clean', 'up'], '/cleanup'), (['slash', 'pose', 'only'], '/poseonly')],
         corr={'chatgpt': 'ChatGPT', 'ia': 'IA'})
t = T(W); mot_cta(W, t)   # voix.txt dit « commente photo » (minuscules, bien prononcé) : affiché PHOTO
P = 'ph/'
b = []
# hook : avant/après tout de suite
b.append(B(0, 'dark', 'serieuse', [pill('CHALLENGE IA', y=.07), dict(k='price', label='Retouche chez le photographe', price='25 000 FCFA', y=.27, strike=t('photographe', end=True) - .1)]))
b.append(B(t('retoucher') - .1, 'panel', 'bras_croises', [wipe(P + 'A_terne.jpg', P + 'B.jpg', y=.27, w=.5, d=.15, len=.7)]))
b.append(B(t('tape'), 'dark', 'mains', [app('gpt', y=.17, bg='#10a37f', label='ChatGPT'), big('5 mots', y=.4, size=17, box=True, at=t('cinq'))], flash=True))
b.append(B(t('truc'), 'black', 'pensive', [lst([dict(t='/identitylock', s='garde ton visage'), dict(t='/studioquality', s='lumière studio'), dict(t='/upscale', s='rend net'),
          dict(t='/cleanup', s='enlève le fond'), dict(t='/poseonly', s='change la pose')], title='Réglages ChatGPT › Personnalisation', y=.27, rh=10, stagger=.22)]))
b.append(B(t('tapes'), 'dark', 'mains', [chat([dict(**{'from': 'me'}, text='/studioquality', at=t('tapes') + .3, mono=True, hot=True)], y=.27, h=40, title='ChatGPT')]))
cards = [('/identitylock', 1, 'Visage verrouillé', 'retouche sans changer ton visage', 'retouchée', 'A_terne', 'A'),
         ('/studioquality', 2, 'Lumière studio', 'comme sous des projecteurs', 'Lumière', 'A_sombre', 'B'),
         ('/upscale', 3, 'Photo nette', 'même une photo de 2015', 'vieille', 'A_flou', 'A'),
         ('/cleanup', 4, 'Fond propre', 'le linge ? disparu', 'linge', 'A', 'B')]
bgs = ['panel', 'dark', 'panel', 'dark']
for i, (code, n, ti, sub, mot_w, a, bb) in enumerate(cards):
    tc, tw = t(code), t(mot_w) - .15
    b.append(B(tc - .1, bgs[i], 'mains' if i % 2 else 'bras_croises', [card(n, code, ti, sub, y=.27, rays=True)], flash=True))
    b.append(B(tw, bgs[i], 'pouce' if i == 3 else 'serieuse', [wipe(P + a + '.jpg', P + bb + '.jpg', y=.27, d=.2, len=.8),
              dict(k='pill', text=code, y=.06, mono=True)]))
b[-1]['w'].append(stamp('DISPARU', y=.41, at=t('Disparu')))
b.append(B(t('cinquième') - .3, 'black', 'pensive', [big('#5', y=.24, size=30, col='acc', rays=True), big('le code secret', y=.42, size=6, at=t('presque'))], flash=True))
b.append(B(t('/poseonly') - .1, 'panel', 'mains', [card(5, '/poseonly', 'Nouvelle pose', 'ton visage reste le même', y=.27, rays=True)], flash=True))
b.append(B(t('change') - .15, 'dark', 'pouce', [wipe(P + 'B.jpg', P + 'C.jpg', y=.27, d=.2, len=.8, la='POSE 1', lb='POSE 2'), pill('/poseonly', y=.06, mono=True)]))
b.append(B(t('enchaîner') - .1, 'panel', 'mains', [chips(['/cleanup', '/studioquality'], y=.1, stagger=t('studio', 3) - t('enchaîner')),
          wipe(P + 'A.jpg', P + 'B.jpg', y=.33, w=.42, d=t('studio', 3) - t('enchaîner') + .2, len=.8)]))
b.append(B(t('Deux', 2) - .05, 'black', 'bras_croises', [big('2 mots', y=.18, size=20, box=True), big('0 photographe', y=.36, size=12, col='acc', at=t('Zéro'))], flash=True))
b.append(B(t('texte') - .1, 'dark', 'mains', [dict(k='docs', items=[dict(t='Le prompt', icon='📋'), dict(t='+10 codes', icon='🔑'), dict(t='Exemples', icon='🖼️')], y=.26)]))
# fin : on tape le mot en commentaire, puis au moins 3 s avec le mot en très grand et ce qu'on reçoit
fin, tf = fin_recompense(t, 'PHOTO')
b.append(B(t('commente') - .2, 'dark', 'pouce', [comment('PHOTO', y=.27, type=.3)]))
b.append(B(tf, 'black', 'pouce', recompense('PHOTO', [dict(t='Le guide', icon='📸'), dict(t='À coller', icon='📋'), dict(t='+ 10 codes', icon='✨')],
          tf, y=.1, sous='guide + 10 codes, en DM'), flash=True))
cfg = ecrire(f'{D}/proj/photo.json', 'neon', W, b, fin=fin,
             cles=[('photographe', 1), ('cinq', 1), ('/identitylock', 1), ('/studioquality', 1), ('/upscale', 1), ('/cleanup', 1), ('Disparu', 1),
                   ('/poseonly', 1), ('Zéro', 1), ('PHOTO', -1)])
print(len(W), 'mots', cfg['duration'], 's', len(b), 'scènes')
print(bruitages(cfg, f'{D}/proj/photo_sfx.json')[:5])
