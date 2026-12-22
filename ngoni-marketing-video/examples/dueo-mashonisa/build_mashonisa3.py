"""Mashonisa v3 (21 Dec 2026). Square 1:1. Blender scene (tools/blender_mashonisa_scene.py) + captions, voice, effects, music, end card. Writes mashonisa3-s/."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "tools")]
import build_batch2 as b
from build_series import end_card, HF
from mashonisa3_timeline import END3D, TOTAL
DEMO = "Demo loans. Names and amounts are made up."
C = [(.25, 2.85, "Mashonisa.<br><em>About this book…</em>"), (2.95, 4.3, "How much does Sipho owe you?"), (4.35, 5.75, "Ask <em>the tea.</em>"), (5.95, 7.0, "And page nine?"), (7.05, 9.0, "Page nine <em>started a braai.</em>"),
     (10.05, 12.45, "Joyce is here.<br>She wants <em>R2,500.</em>"), (12.55, 14.7, "Open Dueo.<br><em>Record a loan.</em>"), (14.85, 16.15, "Her name."), (16.2, 17.5, "The amount."), (17.55, 19.45, "Your interest? <em>10%.</em>"),
     (19.5, 21.65, "Dueo <em>does the maths.</em>"), (21.7, 24.2, "R2,750 <em>to come back.</em>"), (24.35, 27.4, "Back by <em>31 January.</em>"), (27.6, 30.0, "Put it <em>in writing.</em>"), (30.1, 33.4, "You sign."), (33.5, 35.7, "She signs,<br><em>on her phone.</em>"),
     (35.9, 37.05, "There’s <em>the paper.</em>"), (37.1, 38.7, "Both names <em>on it.</em>"), (39.05, 40.8, "Sipho walks in<br>with <em>R500.</em>"), (40.9, 42.75, "Record repayment."), (42.8, 43.95, "Save."), (44.05, 45.6, "<em>R600</em> left."),
     (45.65, 46.45, "He’s late?"), (46.5, 47.95, "Dueo <em>writes</em> the reminder."), (48.0, 49.25, "You <em>send it.</em>"), (49.35, 51.75, "Your whole book.<br><em>One page.</em>"), (51.85, 54.2, "Who owes you.<br><em>Who’s late.</em>"),
     (54.35, 55.3, "No <em>tea.</em>"), (55.32, 56.6, "No <em>torn pages.</em>"), (56.65, 58.05, "No <em>stories.</em>"), (58.15, 59.55, "You know your people."), (59.6, END3D, "Now know<br><em>your numbers.</em>")]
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
two = lambda h: "<br>" in h or "Sipho owe" in h
tl += f'\ntl.set("#sh", {{scaleY: 1}}, 0);' + "".join(f'\ntl.to("#sh", {{scaleY: {1 if two(h) else .69}, duration: 0.25, ease: "power2.out"}}, {s});' for (s, _, h) in C[1:])
for x, y in zip(C, C[1:]): assert x[1] <= y[0], (x, y)
CAP = (f"<template>\n<style>\n{CSS}</style>\n<div id=\"root\" data-composition-id=\"captions\" data-width=\"1080\" data-height=\"1080\" data-layout-allow-overlap>\n{body}\n</div>\n"
       f"<script>\nconst tl = gsap.timeline({{ paused: true }});\n{tl}\nwindow.__timelines[\"captions\"] = tl;\n</script>\n</template>\n")
V = {"title": "Dueo: Mashonisa, page nine", "vo": "vo-m3", "end": END3D, "total": TOTAL, "shots": [("3d", "video", "assets/shots/mashonisa3.mp4", 0, END3D)], "vo_lines": [("voice", 0, TOTAL), ("fx", 0, TOTAL)]}
root = os.path.join(HERE, "mashonisa3-s"); comp = os.path.join(root, "compositions"); os.makedirs(comp, exist_ok=True)
if not os.path.islink(os.path.join(root, "assets")): os.symlink("../assets", os.path.join(root, "assets"))
open(f"{comp}/captions.html", "w").write(CAP)
open(f"{comp}/end.html", "w").write(end_card(b.F).replace("font-size: 22px; max-width: 820px", "font-size: 28px; max-width: 900px"))
ix = b.index(V).replace("assets/audio/bgm.wav", "assets/audio/bgm-m3.wav").replace('fx.wav" data-start="0" data-duration="67.2" data-track-index="7"', 'fx.wav" data-start="0" data-duration="67.2" data-track-index="9"')
assert 'data-track-index="9"' in ix; open(f"{root}/index.html", "w").write(ix)
json.dump(HF, open(f"{root}/hyperframes.json", "w"), indent=2); json.dump({"id": "dueo-mashonisa3-s", "name": V["title"] + " (1:1)"}, open(f"{root}/meta.json", "w")); print("built")
