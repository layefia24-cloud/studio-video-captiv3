#!/usr/bin/env python3
"""Récupère la voix off d'une vidéo existante (enlève musique et bruitages).

  python3 separe_voix.py video.mp4 --out voix.wav

Utilise le modèle libre MDX-Net « Kim_Vocal_2 » (ONNX, téléchargé une fois depuis Hugging Face
dans ~/.cache/studio-captiv/) et onnxruntime (déjà installé avec faster-whisper). Ensuite :
  python3 audio.py voix.wav --out voix.wav   (-14 LUFS)
"""
import sys, os, subprocess, tempfile, argparse, urllib.request, numpy as np, wave, onnxruntime as ort
ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--out', default='voix.wav'); A = ap.parse_args()
MOD = os.path.expanduser('~/.cache/studio-captiv/Kim_Vocal_2.onnx')
if not os.path.exists(MOD):
    os.makedirs(os.path.dirname(MOD), exist_ok=True); print('téléchargement du modèle (65 Mo)…')
    urllib.request.urlretrieve('https://huggingface.co/aaatmy/uvr-mdx-net-onnx/resolve/main/Kim_Vocal_2.onnx', MOD)
TMP = tempfile.mktemp(suffix='.wav')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', A.video, '-vn', '-ac', '2', '-ar', '44100', TMP], check=True)
sys.argv = [sys.argv[0], MOD, TMP, A.out]
NFFT, HOP, DT, DF = 7680, 1024, 256, 3072
CH = HOP * (DT - 1); TRIM = NFFT // 2; GEN = CH - 2 * TRIM
win = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(NFFT) / NFFT)).astype(np.float32)

def stft(x):  # x: (C, N) -> (C, F, T) complex, center=True
    xp = np.pad(x, ((0, 0), (NFFT // 2, NFFT // 2)), mode='reflect')
    T = 1 + (xp.shape[1] - NFFT) // HOP
    idx = np.arange(NFFT)[None, :] + HOP * np.arange(T)[:, None]
    fr = xp[:, idx] * win
    return np.fft.rfft(fr, axis=-1).transpose(0, 2, 1)

def istft(S, n):  # S: (C, F, T)
    fr = np.fft.irfft(S.transpose(0, 2, 1), n=NFFT, axis=-1) * win
    C, T, _ = fr.shape; L = NFFT + HOP * (T - 1)
    out = np.zeros((C, L), np.float32); ws = np.zeros(L, np.float32)
    for t in range(T):
        out[:, t * HOP:t * HOP + NFFT] += fr[:, t]; ws[t * HOP:t * HOP + NFFT] += win ** 2
    out /= np.maximum(ws, 1e-8)
    return out[:, NFFT // 2:NFFT // 2 + n]

sess = ort.InferenceSession(sys.argv[1], providers=['CPUExecutionProvider'])
w = wave.open(sys.argv[2]); sr = w.getframerate(); nc = w.getnchannels()
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, nc).T / 32768
if nc == 1: a = np.vstack([a, a])
n = a.shape[1]; pad = GEN - n % GEN
mix = np.concatenate([np.zeros((2, TRIM), np.float32), a, np.zeros((2, pad + TRIM), np.float32)], 1)
res = []
for i in range(0, n + pad, GEN):
    ck = mix[:, i:i + CH]
    S = stft(ck)[:, :DF, :DT]
    inp = np.stack([S[0].real, S[0].imag, S[1].real, S[1].imag])[None].astype(np.float32)
    o = sess.run(None, {'input': inp})[0][0]
    Sc = np.zeros((2, NFFT // 2 + 1, DT), np.complex64)
    Sc[0, :DF] = o[0] + 1j * o[1]; Sc[1, :DF] = o[2] + 1j * o[3]
    res.append(istft(Sc, CH)[:, TRIM:-TRIM])
v = np.concatenate(res, 1)[:, :n]
v = np.clip(v, -1, 1)
o = wave.open(sys.argv[3], 'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((v.T * 32767).astype(np.int16).tobytes()); o.close()
print('ok', sys.argv[3])
