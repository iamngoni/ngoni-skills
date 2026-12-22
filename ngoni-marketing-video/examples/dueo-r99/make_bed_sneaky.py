"""Sneaky bed for the R99 video: plucked double bass, brushes and a few minor vibes at 96 bpm. Original, synthesised."""
import sys, wave, numpy as np
out, secs = sys.argv[1], float(sys.argv[2]); sr = 48000; n = int(sr * secs); rng = np.random.default_rng(4); b = 60 / 96; X = np.zeros((2, n + sr * 3)); f = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(s, t, g, p=0):
    i = int(t * sr); j = min(X.shape[1], i + len(s))
    if j > i: X[0, i:j] += s[:j - i] * g * np.cos((p + 1) * np.pi / 4); X[1, i:j] += s[:j - i] * g * np.sin((p + 1) * np.pi / 4)
def bass(m): t = np.arange(int(.7 * sr)) / sr; h = f(m); return (np.sin(2*np.pi*h*t) + .5*np.sin(4*np.pi*h*t)*np.exp(-5*t) + .25*np.sin(6*np.pi*h*t)*np.exp(-9*t)) * np.minimum(1, t/.006) * np.exp(-4.2*t)
def vibe(m): t = np.arange(int(1.8 * sr)) / sr; h = f(m); return (np.sin(2*np.pi*h*t) + .3*np.sin(8*np.pi*h*t)*np.exp(-9*t)) * (1 + .25*np.sin(2*np.pi*5*t)) * np.exp(-2.4*t) * np.minimum(1, t/.004)
def brush(d): t = np.arange(int(d * sr)) / sr; s = rng.normal(size=len(t)); return (s - np.convolve(s, np.ones(6)/6, "same")) * np.sin(np.pi*t/d) ** 1.5
line = [38, 41, 43, 44, 45, 44, 43, 41, 38, 41, 43, 44, 48, 45, 44, 41]; t = 0; k = 0
while t < secs:
    sw = b * .66; add(bass(line[k % 16]), t, .5, -.1)
    if k % 4 == 3: add(bass(line[(k + 1) % 16] - 1), t + sw, .25, -.1)
    add(brush(.12), t + (b * .02), .05 if k % 2 else .025, .3); add(brush(.05), t + sw, .03, .35)
    if k % 8 in (2, 5): add(vibe((62, 65, 68, 69)[(k // 4) % 4]), t + sw, .1, .4); add(vibe((69, 72, 74, 77)[(k // 4) % 4]), t + sw, .06, .4)
    t += b; k += 1
X = X[:, :n]; X *= np.clip(np.minimum(np.arange(n) / sr / .4, (secs - np.arange(n) / sr) / 1.5), 0, 1); X *= .5 / np.abs(X).max()
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((X.T * 32767).astype(np.int16).tobytes()); w.close()
