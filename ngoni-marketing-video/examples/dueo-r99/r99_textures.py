"""Printed things in the R99 kitchen: the note, the coin, the statement, the line-up, the thief's face, the letter."""
import os, random
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); A = f"{H}/../assets"; O = f"{A}/r99"; random.seed(5)
def font(n, s, w):
    f = ImageFont.truetype(f"{A}/fonts/{n}-Variable.ttf", s); f.set_variation_by_axes([w if "eight" in str(a.get("name")) else a["default"] for a in f.get_variation_axes()]); return f
BG, FG = lambda s, w=800: font("BricolageGrotesque", s, w), lambda s, w=600: font("Figtree", s, w)
def paper(w, h, c, k=.04):
    im = Image.new("RGB", (w, h), c); n = Image.effect_noise((w, h), 9).convert("L"); return Image.blend(im, Image.merge("RGB", (n, n, n)), k)
im = paper(1460, 700, (120, 165, 205)); d = ImageDraw.Draw(im); ink = (22, 50, 98)
for r in range(40, 900, 26): d.ellipse((1050 - r, 350 - r, 1050 + r, 350 + r), outline=(104, 148, 192), width=5)
d.rounded_rectangle((26, 26, 1434, 674), 28, outline=ink, width=12); d.rounded_rectangle((52, 52, 1408, 648), 18, outline=ink, width=4)
d.text((110, 330), "R100", font=BG(400), fill=ink, anchor="lm"); d.ellipse((1080, 170, 1360, 450), fill=(208, 224, 236), outline=ink, width=8); d.text((1220, 310), "100", font=BG(130), fill=ink, anchor="mm"); d.text((730, 592), "ONE HUNDRED RAND · DEMO NOTE", font=BG(56, 700), fill=ink, anchor="mm"); im.save(f"{O}/note.png")
im = Image.new("RGB", (512, 512), (178, 176, 168)); d = ImageDraw.Draw(im); d.ellipse((30, 30, 482, 482), outline=(120, 118, 112), width=14); d.text((256, 262), "R1", font=BG(270), fill=(84, 82, 78), anchor="mm"); im.save(f"{O}/coin.png")
im = paper(1000, 1400, (250, 249, 244)); d = ImageDraw.Draw(im); d.text((70, 60), "BANK STATEMENT", font=BG(92), fill=(25, 40, 80)); d.text((72, 180), "October to December · demo", font=FG(40), fill=(110, 110, 110)); y = 290
for a, b, c in (("01 OCT", "RENT", "7,500"), ("04 OCT", "PHONE INS", "99"), ("12 OCT", "GROCERIES", "1,240"), ("01 NOV", "RENT", "7,500"), ("04 NOV", "PHONE INS", "99"), ("16 NOV", "GROCERIES", "1,385"), ("01 DEC", "RENT", "7,500"), ("04 DEC", "PHONE INS", "99")):
    hot = b == "PHONE INS"
    if hot: d.rounded_rectangle((50, y - 14, 950, y + 92), 14, fill=(255, 226, 120))
    f = BG(66, 800 if hot else 600); k = (170, 25, 20) if hot else (60, 62, 70); d.text((72, y), a, font=f, fill=k); d.text((330, y), b, font=f, fill=k); d.text((928, y), c, font=f, fill=k, anchor="ra"); y += 128
im.save(f"{O}/statement.png")
im = paper(1600, 900, (232, 226, 208)); d = ImageDraw.Draw(im)
for i in range(6): y = 80 + i * 150; d.line((0, y, 1600, y), fill=(40, 40, 44), width=9); d.text((40, y + 14), str(60 - i * 10), font=BG(64), fill=(40, 40, 44)); d.text((1560, y + 14), str(60 - i * 10), font=BG(64), fill=(40, 40, 44), anchor="ra")
im.save(f"{O}/board.png")
for n, t in (("kids", "THE KIDS"), ("dog", "THE DOG"), ("you", "YOU"), ("me", "ALSO YOU")):
    im = Image.new("RGB", (700, 260), (20, 20, 22)); d = ImageDraw.Draw(im); d.rectangle((12, 12, 688, 248), outline=(235, 235, 230), width=8); s = 150
    while d.textlength(t, font=BG(s)) > 610: s -= 4
    d.text((350, 126), t, font=BG(s), fill=(245, 245, 240), anchor="mm"); im.save(f"{O}/tag_{n}.png")
def face(name, kind):
    im = Image.new("RGB", (620, 720), (150, 196, 120)); d = ImageDraw.Draw(im); k = (20, 40, 22)
    for y in range(0, 720, 12): d.line((0, y, 620, y), fill=(140, 186, 112), width=3)
    for cx in (185, 435):
        if kind == "wide": d.ellipse((cx - 95, 190, cx + 95, 430), fill=(240, 250, 228), outline=k, width=14); d.ellipse((cx - 34, 280, cx + 34, 350), fill=k)
        if kind == "sly": d.pieslice((cx - 95, 190, cx + 95, 430), 0, 180, fill=(240, 250, 228), outline=k, width=14); d.ellipse((cx - 36, 318, cx + 36, 394), fill=k); d.line((cx - 104, 308, cx + 104, 308), fill=k, width=20)
        if kind == "happy": d.arc((cx - 90, 240, cx + 90, 420), 190, 350, fill=k, width=28)
        if kind == "sad": d.ellipse((cx - 90, 210, cx + 90, 420), fill=(240, 250, 228), outline=k, width=14); d.ellipse((cx - 40, 320, cx + 40, 400), fill=k); s = 1 if cx < 300 else -1; d.line((cx - 100, 190 + 34 * s, cx + 100, 190 - 34 * s), fill=k, width=20)
    d.rectangle((0, 0, 620, 84), fill=(120, 168, 96)); d.text((26, 42), "No SIM", font=BG(54, 700), fill=k, anchor="lm"); d.rectangle((500, 24, 584, 62), outline=k, width=6); d.rectangle((584, 34, 594, 52), fill=k); d.rectangle((508, 32, 520, 54), fill=(180, 30, 20))
    pts = [(620, 90), (470, 250), (330, 480), (210, 560), (90, 720)]; d.line(pts, fill=(245, 250, 240), width=6)
    for a, b in (((470, 250), (620, 330)), ((470, 250), (380, 60)), ((330, 480), (600, 610)), ((330, 480), (30, 430)), ((210, 560), (300, 720)), ((560, 154), (400, 100))): d.line((*a, *b), fill=(238, 245, 232), width=4)
    im.save(f"{O}/face_{name}.png")
for k in ("wide", "sly", "happy", "sad"): face(k, k)
im = paper(1000, 1180, (253, 252, 247)); d = ImageDraw.Draw(im); d.text((70, 70), "Please cancel my", font=BG(100), fill=(29, 75, 61)); d.text((70, 176), "phone insurance", font=BG(100), fill=(29, 75, 61)); y = 340
for t in ("I pay R99 a month, and", "I no longer use the", "phone it covers.", "", "Please confirm the date", "it ends, and that no more", "debit orders will go off."): d.text((72, y), t, font=FG(68, 600), fill=(30, 34, 32)); y += 90 if t else 50
d.text((72, 1060), "Thank you.", font=FG(68, 600), fill=(30, 34, 32)); im.save(f"{O}/letter.png")
