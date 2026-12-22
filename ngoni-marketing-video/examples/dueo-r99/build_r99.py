"""Who ate the R99 (22 Dec 2026). Square 1:1. Blender scene (tools/blender_r99_scene.py) + captions, voice, effects, music, end card. Writes r99-s/."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "tools")]
import build_batch2 as b
from build_series import end_card, HF
from r99_timeline import END3D, TOTAL
DEMO = "Demo figures. For planning only."
C = [(.4, 3.4, "Someone in this house<br><em>is eating…</em>"), (3.6, 5.35, "<em>R99.</em>"), (5.4, 6.8, "<em>Every month.</em>"), (6.85, 8.4, "And <em>leaving change.</em>"), (8.6, 10.45, "You blamed <em>the kids.</em>"), (10.5, 12.0, "You blamed <em>the dog.</em>"), (12.05, 14.0, "You blamed <em>each other.</em>"),
     (14.35, 17.3, "Give Dueo your<br><em>bank statement.</em>"), (17.45, 19.6, "Open <em>Money back.</em>"), (20.95, 22.0, "<em>Found.</em>"), (22.05, 23.9, "<em>R99</em> a month."), (23.95, 25.1, "Since <em>March.</em>"), (25.15, 25.9, "For…"), (25.95, 27.45, "<em>phone insurance.</em>"), (27.5, 29.0, "On <em>which phone?</em>"), (31.65, 32.6, "<em>That</em> phone."),
     (32.65, 34.5, "It <em>died</em> in March."), (34.55, 36.4, "It’s <em>still eating.</em>"), (36.85, 40.2, "<em>R1,188</em> a year."), (40.35, 43.4, "To protect a phone that<br><em>lives with the batteries.</em>"), (43.55, 45.15, "Draft a <em>cancellation.</em>"), (45.25, 47.0, "Dueo <em>writes it.</em>"), (47.95, 49.6, "You <em>send it.</em>"),
     (51.95, 52.8, "Cancelled?"), (52.85, 55.2, "Mark it <em>stopped.</em>"), (57.45, 58.4, "Next month."), (58.45, 59.4, "Same table."), (59.45, 61.0, "Same <em>hundred rand.</em>"), (63.35, END3D, "<em>Shame.</em>")]
CSS = """@font-face { font-family: "Bricolage Grotesque"; src: url("assets/fonts/BricolageGrotesque-Variable.ttf") format("truetype"); font-weight: 200 800; }
@font-face { font-family: "Figtree"; src: url("assets/fonts/Figtree-Variable.ttf") format("truetype"); font-weight: 300 900; }
#root { position: absolute; inset: 0; overflow: hidden; }
#root .sh { position: absolute; left: 0; right: 0; bottom: 0; height: 372px; transform-origin: 50% 100%; background: linear-gradient(0deg, rgba(11,28,22,0.98) 0%, rgba(11,28,22,0.95) 72%, rgba(11,28,22,0.6) 86%, rgba(11,28,22,0) 100%); }
#root .cp { position: absolute; left: 60px; right: 40px; bottom: 88px; font-family: "Bricolage Grotesque", sans-serif; font-weight: 800; font-size: 92px; line-height: 1.0; letter-spacing: -0.035em; color: #FFFFFF; opacity: 0; }
#root .cp em { font-style: normal; color: #F6C48C; }
#root .ft { position: absolute; left: 60px; bottom: 34px; font-family: "Figtree", sans-serif; font-weight: 600; font-size: 28px; color: #C9D6CF; }
"""
body = '<div class="sh" id="sh"></div>' + "".join(f'<div class="cp" id="c{i}">{h}</div>' for i, (_, _, h) in enumerate(C)) + f'<div class="ft">{DEMO}</div>'
tl = "\n".join(f'tl.set("#c{i}", {{opacity: 1}}, {s}); tl.fromTo("#c{i}", {{y: 34}}, {{y: 0, duration: 0.32, ease: "expo.out"}}, {s});' + (f' tl.set("#c{i}", {{opacity: 0}}, {e});' if i < len(C) - 1 else "") for i, (s, e, _) in enumerate(C))
two = lambda h: "<br>" in h
tl += f'\ntl.set("#sh", {{scaleY: 1}}, 0);' + "".join(f'\ntl.to("#sh", {{scaleY: {1 if two(h) else .69}, duration: 0.25, ease: "power2.out"}}, {s});' for (s, _, h) in C[1:])
tl += "".join(f'\ntl.to("#sh", {{scaleY: .34, duration: 0.25, ease: "power2.out"}}, {x[1]});' for x, y in zip(C, C[1:]) if y[0] - x[1] > .6)
for x, y in zip(C, C[1:]): assert x[1] <= y[0], (x, y)
CAP = (f"<template>\n<style>\n{CSS}</style>\n<div id=\"root\" data-composition-id=\"captions\" data-width=\"1080\" data-height=\"1080\" data-layout-allow-overlap>\n{body}\n</div>\n"
       f"<script>\nconst tl = gsap.timeline({{ paused: true }});\n{tl}\nwindow.__timelines[\"captions\"] = tl;\n</script>\n</template>\n")
V = {"title": "Dueo: who ate the R99?", "vo": "vo-r99", "end": END3D, "total": TOTAL, "shots": [("3d", "video", "assets/shots/r99.mp4", 0, END3D)], "vo_lines": [("voice", 0, TOTAL), ("fx", 0, TOTAL)]}
root = os.path.join(HERE, "r99-s"); comp = os.path.join(root, "compositions"); os.makedirs(comp, exist_ok=True)
if not os.path.islink(os.path.join(root, "assets")): os.symlink("../assets", os.path.join(root, "assets"))
open(f"{comp}/captions.html", "w").write(CAP)
open(f"{comp}/end.html", "w").write(end_card(b.F).replace("font-size: 22px; max-width: 820px", "font-size: 28px; max-width: 900px"))
ix = b.index(V).replace("assets/audio/bgm.wav", "assets/audio/bgm-r99.wav").replace('fx.wav" data-start="0" data-duration="71.4" data-track-index="7"', 'fx.wav" data-start="0" data-duration="71.4" data-track-index="9"')
assert 'data-track-index="9"' in ix; ix = ix.replace('data-volume="0.13"', 'data-volume="0.2"'); open(f"{root}/index.html", "w").write(ix)
json.dump(HF, open(f"{root}/hyperframes.json", "w"), indent=2); json.dump({"id": "dueo-r99-s", "name": V["title"] + " (1:1)"}, open(f"{root}/meta.json", "w")); print("built")
