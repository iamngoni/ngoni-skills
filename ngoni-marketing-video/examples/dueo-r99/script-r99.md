> **Look rejected (22 Dec 2026):** the owner found this too cartoonish. Reuse the code, timing and script shape, not the googly-eyed phone or toy-like props.

# "Who ate the R99?" · Money back · 71 s · square · 22 Dec 2026

**File:** `dueo-who-ate-the-r99-square.mp4` · **Cost:** ≈ $0.015 (voice)

**Voiceover (Gemini `en-za-csagent-7`, deadpan crime narrator)**

Someone in this house is eating ninety-nine rand.

Every month.

And leaving change.

You blamed the kids.

You blamed the dog.

You blamed each other.

So, give Dueo your bank statement.

Open Money back.

Found.

Ninety-nine rand a month. Since March. For... phone insurance.

On which phone?

That phone.

It died in March. It's still eating.

One thousand, one hundred and eighty-eight rand a year.

To protect a phone that lives with the batteries.

Draft a cancellation. Dueo writes it. You send it.

Cancelled? Mark it stopped.

Next month. Same table. Same hundred rand.

Shame.

Find out who's eating yours. Try Dueo free for three days.

**Demo figures:** R99 a month since March 2026, not in the plan; R1,188 a year (R99 × 12). Charges shown: 4 Oct, 4 Nov, 4 Dec.
**App:** the whole real app, driven by `tools/zz_r99_rec_test.dart` + `tools/walk_recorder.dart` over the QA ledger. The finding and the drafted letter are scripted; no bank statement was read and no AI model was used. The app needs a bank statement or Gmail first. Dueo drafts, the person sends; the video promises no refund.
**3D:** `tools/blender_r99_scene.py`. The tile and wood textures are AI-generated; everything printed comes from `tools/r99_textures.py`. The R100 note is invented and marked "demo note".
**Rebuild:** recorder → `phone_screens.py r99_timeline` → scene → `r99_audio.py` → `make_bed_sneaky.py` → `build_r99.py` → render in `r99-s/`.
