"""Recale les mots de la fin (à partir du dernier « Et commente ») sur la transcription brute de whisper.
   python3 recale_fin.py <dossier>      (après aligne.py)
aligne.py interpole quand whisper n'écrit pas le mot comme le script (« commande » pour « commente »,
« tu es » pour « t'es ») : la fin se tasse et le mot à commenter s'affiche trop tard. On reprend ici les vrais temps."""
import json, sys, re, hashlib
d = sys.argv[1]
A = json.load(open(d + '/work/words.json')); R = json.load(open(d + '/work/words_whisper.json'))
n = lambda w: re.sub(r"[^\w']", '', w.lower())
ia = max(i for i in range(len(A) - 1) if n(A[i][0]) == 'et' and n(A[i + 1][0]).startswith('comment'))
ir = max(i for i in range(len(R) - 1) if n(R[i][0]) == 'et' and n(R[i + 1][0]).startswith('comm'))
j = ir; out = []
for k in range(ia, len(A)):
    if j >= len(R): sys.exit(f'transcription trop courte au mot {A[k][0]} : vérifie la fin à l’oreille')
    s, e = R[j][1], R[j][2]
    if n(A[k][0]) == "t'es" and n(R[j][0]) == 'tu' and j + 1 < len(R): e = R[j + 1][2]; j += 1
    A[k][1], A[k][2] = s, e; out.append(f'{A[k][0]}@{s}'); j += 1
if j != len(R): print('mots de whisper en trop à la fin :', [w[0] for w in R[j:]])
json.dump(A, open(d + '/work/words.json', 'w'), ensure_ascii=False)
# empreinte pour aligne.py : ce fichier est déjà aligné, ce n'est pas une nouvelle transcription
open(d + '/work/words.json.aligne', 'w').write(hashlib.md5(open(d + '/work/words.json', 'rb').read()).hexdigest())
print(' '.join(out))
print('Transcription de la fin :', ' '.join(w[0] for w in R[ir:]))
