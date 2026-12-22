"""Recorded walkthrough -> one phone screen per video frame: status bar, island, tap dots.
Usage: phone_screens.py <timeline module> <walk dir> <out dir>. The timeline gives FPS, END3D, rec, when, SCREEN_FROM, SKIP_TAPS, STATUS."""
import importlib, json, os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
K = importlib.import_module(sys.argv[1]); FPS, END3D, rec, when = K.FPS, K.END3D, K.rec, K.when
W, OUT = sys.argv[2:4]; os.makedirs(OUT, exist_ok=True)
log = json.load(open(f"{W}/log.json"))
FONT = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/fonts/Figtree-Variable.ttf"), 50); FONT.set_variation_by_axes([700])
TAPS = []
for t in [t for t in log["taps"] if not any(a <= t["frame"] < b for a, b in K.SKIP_TAPS)]:
    s = when(t["frame"]); e = when(t["frame"] + t["steps"]) if "drag" in t else s
    TAPS.append((s, e, t["x"], t["y"], t.get("drag", 0)))
def dots(t):
    out = []
    for s, e, x, y, d in TAPS:
        if s - .28 <= t <= e + .3:
            k = min(1, (t - s + .28) / .16) if t < s else 1 if t <= e else 1 - (t - e) / .3
            p = min(1, max(0, (t - s) / (e - s))) if e > s else 0
            grow = 1.25 - .25 * min(1, (t - s + .28) / .28) if t < s else 1 + (0 if d else .5 * min(1, max(0, t - e) / .3))
            out.append((round(x), round(y + d * p), round(74 * grow), round(k, 2)))
    return out
def job(n):
    t = n / FPS; src = min(int(rec(t)), log["frames"] - 1)
    im = Image.open(f"{W}/f_{src:05d}.png").convert("RGB"); d = ImageDraw.Draw(im)
    dim = sum(im.getpixel((600, 170))) < 560; ink = (8, 22, 17)
    d.rounded_rectangle((414, 36, 792, 144), 54, fill=(0, 0, 0))
    d.text((204, 92), K.STATUS(src), font=FONT, fill=ink, anchor="mm")
    for i, h in enumerate((16, 24, 33, 42)): d.rounded_rectangle((898 + i * 17, 112 - h, 909 + i * 17, 112), 4, fill=ink)
    d.rounded_rectangle((986, 72, 1066, 112), 12, outline=ink, width=4); d.rounded_rectangle((993, 79, 1046, 105), 6, fill=ink); d.rounded_rectangle((1070, 84, 1075, 100), 2, fill=ink)
    hs = dots(t)
    if hs:
        o = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
        for x, y, r, k in hs:
            od.ellipse((x - r, y - r, x + r, y + r), fill=(246, 164, 76, int(150 * k)), outline=(255, 255, 255, int(255 * k)), width=9)
        im = Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
    im.save(f"{OUT}/{n:05d}.jpg", quality=93, subsampling=0)
if __name__ == "__main__":
    with Pool(8) as p: p.map(job, range(int(K.SCREEN_FROM * FPS), int(END3D * FPS) + 2), chunksize=16)
