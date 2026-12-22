"""Synthesised effects and the cut voiceover, placed on a video's clock."""
import os, wave, numpy as np
sr = 48000
T = lambda d: np.arange(int(d * sr)) / sr
def lp(x, k): c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k
class Track:
    def __init__(s, seconds, seed=3): s.N = int(seconds * sr); s.x = np.zeros(s.N); s.rng = np.random.default_rng(seed)
    def add(s, w, t, g=1.):
        i = int(max(0, t) * sr); j = min(s.N, i + len(w))
        if j > i: s.x[i:j] += w[:j - i] * g
        return s
    def noise(s, d): return s.rng.normal(size=len(T(d)))
    def tick(s, t, g=.5): d = T(.05); return s.add(np.sin(2 * np.pi * 1500 * d) * np.exp(-140 * d) + .5 * np.sin(2 * np.pi * 420 * d) * np.exp(-80 * d), t, g)
    def swish(s, t, dur=.6, g=1., k=12): d = T(dur); return s.add(lp(s.noise(dur), k)[:len(d)] * np.sin(np.pi * d / dur) ** 2, t, g)
    def thud(s, t, g=.6): d = T(.35); return s.add(np.sin(2 * np.pi * (70 * d + 40 * np.exp(-30 * d) / -30)) * np.exp(-14 * d) + .3 * lp(s.noise(.35), 6)[:len(d)] * np.exp(-60 * d), t, g)
    def coin(s, t, g=.12): d = T(.4); f = s.rng.uniform(3300, 5200); return s.add((np.sin(2 * np.pi * f * d) + .6 * np.sin(2 * np.pi * f * 1.52 * d) + .3 * np.sin(2 * np.pi * f * 2.3 * d)) * np.exp(-s.rng.uniform(16, 34) * d), t, g * s.rng.uniform(.5, 1))
    def tear(s, t, g=.3): d = T(.13); return s.add(np.diff(s.noise(.13), prepend=0) * (.3 + .7 * s.rng.random(len(d))) * np.sin(np.pi * d / .13), t, g)
    def pop(s, t, g=.35): d = T(.12); return s.add(np.sin(2 * np.pi * (260 * d + 1500 * d * d)) * np.exp(-32 * d), t, g)
    def chime(s, t, notes=(784, 1175), g=.14):
        for i, f in enumerate(notes): d = T(.8); s.add(np.sin(2 * np.pi * f * d) * np.exp(-6 * d), t + i * .09, g)
        return s
    def taps(s, log, when, skip=()):
        for t in log["taps"]:
            if "drag" not in t and not any(a <= t["frame"] < b for a, b in skip): s.tick(when(t["frame"]))
        return s
    def save(s, path, g=1.):
        w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(s.x * g, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def voice(folder, cuts, seconds):
    os.system(f"ffmpeg -loglevel error -y -i {folder}/full.wav -ar {sr} -ac 1 {folder}/full48.wav"); src = np.frombuffer(wave.open(f"{folder}/full48.wav").readframes(10**9), np.int16) / 32768; tr = Track(seconds); last = 0
    for a, b, t in cuts:
        assert t >= last - .01, (a, b, t, last); w = src[int(max(0, a - .04) * sr):int((b + .09) * sr)].copy(); f = int(.02 * sr); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f); tr.add(w, t - .04); last = t + b - a
    tr.save(f"{folder}/voice.wav")
