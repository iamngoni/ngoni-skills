"""January, 39 days (21 Dec 2026). Square 1:1. Blender scene (tools/blender_january_scene.py) + captions, voice, effects, music, end card. Writes january-s/."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "tools")]
import build_batch2 as b
from build_series import end_card, HF
from january_timeline import END3D, TOTAL
DEMO = "Demo figures. For planning only."
C = [(.15, 2.85, "December pay.<br><em>Early. Lovely.</em>"), (2.9, 5.6, "The next one?<br><em>39 days away.</em>"), (6.1, 8.7, "The bread is <em>not going to make it.</em>"), (8.85, 11.8, "And then,<br><em>school opens.</em>"), (11.95, 13.9, "Okay. <em>Rewind.</em>"), (13.95, 15.4, "It’s still <em>December.</em>"),
     (15.45, 16.75, "Open Dueo."), (16.8, 18.65, "<em>39 days</em> to payday."), (18.7, 19.6, "It <em>knows.</em>"), (19.65, 21.35, "Add the <em>school fees.</em>"), (21.4, 24.2, "<em>R3,200.</em>"), (24.95, 26.4, "Due in <em>January.</em>"), (26.45, 27.8, "Save."),
     (27.85, 30.9, "Open <em>The year ahead.</em>"), (30.95, 31.95, "See the <em>tall one?</em>"), (31.98, 33.4, "That’s <em>January.</em>"), (33.45, 36.3, "<em>R4,550</em> over."), (36.35, 38.1, "School fees. Uniform."), (38.15, 39.95, "And… <em>a new couch.</em>"), (39.98, 42.4, "My friend.<br><em>Move the couch.</em>"),
     (42.55, 44.2, "<em>February.</em>"), (44.25, 45.6, "Sorry, <em>couch.</em>"), (45.7, 50.3, "Put aside <em>R1,650</em><br>in December…"), (50.35, 52.3, "…and January<br><em>is covered.</em>"), (52.35, 55.6, "Start a <em>January fund.</em>"), (55.85, 57.2, "Put the money in…"), (57.25, 60.2, "…while you <em>still have it.</em>"),
     (60.35, 61.7, "Now look at January."), (61.75, 63.0, "<em>Green.</em>"), (63.1, 65.1, "39 days."), (65.15, 66.55, "And there’s <em>still bread.</em>"), (66.65, END3D, "Get ahead<br><em>of January.</em>")]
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
two = lambda h: "<br>" in h or "The bread" in h
tl += f'\ntl.set("#sh", {{scaleY: 1}}, 0);' + "".join(f'\ntl.to("#sh", {{scaleY: {1 if two(h) else .69}, duration: 0.25, ease: "power2.out"}}, {s});' for (s, _, h) in C[1:])
for x, y in zip(C, C[1:]): assert x[1] <= y[0], (x, y)
CAP = (f"<template>\n<style>\n{CSS}</style>\n<div id=\"root\" data-composition-id=\"captions\" data-width=\"1080\" data-height=\"1080\" data-layout-allow-overlap>\n{body}\n</div>\n"
       f"<script>\nconst tl = gsap.timeline({{ paused: true }});\n{tl}\nwindow.__timelines[\"captions\"] = tl;\n</script>\n</template>\n")
V = {"title": "Dueo: January, 39 days", "vo": "vo-jan", "end": END3D, "total": TOTAL, "shots": [("3d", "video", "assets/shots/january.mp4", 0, END3D)], "vo_lines": [("voice", 0, TOTAL), ("fx", 0, TOTAL)]}
root = os.path.join(HERE, "january-s"); comp = os.path.join(root, "compositions"); os.makedirs(comp, exist_ok=True)
if not os.path.islink(os.path.join(root, "assets")): os.symlink("../assets", os.path.join(root, "assets"))
open(f"{comp}/captions.html", "w").write(CAP)
open(f"{comp}/end.html", "w").write(end_card(b.F).replace("font-size: 22px; max-width: 820px", "font-size: 28px; max-width: 900px"))
ix = b.index(V).replace("assets/audio/bgm.wav", "assets/audio/bgm-jan.wav").replace('fx.wav" data-start="0" data-duration="73.8" data-track-index="7"', 'fx.wav" data-start="0" data-duration="73.8" data-track-index="9"')
assert 'data-track-index="9"' in ix; open(f"{root}/index.html", "w").write(ix)
json.dump(HF, open(f"{root}/hyperframes.json", "w"), indent=2); json.dump({"id": "dueo-january-s", "name": V["title"] + " (1:1)"}, open(f"{root}/meta.json", "w")); print("built")
