# Example: "Mashonisa, page nine" (Dueo, Dec 2026)

The benchmark for finish. 67 s, 1:1, about $0.012. The owner rejected two earlier cuts (text on screens, then still photos with screen swaps) as "static" and loved this one. Look at `contact-sheet.jpg` before starting a new video.

| File | Does |
|---|---|
| `mashonisa3_timeline.py` | The one clock: voice cut points and start times, plus video second → recorded app frame. |
| `zz_walkthrough_rec_test.dart` | Records the real Flutter screens frame by frame and logs taps and element boxes. |
| `mashonisa3_screens.py` | Retimes the recording; adds the status bar and tap dots. |
| `blender_mashonisa_scene.py` | The table, book, tea, fire, phone, PDF and camera, computed per frame. |
| `mashonisa3_audio.py`, `make_bed.py` | Voice on the clock, synthesised effects, music bed. |
| `build_mashonisa3.py` | HyperFrames captions and end card. Imports `build_batch2.py` and `build_series.py` from `../dueo-series/`. |

The scripts expect to sit in `<project>/tools/` with `<project>/assets/` beside it (`build_mashonisa3.py` goes in `<project>/`). Copy the structure; write a new scene and story for each video.
