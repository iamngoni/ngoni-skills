"""Voice and effects for the R99 video. Usage: r99_audio.py <walk log.json>"""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from r99_timeline import *
import sound_kit as S
A = f"{H}/../assets/audio/vo-r99"; S.voice(A, VO, TOTAL); x = S.Track(TOTAL); d = S.T(TOTAL)
def buzz(a, b, g=.05): q = S.T(b - a); x.add((np.sin(2 * np.pi * 100 * q) + .5 * np.sin(2 * np.pi * 200 * q) + .3 * np.sin(2 * np.pi * 400 * q)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 23 * q))), a, g)
for a, b in ((0, 13.9), (28.4, 31.6), (57, 63.2)): q = S.T(b - a); x.add(np.sin(2 * np.pi * 50 * q) * np.minimum(1, np.minimum(q, (b - a) - q) * 2), a, .05)   # the fridge
for a, b in ((2.5, 2.95), (3.0, 3.1), (3.5, 3.7), (60.7, 61.35)): buzz(a, b)
for t in (2.55, 2.8, 3.05, 3.55, 60.75, 60.95, 61.2): x.tick(t, .3)
x.swish(3.12, .3, 1.0, 5); x.tear(3.25, .2)
n = 3.5
while n < COIN - .1:   # the coin spins, faster as it falls over
    k = (n - 3.5) / (COIN - 3.5); x.coin(n, .05 + .05 * k); n += .2 * (1 - k) ** .8 + .018
x.coin(COIN, .14); x.swish(8.35, .4, .8); x.thud(8.75, .4)
for t in SUSPECTS: x.thud(t, .8); x.tick(t, .7); x.swish(t, .35, .8, 3)
x.swish(13.1, .4, .4, 20); x.swish(13.75, .6, 1.); x.swish(LAND - .5, .5, .7); x.thud(LAND, .9); x.swish(15.0, .5, .7, 6); x.swish(16.3, .65, 1.1, 5); x.pop(FEED, .4)
x.chime(20.9, (392, 523, 784), .15)
for i in range(18): x.thud(28.7 + i * .085, .12 + .1 * x.rng.random()); x.tick(28.72 + i * .085, .12)
q = S.T(.85); x.add(S.lp(x.noise(.85), 9)[:len(q)] * (.6 + .4 * np.sin(2 * np.pi * 34 * q)) * np.sin(np.pi * q / .85), OPEN, 1.3); x.thud(OPEN + .8, .5)
x.pop(POP, .6); x.tick(POP, .5); x.chime(POP + .12, (1319, 1319), .07)
for i in range(4): k = 34.3 + (2 * i + 1) * np.pi / 15.5; x.thud(k, .7); x.tear(k, .45); x.tear(k + .07, .25)
x.pop(GULP, .55); q = S.T(.5); x.add(np.sign(np.sin(2 * np.pi * (92 * q - 24 * q * q))) * (.5 + .5 * np.sin(2 * np.pi * 27 * q)) * np.sin(np.pi * q / .5), GULP + .55, .22)   # burp
for i in range(9): x.tear(GULP + .6 + i * .05, .08)
x.chime(47.6, (659, 880), .12); x.swish(49.3, .7, .9); x.swish(50.55, .4, 1.2, 6); x.thud(SLAP, 1.0); x.tear(SLAP, .3); x.chime(SLAP + .25, (330, 247), .09)
x.chime(54.6, (523, 659, 784, 1047), .14); x.swish(55.5, .5, .5); x.swish(SLAM - .2, .2, 1.5, 8); x.thud(SLAM, 1.6); x.thud(SLAM + .02, .8); x.tick(SLAM, .8)
x.swish(57.2, .5, .8, 7); q = S.T(.6); x.add(S.lp(x.noise(.6), 12)[:len(q)] * np.sin(np.pi * q / .6), 61.35, .8); x.chime(62.45, (1175,), .1); x.chime(62.85, (880,), .1)
x.taps(json.load(open(sys.argv[1])), when, SKIP_TAPS); x.save(f"{A}/fx.wav", .24); print("ok")
