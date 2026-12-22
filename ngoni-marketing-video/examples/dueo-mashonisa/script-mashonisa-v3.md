# "Mashonisa, page nine" · informal lenders · 67 s · RENDERED (square) · 21 Dec 2026

**File:** `dueo-mashonisa-v3-square.mp4` · **Cost:** ≈ $0.012 (voice)

**Voiceover (Gemini `en-za-csagent-7`)**
1. Mashonisa. We need to talk about this book.
2. How much does Sipho owe you? Ask the tea.
3. And page nine? Page nine started a braai.
4. So. Joyce is here. She wants two-five.
5. Open Dueo. Record a loan. Her name. The amount.
6. Your interest? Ten percent. And look. Dueo does the maths. Two thousand, seven hundred and fifty.
7. Back by the end of January.
8. You sign. She signs, on her phone. And there's the paper. Both names on it.
9. Now Sipho walks in with five hundred. Record repayment. Save. Six hundred left.
10. He's late? Dueo writes the reminder. You send it.
11. And your whole book? One page. Who owes you, and who's late.
12. No tea. No torn pages. No stories.
13. You know your people. Now know your numbers.
14. Try Dueo free for three days.

**3D:** `tools/blender_mashonisa_scene.py` (Eevee). Page textures are AI-generated.
**App:** the real Flutter screens, recorded by `tools/zz_walkthrough_rec_test.dart` with demo data. Status bar and tap dots are added in `tools/mashonisa3_screens.py`.
**PDF:** `assets/pdf/joyce-demo-agreement.pdf`, from Dueo's own PDF code; the signatures are made up.
**Rebuild:** copy the recorder into a checkout's `test/features/money_owed/` and run it with `WALK_OUT=<dir>`; then `mashonisa3_screens.py`, the Blender scene, `mashonisa3_audio.py`, `make_bed.py`, `build_mashonisa3.py`; render in `mashonisa3-s/`. The clock for all of it is `tools/mashonisa3_timeline.py`.
