"""Printed things on the January table: 40 calendar pages, the school fees slip, book and jar labels."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
H = os.path.dirname(os.path.abspath(__file__)); A = f"{H}/../assets"; O = f"{A}/january"; random.seed(4)
def F(n, s, w): f = ImageFont.truetype(f"{A}/fonts/{n}-Variable.ttf", s); 
def font(n, s, w):
    f = ImageFont.truetype(f"{A}/fonts/{n}-Variable.ttf", s); ax = f.get_variation_axes()
    f.set_variation_by_axes([w if "eight" in str(a.get("name")) else a["default"] for a in ax]); return f
BG, FG = lambda s, w=800: font("BricolageGrotesque", s, w), lambda s, w=600: font("Figtree", s, w)
def paper(w, h, c=(250, 247, 238)):
    im = Image.new("RGB", (w, h), c); n = Image.effect_noise((w, h), 9).convert("L"); return Image.blend(im, Image.merge("RGB", (n, n, n)), .035)
for d in range(40):
    im = paper(720, 780); p = ImageDraw.Draw(im); p.rectangle((0, 0, 720, 170), fill=(190, 38, 30))
    if d: 
        p.text((360, 88), "DAYS TO PAYDAY" if d > 1 else "DAY TO PAYDAY", font=BG(74), fill="white", anchor="mm"); p.text((360, 478), str(d), font=BG(500), fill=(24, 24, 24), anchor="mm")
    else:
        im = paper(720, 780, (29, 75, 61)); p = ImageDraw.Draw(im); p.text((360, 330), "PAY", font=BG(270), fill="white", anchor="mm"); p.text((360, 550), "DAY", font=BG(270), fill=(246, 196, 140), anchor="mm")
    im.save(f"{O}/cal/{d:02d}.png")
im = paper(900, 1180); p = ImageDraw.Draw(im)
p.text((70, 80), "SCHOOL FEES", font=BG(112), fill=(20, 40, 80)); p.line((70, 240, 830, 240), fill=(20, 40, 80), width=6)
for y, a, b in ((300, "Grade 4", "2027"), (380, "Term fees", "R3,200")): p.text((70, y), a, font=FG(54), fill=(60, 60, 60)); p.text((830, y), b, font=FG(54, 700), fill=(30, 30, 30), anchor="ra")
p.line((70, 490, 830, 490), fill=(170, 170, 170), width=3); p.text((70, 540), "R3,200", font=BG(210), fill=(190, 38, 30)); p.text((70, 800), "Due 13 January", font=BG(92, 700), fill=(20, 20, 20)); p.text((70, 1050), "Demo slip", font=FG(40), fill=(120, 120, 120))
im.save(f"{O}/fees.png")
for n, t in (("december", ("DECEMBER", "PAY")), ("january", ("JANUARY", "FUND"))):
    im = paper(900, 460, (252, 249, 240)); p = ImageDraw.Draw(im); c = (190, 38, 30) if n == "december" else (29, 75, 61)
    p.rectangle((24, 24, 876, 436), outline=c, width=12); p.text((450, 165), t[0], font=BG(150), fill=c, anchor="mm"); p.text((450, 320), t[1], font=BG(140), fill=c, anchor="mm"); im.save(f"{O}/label_{n}.png")
im = paper(600, 380, (255, 255, 252)); p = ImageDraw.Draw(im); p.rectangle((16, 16, 584, 364), outline=(190, 38, 30), width=10); p.text((300, 120), "MATHS", font=BG(120), fill=(25, 40, 90), anchor="mm"); p.text((300, 260), "Grade 4", font=FG(74), fill=(60, 60, 60), anchor="mm"); im.save(f"{O}/label_maths.png")
