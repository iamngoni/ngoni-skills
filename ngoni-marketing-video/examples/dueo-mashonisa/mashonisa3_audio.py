"""Voice and synthesised effects for mashonisa v3, on the video clock. Writes assets/audio/vo-m3/{voice,fx}.wav"""
import json, os, sys, wave, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from mashonisa3_timeline import *
A = os.path.join(H, "../assets/audio/vo-m3"); sr = 48000; N = int(TOTAL * sr); rng = np.random.default_rng(3)
os.system(f"ffmpeg -loglevel error -y -i {A}/full.wav -ar {sr} -ac 1 {A}/full48.wav")
src = np.frombuffer(wave.open(f"{A}/full48.wav").readframes(10**9), np.int16) / 32768
def save(n, x):
    w = wave.open(f"{A}/{n}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def add(x, s, t, g=1.):
    i = int(t * sr); j = min(N, i + len(s)); x[i:j] += s[:j - i] * g
v = np.zeros(N); last = 0
for a, b, t in VO:
    assert t >= last - .01, (a, b, t, last); s = src[int(max(0, a - .04) * sr):int((b + .09) * sr)].copy(); f = int(.02 * sr); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); add(v, s, t - .04); last = t + b - a
save("voice", v)
T = lambda d: np.arange(int(d * sr)) / sr
def lp(x, k): c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k
x = np.zeros(N)
def tick(t, g=.5): d = T(.05); add(x, (np.sin(2 * np.pi * 1500 * d) * np.exp(-140 * d) + .5 * np.sin(2 * np.pi * 420 * d) * np.exp(-80 * d)), t, g)
def drip(t, f): d = T(.16); add(x, np.sin(2 * np.pi * (f * d + 900 * d * d)) * np.exp(-28 * d), t, .4)
def swish(t, dur, g, k=14): d = T(dur); add(x, lp(rng.normal(size=len(d)), k) * np.sin(np.pi * d / dur) ** 2, t, g)
def thud(t, g): d = T(.35); add(x, np.sin(2 * np.pi * (70 * d + 40 * np.exp(-30 * d) / -30)) * np.exp(-14 * d) + .3 * lp(rng.normal(size=len(d)), 6) * np.exp(-60 * d), t, g)
for t, f in ((3.75, 520), (4.15, 640), (4.4, 590)): drip(t, f)
d = T(3.2); fire = lp(rng.normal(size=len(d)), 40) * 1.6 * np.minimum(1, d / .3) * np.clip((3.0 - d) / .8, 0, 1)
for _ in range(95):
    i = int(rng.uniform(.05, 2.5) * sr); s = rng.normal(size=int(rng.uniform(.002, .012) * sr)); s *= np.exp(-np.arange(len(s)) / (len(s) / 4)) * rng.uniform(.1, .5); fire[i:i + len(s)] += s
swish(6.85, .5, .7, 8); add(x, fire, 6.95, .42)
swish(9.2, .75, .9); thud(9.93, .6)
W = json.load(open(sys.argv[1]))
for t in W["taps"]:
    if "drag" not in t: tick(when(t["frame"]))
for a, b, n in ((40, 74, 5), (74, 104, 4), (119, 141, 2), (349, 413, 12), (686, 710, 3)):
    for i in range(n): tick(when(a + (b - a) * (i + 2) / (n + 3)), .16)
d = T(1.2); add(x, lp(rng.normal(size=len(d)), 5) * (.35 + .65 * np.abs(np.sin(d * 17))) * np.sin(np.pi * d / 1.2), 30.15, .16)      # pen on glass
swish(35.45, .8, 1.0, 9); swish(38.4, .6, .9, 9); swish(54.4, .9, 1.0); swish(55.4, 1.0, 1.2); swish(56.75, .9, .8)
for f in (784, 1175): d = T(.7); add(x, np.sin(2 * np.pi * f * d) * np.exp(-6 * d), 20.75 + (f > 800) * .09, .14)       # the sum lands
save("fx", x * .5); print("ok")
