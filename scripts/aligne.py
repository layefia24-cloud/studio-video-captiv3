"""Aligne le texte exact de voix.txt sur les temps de whisper : python3 aligne.py <dossier>
<dossier>/work/words.json vient de prepare.py --words ; on le garde dans work/words_whisper.json et on réécrit
work/words.json avec les mots exacts du script (orthographe, ponctuation, mot à commenter en minuscules)."""
import sys, json, difflib, unicodedata, re, shutil, os, hashlib
d = sys.argv[1]
def n(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn' and c.isalnum())
src = os.path.join(d, 'work', 'words_whisper.json')
fw = os.path.join(d, 'work', 'words.json'); mk = fw + '.aligne'
h = lambda f: hashlib.md5(open(f, 'rb').read()).hexdigest()
# words.json déjà aligné par nous (empreinte identique) : on repart de la copie de whisper ; sinon c'est une
# nouvelle transcription (prepare.py relancé), qui remplace la copie
if not (os.path.exists(src) and os.path.exists(mk) and open(mk).read() == h(fw)):
    shutil.copy(fw, src)
W = json.load(open(src))
txt = open(os.path.join(d, 'voix.txt')).read().replace('…', '… ')
# « ? » et « : » restent collés au mot précédent
txt = re.sub(r'\s+([?:!;])', r' \1', txt)
toks = []
for w in txt.split():
    if w in '?:!;' and toks: toks[-1] += ' ' + w
    else: toks.append(w)
a = [n(w[0]) for w in W]; b = [n(x) for x in toks]
out = [None] * len(toks)
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if op == 'equal':
        for k in range(j2 - j1): out[j1 + k] = [toks[j1 + k], W[i1 + k][1], W[i1 + k][2]]
    elif op == 'replace':
        t0, t1 = W[i1][1], W[i2 - 1][2]; m = j2 - j1
        for k in range(m): out[j1 + k] = [toks[j1 + k], round(t0 + (t1 - t0) * k / m, 2), round(t0 + (t1 - t0) * (k + 1) / m, 2)]
# mots du script absents de whisper : interpolés entre les voisins
for j in range(len(out)):
    if out[j] is None:
        p = next((out[k][2] for k in range(j - 1, -1, -1) if out[k]), 0)
        q = next((out[k][1] for k in range(j + 1, len(out)) if out[k]), p + .3)
        miss = [k for k in range(j, len(out)) if out[k] is None]
        run = 1
        while j + run < len(out) and out[j + run] is None: run += 1
        for k in range(run): out[j + k] = [toks[j + k], round(p + (q - p) * k / run, 2), round(p + (q - p) * (k + 1) / run, 2)]
json.dump(out, open(fw, 'w'), ensure_ascii=False); open(mk, 'w').write(h(fw))
print(' '.join(f'{w}@{s}' for w, s, e in out))
