"""Voice and effects for the January video. Usage: january_audio.py <walk log.json>"""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from january_timeline import *
import sound_kit as S
A = f"{H}/../assets/audio/vo-jan"; S.voice(A, VO, TOTAL); x = S.Track(TOTAL)
for i in range(60): x.coin(.05 + i * .031, .1)
RIP = [5.4 + 5.4 * (k / 33) ** .72 for k in range(1, 34)]; RIP2 = [62.95 + 1.9 * (k / 39) ** .85 for k in range(1, 40)]
for t in RIP: x.tear(t, .3)
for i in range(12): x.pop(5.75 + i * .37, .3)
for i in range(0, 97, 3): x.coin(5.7 + 5.0 * (i / 96) ** .9, .07)
x.swish(9.7, .5, 1.); x.thud(10.25, 1.0); x.thud(10.42, .3)
d = S.T(1.35); x.add(S.lp(x.noise(1.35), 5)[:len(d)] * np.abs(np.sin(2 * np.pi * (6 * d + 9 * d * d))) * np.sin(np.pi * d / 1.35) + .25 * np.sin(2 * np.pi * (200 * d + 420 * d * d)) * np.sin(np.pi * d / 1.35), 12.75, .5)   # rewind
x.swish(14.75, .75, .9); x.thud(15.48, .6)
x.taps(json.load(open(sys.argv[1])), when, SKIP_TAPS)
for a, b, n in ((62, 88, 4), (92, 136, 11)):
    for i in range(n): x.tick(when(a + (b - a) * (i + 2) / (n + 3)), .16)
x.chime(31.2, (330, 262), .16); x.swish(38.7, .5, .9); x.thud(39.17, .9); x.thud(39.33, .3); x.swish(44.35, .4, .8, 20); x.swish(44.95, .9, 1.2, 20)
x.chime(47.2); 
for i in range(35): x.coin(58.35 + i * .034 + .75, .13)
x.chime(60.75, (523, 659, 784, 1047), .15)
for t in RIP2: x.tear(t, .24)
for i in range(7): x.pop(63.3 + i * .27, .25)
x.chime(64.95, (784, 988, 1175), .13); x.swish(65.7, .8, .7); x.save(f"{A}/fx.wav", .25); print("ok")
