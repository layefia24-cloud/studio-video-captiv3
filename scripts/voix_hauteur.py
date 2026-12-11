"""Baisse la hauteur de la voix sur des fenêtres données, timbre gardé (rubberband) : python3 voix_hauteur.py in.wav out.wav 0.9 12.3-13.5 ..."""
import tempfile, os
import sys, subprocess, soundfile as sf, numpy as np
src, dst, p = sys.argv[1], sys.argv[2], sys.argv[3]
a, sr = sf.read(src)
if a.ndim > 1: a = a.mean(1)
o = a.copy()
for seg in sys.argv[4:]:
    t0, t1 = map(float, seg.split('-'))
    i0, i1 = int(t0 * sr), min(len(a), int(t1 * sr))
    tmp = tempfile.mkdtemp(); s1, s2 = os.path.join(tmp, 'seg.wav'), os.path.join(tmp, 'seg2.wav')
    sf.write(s1, a[i0:i1], sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', s1, '-af', f'rubberband=pitch={p}:formant=preserved', s2], check=True)
    b, _ = sf.read(s2); b = b[:i1 - i0]
    if len(b) < i1 - i0: b = np.pad(b, (0, i1 - i0 - len(b)))
    f = int(.02 * sr); r = np.linspace(0, 1, f)
    if i0 > 0: b[:f] = a[i0:i0 + f] * (1 - r) + b[:f] * r
    if i1 < len(a): b[-f:] = b[-f:] * (1 - r) + a[i1 - f:i1] * r
    o[i0:i1] = b
sf.write(dst, o, sr)
