"""Original instrumental bed (numpy synthesis): soft plucks over a warm pad, 92 bpm. Usage: make_bed.py out.wav seconds"""
import sys, wave, numpy as np
out, secs = sys.argv[1], float(sys.argv[2]); sr = 48000; n = int(sr * secs); rng = np.random.default_rng(7)
beat = 60 / 92; L = np.zeros(n + sr * 4); R = np.zeros(n + sr * 4)
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(sig, t, pan, g):
    i = int(t * sr)
    if i >= n: return
    j = min(len(L), i + len(sig)); s = sig[: j - i] * g
    L[i:j] += s * np.cos((pan + 1) * np.pi / 4); R[i:j] += s * np.sin((pan + 1) * np.pi / 4)
def pluck(m, d=1.9):
    t = np.arange(int(d * sr)) / sr; h = f(m)
    s = np.sin(2*np.pi*h*t) * np.exp(-3.0*t) + .32*np.sin(2*np.pi*h*2.0*t) * np.exp(-6*t) + .14*np.sin(2*np.pi*h*5.4*t) * np.exp(-22*t)
    return s * np.minimum(1, t / .003)
def pad(ms, d):
    t = np.arange(int(d * sr)) / sr; s = sum(np.sin(2*np.pi*f(m)*k*t + p) for m in ms for k, p in ((1.0, 0), (1.003, 1.3), (.997, 2.1))) / (3 * len(ms))
    e = np.minimum(1, t / .9) * np.minimum(1, (d - t) / 1.1); return s * np.clip(e, 0, 1)
def bass(m, d):
    t = np.arange(int(d * sr)) / sr; return (np.sin(2*np.pi*f(m)*t) + .25*np.sin(4*np.pi*f(m)*t)) * np.minimum(1, t/.015) * np.exp(-1.6*t)
def shaker():
    t = np.arange(int(.07 * sr)) / sr; x = np.diff(rng.normal(size=len(t) + 1)); return x * np.exp(-60 * t)
chords = [(50, [62, 66, 69, 73]), (47, [62, 66, 69, 71]), (43, [62, 67, 71, 74]), (45, [61, 64, 69, 73])]   # D  Bm  G  A
pat = [0, 2, 1, 3, 2, 1, 3, 2]
for bar in range(int(secs / (4 * beat)) + 1):
    b, c = chords[bar % 4]; t0 = bar * 4 * beat
    add(pad(c, 4 * beat + 1.0), t0, 0, .16); add(bass(b, 2 * beat), t0, 0, .30); add(bass(b, 1.5 * beat), t0 + 2.5 * beat, 0, .18)
    for k, p in enumerate(pat):
        if bar % 4 == 3 and k == 7: continue
        add(pluck(c[p] + (12 if k in (3, 6) else 0)), t0 + k * beat / 2 + rng.normal(0, .004), -.35 if k % 2 else .35, .20 * (1 if k % 4 == 0 else .72))
    if bar >= 1:
        for k in range(8): add(shaker(), t0 + k * beat / 2, .15, .022 if k % 2 else .012)
x = np.stack([L[:n], R[:n]], 1)
for d, g in ((.031, .18), (.057, .14), (.093, .11), (.151, .08)):          # a little room
    k = int(d * sr); y = np.zeros_like(x); y[k:] = x[:-k, ::-1]; x = x + g * y
x = np.tanh(x * 1.1); x *= .8 / np.abs(x).max()
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
