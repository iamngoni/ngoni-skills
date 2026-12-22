# Realistic 3D, stock footage and a live walkthrough: the house standard

Proven Dec 2026 on `examples/dueo-mashonisa/`. This is the expected finish unless the owner picks another look.

## The bar

A cut isn't ready until all of these are true:

- **Something is always moving for a reason.** The camera travels, objects act, the app is used. No still photo with a slow zoom, no swapping one screenshot for the next.
- **It looks real.** Photoreal 3D cut with real footage, never cartoonish (see below).
- **The world has depth.** A Blender set with objects from the audience's life (a worn loan book, an enamel mug, a ballpoint pen), with the phone in the same scene.
- **The pain is acted out, not described.** "Ask the tea" → tea drips and washes the number out. "Started a braai" → the page burns to a stub.
- **The viewer could do it afterwards.** Show the whole job in the app: open, tap, type, pick, save, result. The app's automatic work (interest, totals) gets its own beat and a camera push.
- **The proof lands as an object.** A signed PDF lifts off the phone and fills the frame.
- **The ending pays off the opening.** The mug, book and pen leave on "No tea. No torn pages. No stories."
- **Voice, tap, camera and caption agree.** The tap happens on the word.
- **Every word that matters is readable** on a phone, and captions never cover the control being used.

## Realistic, never cartoonish

The owner's rule since 22 Dec 2026, after a video whose prop had a face: too cartoonish. Mix 3D with stock.

**Who does what**

| Layer | Use it for |
|---|---|
| Stock footage | People, hands, homes, shops, streets, weather, and the emotional beat: the opening, the reaction, the ending |
| Photoreal 3D | What stock can't show: the page burning, the exact note or slip, the object that acts, the phone with the live app |
| Real app recording | Every product moment |

- Aim for stock in about a third to half of the running time, usually 3–5 clips of 2–4 s. Open on real footage unless the 3D shot is the stronger hook.
- **Make it one film.** Pick the stock first. Match its light direction, colour temperature, contrast and lens in Blender, then grade both together with light grain. Join shots on a matching object or movement: a real hand opens a drawer, then the 3D drawer.
- Keep people's faces neutral and unnamed. Don't imply that they use or endorse the product. Log each clip in `licenses.md`.
- Caption, demo note and claim rules apply to stock shots too.

**Making 3D look real**

- Photo-based materials (colour, bump, roughness variation) on every visible surface. Plain colour is only for small parts.
- Real proportions, thin edges, slight wear, dust, fingerprints, and things placed slightly unevenly.
- Muted, natural colours. Avoid saturated red, yellow and blue plastic.
- One main light with a reason (a window, a lamp), soft shadows, shallow focus and an environment to reflect.
- Real physics: weight, small bounces, no squash and stretch.
- Objects show the story by what happens to them: stains, burns, piles, fading. They never have eyes, mouths or feelings.
- Compare a still with a real photo of the same thing. If it reads as a toy, fix the material and light, or use stock instead.

## What made the best ones land

- **Give the problem a body.** An inbox becomes a letterbox that bursts. A forgotten charge becomes a dead phone found in a drawer, under a pile of debit slips. If the viewer could draw the problem, the script works.
- **Use one mystery or one question**, asked in the first 3 s and answered with the same words at the end.
- **Let a prop count along with the app.** Each record found drops one labelled object, and the pile adds up to the figure on screen.
- **Leave silence before the reveal.** A rattle, a pause, then the drawer opens. The caption goes quiet too.
- **Match the voice to the genre** through the style prompt, such as a deadpan crime narrator, and write the music bed to suit.

## Script shape (45–70 s)

1. Name the audience and the problem in under 3 s.
2. Two visual jokes, each one physical event.
3. A person arrives with a real need. That starts the walkthrough.
4. Record it, field by field, in short spoken lines ("Her name." "The amount.").
5. The app's own work, said slowly: "And look. Dueo does the maths."
6. The proof object.
7. A second event (a part-payment, a late payer), so the viewer sees the app after day one.
8. The overview screen, the three-part callback, one closing line, the offer.

Write for the ear, in the audience's own words. Keep one running story with the same two or three people and the same figures throughout.

## Order of work

1. **Script**, then check every figure and claim against the product.
2. **Record the walkthrough** (next section) and look at a contact sheet of it.
3. **Voice** in one call. Cut on silences, transcribe each piece alone, and write the cuts into the timeline file.
4. **Timeline file:** one Python module that every other script imports. Voice starts, and `(video second, recorded frame)` pairs. Hold frames under slow lines; run typing at 1–2×.
5. **Stills first:** render about 30 frames at 40% size (20 s), then 12 key moments larger. Fix framing before the full render.
6. **Full render** in the background as numbered JPGs, skipping files that exist. To fix a section, delete only its frames and run again.
7. **Edit** in HyperFrames: captions, voice, effects, music, end card.
8. **QA:** one frame per second, plus frames at every tap, transition and proof shot. Fix what you find before delivering.

## Recording the real app

- Drive the real screens with a test and save every frame at 30 fps, with a fixed clock and demo data. For Flutter, a widget test on the host with `RepaintBoundary.toImage(pixelRatio: 3)` needs no simulator or device build.
- Log each tap (frame, x, y) and the box of each important element. Those drive the tap dots and the camera.
- Type one character at a time. Ease the scrolls. Let page transitions play in full.
- Run it in a separate copy of the repo (`git archive`), never in the working tree.
- Traps: a scroll that starts on a signature pad draws a line, so start it elsewhere; lazy lists don't build until scrolled; emoji need their font loaded; the status bar must be added afterwards.
- Dates and figures must match across the app, the PDF and the voice. Make documents with the product's own code.
- If the recording exposes an app bug, use a route that works and report the bug. Don't fake the screen.

- **Run the whole app when you can.** Boot it over the test ledger with the app's own QA setup, then navigate as a person would. Real screens bring lines you'd never write ("39 days to payday"). Stub secure storage, preferences and link channels, and do the setup inside `runAsync`, or it hangs.
- Take stills of every step first (seconds), then record the full run.
- **Let the app finish the story.** Look for a state that visibly changes, like a bar turning from orange to green, and end on it. Write the script after seeing the screens.
- Run paid or outside parts (mailboxes, AI replies) from the app's own test doubles, but let the app's real rules work out every total. Say in the hand-off that they were scripted.
- Read the last frames of each step. Cut away before a screen says something odd, then report it.
- To skip dull navigation, cut the recording while the camera is on something else, such as coins dropping into a jar.

## Blender

- Headless, Eevee, 1080², 24 samples, "Standard" view transform (keeps UI colours true), phone screen as pure emission. About 2 frames/s with two processes on an M4 with 16 GB, so roughly 15 minutes a minute.
- **Work at 10× scale** (1 unit = 10 cm). At true scale, close-ups blur the UI.
- Compute every object from the time in one loop per frame: change the screen image, move the vertices, render. No keyframes to manage.
- **Camera as poses:** target, width of view, tilt, yaw, with a start and end time each. Ease between them and keep a slow drift on holds. Tilt 20–26° over the app, 30–55° for the set. Aim in capture pixels, and use a lens shift to leave room for captions.
- App close-ups frame about 1,400 px of width for a 1,206 px wide capture, so the phone's edges and the set stay visible. Tighter crops cut words.
- **Transformations in the shader:** make a before and an after texture that line up, and reveal with a growing noisy mask (stain), or a noisy threshold with a charred, glowing edge (burn). Add drops, embers, billboard flames and a flickering light.
- **Story time can run backwards.** Make every prop a function of one story clock, and a rewind is one line.
- Let props answer the app: a couch drops in when it's named and slides off when it's moved.
- Check each material in a still before the full render; a wrong hue costs the whole run.
- Page and prop textures: flat overhead images from the image tool, with real handwriting. The "before" page is an edit of the "after" page.
- Paper needs some emission, or UI-white washes out under the lights.
- In a per-frame script, don't read `matrix_local` back after setting a parent; it's stale until the scene updates. Keep your own matrix.
- When an object flies up at the camera, pull the camera back first, or it fills the frame as a blur.

## Sound and captions

- Synthesise effects on the same clock: drips, fire crackle, phone thud, taps, typing, pen, paper swish, a soft chime when the total appears.
- Captions: one thought, 1–2 lines, heavy display type, one accent colour. Put a dark gradient behind them that shrinks for one-line captions.
- When the screen speaks for itself for a second or more, drop the caption and shrink the gradient to the demo note.
- Keep the demo-data note on screen, and hold the end card long enough to read its fine print (about 5–6 s).

- Effects sit about 4–6 LU under the voice. Coins and clicks overshoot in AAC, so use a limiter near 0.74.

## Working with the owner

- If a pitch gets "not sure what you're going for", the hook isn't clear yet. Put the plain premise in the first two lines of the video.
- "Just make it" means go ahead: choose the defaults, stay within budget and deliver a finished render, not a plan.
- When a cut is called static or flat, rebuild the scene. Don't add zooms.
- Deliver with the file, the story in a few lines, what to check by ear, the cost, and any product bug found.
