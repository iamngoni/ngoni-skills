# "January, 39 days" · everyone paid early in December · 74 s · RENDERED (square) · 21 Dec 2026

**File:** `dueo-january-39-days-square.mp4` · **Cost:** ≈ $0.014 (voice) · **Post by:** before Christmas

**Voiceover (Gemini `en-za-csagent-7`)**
1. December pay came early. Lovely. The next one? Thirty-nine days away.
2. The bread is not going to make it. And then, school opens.
3. Okay. Rewind. It's still December.
4. Open Dueo. Thirty-nine days to payday. It knows.
5. Add the school fees. Three thousand, two hundred. Due in January. Save.
6. Now open the year ahead. See the tall one? That's January. Four thousand, five hundred and fifty over.
7. School fees. Uniform. And, a new couch. My friend. Move the couch. February. Sorry, couch.
8. Now it says, put aside one thousand, six hundred and fifty in December, and January is covered.
9. So, start a January fund. And put the money in, while you still have it.
10. Now look at January. Green.
11. Thirty-nine days. And there's still bread.
12. Get ahead of January. Try Dueo free for three days.

**Demo plan:** income R14,000; usual bills R11,000; January adds school fees R3,200, uniform R1,450 and a couch R2,900 (R4,550 over). Couch moved to February leaves R1,650 over.
**App:** the whole real app, driven by `tools/zz_january_rec_test.dart` + `tools/walk_recorder.dart` over the QA ledger. Payday is 29 January, so Home shows 39 days on 21 December; re-record if it's posted much later as a dated claim.
**3D:** `tools/blender_january_scene.py` on `tools/blender_kit.py`. Cloth, bread and crust textures are AI-generated; the calendar, slip and labels come from `tools/january_textures.py`.
**Rebuild:** recorder → `phone_screens.py january_timeline` → scene → `january_audio.py` → `make_bed.py` → `build_january.py` → render in `january-s/`.
