"""Who ate the R99: the kitchen at night. Every frame is computed from r99_timeline.py.
Usage: Blender -b --factory-startup -P tools/blender_r99_scene.py -- <screens> <out> <first> <last> [step] [res%] [samples]"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import blender_kit as K
from blender_kit import M, Matrix, Vector, area, box, cl, ease, empty, flat, grid, lathe, mix, obj, out, put, show
from r99_timeline import COIN, END3D, FEED, FPS, GONE, GULP, LAND, OPEN, POP, SCREEN_FROM, SLAM, SLAP, SUSPECTS
J = os.path.join(HERE, "../assets/r99"); av = sys.argv[sys.argv.index("--") + 1:]
SCR, OUT = av[:2]; F0, F1 = int(av[2]), int(av[3]); STEP = int(av[4]) if len(av) > 4 else 1
os.makedirs(OUT, exist_ok=True); random.seed(9); sc = K.begin(int(av[6]) if len(av) > 6 else 24, int(av[5]) if len(av) > 5 else 100, ((.55, .68, 1, 1), .2)); BGN = sc.world.node_tree.nodes["Background"].inputs[1]
R3 = lambda x, y=0, z=0: Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")
TR = Matrix.Translation; NIL = Matrix.Scale(0, 4); D = math.radians
def pic(name, file, glow=.12, rough=.8, **k): m = M(name, Roughness=rough); m.picture(f"{J}/{file}.png", glow=glow, **k); return m

# ---------- the kitchen: counter, tiles, drawers
wood = M("wood", Roughness=.42); wood.picture(f"{HERE}/../assets/book/tex_wood.png", bump=.1, coord="Object", scale=(.24, .24, .24), ext="MIRROR"); FY = -2.05
box("top", (16, 4.6, .22), (0, FY - .1 + 2.3, -.11), wood, .05); tl = pic("tiles", "tiles", 0, .22, bump=.25, scale=(4.2, 2.1, 1)); w = flat("wall", 20, 10, tl); w.matrix_world = TR((0, 2.4, 4.6)) @ R3(D(90))
cream = M("cream", Base_Color=(.62, .5, .33, 1), Roughness=.45); steel = M("steel", Base_Color=(.75, .73, .7, 1), Metallic=1, Roughness=.25); dk = M("dk", Base_Color=(.01, .009, .008, 1), Roughness=1); inn = M("inn", Base_Color=(.42, .27, .14, 1), Roughness=.7)
DW, DH, DZ, DD = 2.9, .95, -1.22, 1.95
box("rail", (16, .08, .12), (0, FY, -.27), cream, .01); box("low", (16, .1, 3), (0, FY + .02, DZ - 1.56), cream, .02); box("hole", (DW + .1, .05, DH + .1), (0, FY + 2.0, DZ + DH / 2), dk, 0)
for s in (-1, 1): box("side", (6, .1, DH + .1), (s * (DW / 2 + 3.05), FY + .02, DZ + DH / 2), cream, .02); box("fr2", (DW, .09, DH - .06), (s * (DW + .2), FY - .05, DZ + DH / 2), cream, .03); box("hd2", (.8, .1, .07), (s * (DW + .2), FY - .16, DZ + DH / 2 + .1), steel, .03)
dr = empty("drawer"); box("fr", (DW, .1, DH - .06), (0, -.05, DH / 2), cream, .03, dr); box("bt", (DW - .1, DD, .05), (0, DD / 2, .06), inn, .005, dr)
for s in (-1, 1): box("sd", (.06, DD, DH - .3), (s * (DW / 2 - .08), DD / 2, (DH - .3) / 2 + .04), inn, .01, dr)
box("bk", (DW - .1, .06, DH - .3), (0, DD, (DH - .3) / 2 + .04), inn, .01, dr); box("hd", (.8, .09, .08), (0, -.2, DH / 2 + .1), steel, .035, dr)
for s in (-1, 1): box("hs", (.07, .14, .07), (s * .34, -.13, DH / 2 + .1), steel, .02, dr)

# ---------- money
nm = pic("note", "note", .16, .75); NW, NH = 1.46, .7
def sheet(name, w, h, mat, n=14, m=7): v, f, uv = grid(n, m, lambda u, v: ((u - .5) * w, (v - .5) * h, 0)); return obj(name, v, f, mat, uv), uv
note, NUV = sheet("note", NW, NH, nm); put(note, [((u - .5) * NW, (v - .5) * NH, .012 + .05 * (2 * u - 1) ** 2 + .015 * math.sin(6 * v + 4 * u)) for u, v in NUV])
cm = pic("coin", "coin", .06, .35); cm.p.inputs["Metallic"].default_value = .7; CR = .17; gold = M("gold", Base_Color=(.7, .68, .62, 1), Metallic=1, Roughness=.28); coin = empty("coin"); lathe("ce", [(0, -.017), (CR * .97, -.017), (CR, -.012), (CR, .012), (CR * .97, .017), (0, .017)], gold, 64, coin)
pts = [(CR * .95 * math.cos(2 * math.pi * k / 48), CR * .95 * math.sin(2 * math.pi * k / 48)) for k in range(48)]
for s in (1, -1): obj("cf", [(x * s, y, .0185 * s) for x, y in pts], [tuple(range(48))], cm, [(x / (2 * CR * .95) + .5, y / (2 * CR * .95) + .5) for x, y in pts], smooth=False, parent=coin)

# ---------- the line-up
bdm = pic("board", "board", .1); bd = flat("board", 5.2, 2.9, bdm); SX = (-1.45, 0, 1.2, 1.95); SY = .55
def tag(n, p, x=0, y=-.52): t = flat("tag", .92 if n in ("kids", "dog") else .66, .34 if n in ("kids", "dog") else .245, pic("t" + n, "tag_" + n, .3), p, (x, y, .16)); t.rotation_euler = (D(68), 0, 0)
red = M("red", Base_Color=(.62, .04, .03, 1), Roughness=.35); yel = M("yel", Base_Color=(.85, .55, .06, 1), Roughness=.4); blu = M("blu", Base_Color=(.04, .16, .42, 1), Roughness=.35); wht = M("wht", Base_Color=(.8, .78, .72, 1), Roughness=.25); kib = M("kib", Base_Color=(.25, .11, .04, 1), Roughness=.9)
S1 = empty("lunch"); box("b", (.98, .62, .5), (0, 0, .25), red, .1, S1); box("l", (1.0, .64, .16), (0, 0, .56), yel, .07, S1); box("c1", (.1, .05, .22), (-.28, -.33, .5), wht, .02, S1); box("c2", (.1, .05, .22), (.28, -.33, .5), wht, .02, S1); box("h1", (.06, .08, .2), (-.24, 0, .72), wht, .02, S1); box("h2", (.06, .08, .2), (.24, 0, .72), wht, .02, S1); box("h3", (.54, .08, .07), (0, 0, .82), wht, .03, S1); tag("kids", S1)
S2 = empty("bowl"); lathe("bw", [(0, .02), (.52, .02), (.56, .05), (.45, .34), (.42, .36), (.38, .33), (.36, .14), (0, .12)], blu, 64, S2); tag("dog", S2, y=-.64)
for i in range(46): r, a = .33 * math.sqrt(random.random()), random.uniform(0, 6.3); o = box("k", (.09, .07, .06), (r * math.cos(a), r * math.sin(a), .2 + .16 * (1 - r / .34) + random.uniform(0, .05)), kib, .022, S2, 2); o.rotation_euler = (random.random() * 3, random.random() * 3, 0)
def mug(m, n):
    e = empty("mug" + n); b = empty("in" + n); b.parent = e; lathe("m", [(0, .02), (.24, .02), (.27, .05), (.27, .6), (.25, .62), (.235, .6), (.235, .1), (0, .08)], m, 56, b); vs = []; k = 20
    P = [Vector((.26 + .17 * math.sin(math.pi * i / k), 0, .13 + .36 * i / k)) for i in range(k + 1)]
    for i, p in enumerate(P):
        d = (P[min(i + 1, k)] - P[max(i - 1, 0)]).normalized(); s = Vector((0, 1, 0)); u = s.cross(d); vs += [p + (s * math.cos(j * math.pi / 5) + u * math.sin(j * math.pi / 5)) * .035 for j in range(10)]
    obj("h", vs, [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(k) for j in range(10)], m, parent=b)
    for x in (-.09, .09): lathe("eye", [(0, -.012), (.04, -.012), (.04, .012), (0, .012)], dk, 20, b).matrix_world = TR((x, -.268, .4)) @ R3(D(90))
    box("mouth", (.14, .02, .02), (0, -.272, .27), dk, .006, b); tag(n, e, y=-.42); return e, b
(S3, B3), (S4, B4) = mug(yel, "you"), mug(red, "me"); SUS = [S1, S2, S3, S4]

# ---------- the thief: an old flip phone, hinge for a jaw
th = empty("thief"); th.parent = dr; th.location = (.05, .98, .13); th.rotation_euler = (0, 0, -.1); shell = M("shell", Base_Color=(.09, .1, .14, 1), Metallic=.5, Roughness=.32); key = M("key", Base_Color=(.86, .84, .76, 1), Roughness=.4); TW, TL = .84, .98
box("lo", (TW, TL, .15), (0, 0, .075), shell, .05, th); box("pad", (TW - .12, TL - .14, .02), (0, 0, .15), dk, .01, th)
for i in range(3):
    for j in range(5): box("ky", (.19, .11, .05), ((i - 1) * .235, -.36 + j * .17, .17), key, .02, th, 3)
lid = empty("lid"); lid.parent = th; lid.location = (0, TL / 2 - .02, .2); hg = lathe("hg", [(0, -.36), (.075, -.36), (.075, .36), (0, .36)], steel, 24, th); hg.matrix_world = TR((0, TL / 2 - .02, .17)) @ R3(0, D(90))
box("up", (TW, TL, .12), (0, -TL / 2, .06), shell, .05, lid); ant = lathe("ant", [(0, 0), (.03, 0), (.03, .2), (.02, .22), (0, .22)], dk, 14, lid); ant.matrix_world = TR((.3, -TL + .02, .06)) @ R3(D(90)); FACE = {}
for k in ("wide", "sly", "happy", "sad"):
    m = M("f" + k); t_ = m.n("TexImage", {"Vector": m.n("TexCoord").outputs["UV"]}, image=K.img(f"{J}/face_{k}.png")); m.link(m.n("Emission", {"Color": t_.outputs[0], "Strength": .95}).outputs[0], m.t.nodes["Material Output"].inputs[0]); f = flat("f" + k, TW - .14, TL - .18, m, lid, (0, -TL / 2, -.004)); f.rotation_euler = (math.pi, 0, 0); FACE[k] = f
bite, BUV = sheet("bite", NW, NH, nm); bite.parent = th
batA = M("ba", Base_Color=(.02, .02, .02, 1), Roughness=.35); batB = M("bb", Base_Color=(.75, .4, .07, 1), Metallic=.8, Roughness=.3)
for i, (x, y, a) in enumerate(((-.95, .55, .3), (-.82, .8, .75), (-1.02, 1.15, -.4), (.98, .5, -.5), (.86, 1.35, .2), (1.08, .95, 1.2), (-.7, 1.5, .1))):
    e = empty("bat"); e.parent = dr; lathe("b1", [(0, -.25), (.07, -.25), (.07, .1), (0, .1)], batA, 24, e); lathe("b2", [(0, .1), (.07, .1), (.07, .235), (.03, .235), (.03, .26), (0, .26)], batB, 24, e); e.location = (x, y, .155); e.rotation_euler = (D(90), 0, a)
for i in range(4): o = box("sac", (.34, .22, .035), ((-.55, .62, 1.05, -1.1)[i], (.3, .32, 1.6, .3)[i], .11 + .01 * i), (red, yel, red, yel)[i], .015, dr); o.rotation_euler = (.05, .08, (.5, -.7, .3, 1.1)[i])
for i in range(44):
    u0, v0 = random.random() * .8, random.random() * .7; sz = random.uniform(.12, .24); p = [(-1, -.8), (.1, -1.1), (1, -.6), (.8, .5), (.2, 1), (-.7, .7)]; r, a = random.uniform(.1, 1.0), random.uniform(0, 6.3)
    o = obj("scr", [(x * sz * .5, y * sz * .5, .03 * math.sin(x * 3 + i)) for x, y in p], [tuple(range(6))], nm, [(u0 + (x + 1) * .08, v0 + (y + 1) * .14) for x, y in p], parent=dr); o.location = (.05 + r * math.cos(a) * 1.05, .95 + r * math.sin(a) * .72, .1 + random.uniform(0, .05)); o.rotation_euler = (random.uniform(-.4, .4), random.uniform(-.4, .4), a)
CR2 = [(obj("crumb", [(-.05, -.03, 0), (.05, -.04, .01), (.03, .05, 0), (-.04, .04, .01)], [(0, 1, 2, 3)], nm, [(.1, .3), (.2, .3), (.2, .5), (.1, .5)], parent=th), random.uniform(-1, 1), random.uniform(.6, 1.4), random.random()) for _ in range(16)]
def thief(t):
    """Jaw angle in degrees, which face, how far the note has gone in (0-1, None = no note)."""
    if t < 40: 
        a = 14 + 8 * abs(math.sin(t * 13)) if t < OPEN else 13 if t < POP else mix(13, 84, out(t, POP, POP + .16)) + 9 * math.exp(-(t - POP) * 6) * math.sin((t - POP) * 26); f = "wide"; e = .12
        if 34.3 < t < GULP: a = 48 + 34 * math.cos((t - 34.3) * 15.5); f = "sly"; e = mix(.12, 1.05, cl((t - 34.3) / (GULP - 34.3)))
        if t >= GULP: e = None; a = mix(14, 82, ease(t, GULP + .12, GULP + .5)); f = "happy"
        if GULP + .55 < t < GULP + 1.1: a = 104 + 5 * math.sin(t * 60)
        return a, f, e
    if t < SLAP: return 82 + 3 * math.sin(t * 2.4), ("sly" if 41.9 < t < 46 else "happy"), None
    if t < SLAM: return 66 + 5 * math.exp(-(t - SLAP) * 5) * math.sin((t - SLAP) * 30), "sad", None
    k = ease(t, 62.0, 62.35); return mix(12, 86, k), "sad", None
def drawer(t):
    o = 1.75 * out(t, OPEN, OPEN + .8) * (1 - ease(t, SLAM - .16, SLAM)) if t < 58 else 1.55 * ease(t, 61.35, 61.95)
    if 28.5 < t < OPEN: o += .05 * abs(math.sin(t * 31)) * (.4 + .6 * (math.sin(t * 5) > -.2))
    return o + .06 * math.exp(-max(0, t - SLAM) * 9) * abs(math.sin((t - SLAM) * 24)) * (t >= SLAM)

# ---------- paper that moves
sm = pic("stm", "statement", .2); stm, SUV = sheet("stm", 1.15, 1.61, sm, 6, 10); lm = pic("ltr", "letter", .26); ltr, LUV = sheet("ltr", 1.0, 1.18, lm, 8, 10)
lamp = empty("lamp"); shade = M("shade", Base_Color=(.02, .09, .065, 1), Roughness=.35, Metallic=.3); lathe("sh", [(.07, .42), (.12, .4), (.5, .02), (.52, 0), (.48, .02), (.1, .37)], shade, 56, lamp); bulb = M("bulb", Base_Color=(1, .85, .6, 1)); bulb.p.inputs["Emission Color"].default_value = (1, .8, .5, 1); lathe("bl", [(0, -.05), (.07, -.02), (.09, .06), (.05, .16), (0, .18)], bulb, 24, lamp); lathe("cd", [(0, .42), (.012, .42), (.012, 4), (0, 4)], dk, 8, lamp)

for o in lamp.children: o.visible_shadow = False
# ---------- phone, light, camera
PC = Vector((0, -.95, .02)); phone = K.Phone(SCR, int(SCREEN_FROM * FPS), int(END3D * FPS))
def phone_pose(t):
    k = cl((t - LAND + .5) / .5) ** 1.6; d = max(0, t - LAND); g = ease(t, 56.5, 57.3); p = PC + Vector((1.3 * (1 - k) + 3.2 * g, -.6 * (1 - k), 4 * (1 - k) + .06 * math.exp(-d * 7) * abs(math.sin(d * 14)))); return TR(p) @ R3(-.7 * (1 - k), .4 * (1 - k), .02 + 1.1 * (1 - k))
P = lambda x, y, wpx, tilt=20, yaw=0: ((lambda t: phone_pose(t) @ phone.point(x, y)), wpx / 1206 * phone.SW, tilt, yaw)
V = lambda x, y, z, w, tilt, yaw: ((lambda t: Vector((x, y, z))), w, tilt, yaw)
key_ = area((.2, -.3, 4.4), 1, (1, .8, .52), .7, (0, -.5, 0)); fill = area((-5, -5, 3.5), 1, (.55, .7, 1), 4, (0, -1.5, -.3)); front = area((1.8, -6.5, 3.2), 1, (1, .86, .66), 1.6, (0, -2.8, -.8)); flash = area((0, -4.5, 2.6), 1, (1, 1, 1), 1.2, (0, .6, .6))
def light(t):
    f = 1.
    for a, b in ((2.55, 2.63), (2.8, 2.92), (3.05, 3.55), (3.62, 3.68), (60.75, 60.83), (60.95, 61.05), (61.2, 61.32)):
        if a <= t < b: f = .02
    if 28.7 < t < 30.2 and math.sin(t * 37) > .72: f = .35
    return f
INT = V(0, -.55, .1, 2.45, 57, -5)
rig = K.Rig([(-1, 0, V(0, -.5, .2, 3.3, 62, 7)), (.1, 2.6, INT), (3.6, 5.0, V(.05, -.5, .1, 1.9, 60, 6)), (8.3, 9.1, V(-1.3, .55, .55, 2.9, 74, -6)), (10.4, 11.0, V(0, .55, .5, 2.7, 74, 4)), (11.9, 12.5, V(1.5, .55, .5, 2.7, 74, 8)), (13.9, 14.8, V(-.6, -.9, .1, 3.7, 44, -7)), (17.0, 17.6, P(603, 1300, 1500, 24, -5)),
    (17.75, 18.2, P(603, 1700, 1440, 22, 4)), (19.2, 19.65, P(603, 950, 1420, 22, -4)), (20.3, 21.0, P(603, 960, 1400, 24, -6)), (23.0, 23.8, P(603, 1350, 1280, 22, 4)), (25.6, 26.6, P(603, 1180, 1260, 24, 6)), (28.4, 29.3, V(0, -2.5, -.65, 3.4, 66, -8)), (30.2, 31.2, V(.03, -2.75, -.62, 2.7, 53, 6)), (32.3, 34.2, V(.03, -2.75, -.55, 2.25, 56, -6)),
    (36.45, 37.0, P(603, 900, 1300, 24, 6)), (40.0, 40.6, V(-.1, -2.8, -.7, 2.9, 44, 9)), (43.15, 43.8, P(603, 1500, 1420, 22, -4)), (45.0, 45.5, P(603, 2020, 1420, 22, 4)), (46.4, 47.3, P(603, 1560, 1400, 22, -4)), (48.3, 48.8, P(603, 2020, 1420, 22, 4)), (48.95, 49.6, V(0, -1.75, .3, 4.0, 48, -5)), (50.45, 51.0, V(.03, -2.8, -.5, 2.6, 52, 6)),
    (51.6, 52.3, P(603, 1600, 1420, 22, -5)), (53.2, 53.6, P(603, 1950, 1420, 22, 4)), (54.05, 54.55, P(603, 690, 1420, 22, -4)), (55.6, 56.15, V(.03, -2.6, -.5, 3.2, 55, 7)), (57.0, 58.0, INT), (61.2, 62.0, V(.03, -2.5, -.4, 3.1, 60, -5))])

for fr in range(F0, F1 + 1, STEP):
    fp = f"{OUT}/{fr:05d}.jpg"
    if os.path.exists(fp): continue
    t = fr / FPS; f = light(t); fl = sum(math.exp(-(t - s) * 13) for s in SUSPECTS if t >= s)
    sw = (.22 * math.exp(-t * .09) + .1 * math.exp(-max(0, t - LAND) * .3) * (t > LAND)) * math.sin(t * 2.1); lamp.matrix_world = TR((0, .45, 6.6)) @ R3(0, sw) @ TR((0, 0, -3.7)); key_.location = (.2 + 4 * math.sin(sw) * -1, -.3, 4.3)
    key_.data.energy = 330 * f; fill.data.energy = 105 * (.35 + .65 * f); front.data.energy = 210 * (.12 + .88 * f); flash.data.energy = 900 * min(1, fl); BGN.default_value = .2 * (.45 + .55 * f); bulb.p.inputs["Emission Strength"].default_value = 14 * f
    # money on the counter
    n2 = t > 57.2; show(note, t < GONE or n2); note.matrix_world = TR((0 - 3.2 * (1 - out(t, 57.2, 57.8)) * n2, -.55, .004)) @ R3(0, 0, .12)
    show(coin, GONE + .1 < t < 14.3); q = cl((t - GONE - .1) / (COIN - GONE - .1)); tilt = D(90) * (1 - q ** 3.2); ph = 34 * t + 60 * q ** 6; coin.matrix_world = TR((.25 * math.sin(t * .9) * (1 - q) + .1, -.5 + .1 * math.cos(t * 1.2) * (1 - q), .02 + CR * math.sin(tilt))) @ R3(0, 0, ph if q < 1 else 0) @ R3(tilt) @ R3(0, 0, -ph * .85 if q < 1 else .1)
    # the line-up
    bk = out(t, 8.35, 8.75) * (1 - ease(t, 13.8, 14.3)); bd.hide_render = not (8.3 < t < 14.35); bd.matrix_world = TR((.25, 1.5, 1.45 + 4 * (1 - bk))) @ R3(D(84))
    for o, x, s in zip(SUS, SX, SUSPECTS):
        k = cl((t - s + .35) / .35); d = max(0, t - s); vis = s - .35 < t < 14.4; show(o, vis); go = ease(t, 13.75, 14.35)
        if vis: o.matrix_world = TR((x + (6 if x > 0 else -6) * go * (1 if x else -1), SY, 3 * (1 - k * k) + .09 * math.exp(-d * 8) * abs(math.sin(d * 16)))) @ R3(0, .06 * math.exp(-d * 6) * math.sin(d * 22))
    tn = out(t, 13.15, 13.5); B3.matrix_world = S3.matrix_world @ R3(0, 0, .25 - 1.75 * tn); B4.matrix_world = S4.matrix_world @ R3(0, 0, -.25 + 1.75 * tn)
    # the statement goes into the phone
    g = cl((t - 16.35) / (FEED - 16.35)); vis = 14.9 < t < FEED; stm.hide_render = not vis; k = out(t, 14.95, 15.5); stm.matrix_world = TR(Vector((-1.2 - 3.2 * (1 - k), -.95, .03)).lerp(PC + Vector((0, .1, .11)), g ** 1.3) + Vector((0, 0, 1.5 * g * (1 - g)))) @ R3(0, .9 * g * (1 - g), .1 * (1 - g)) @ Matrix.Scale(1 - .97 * g ** 2.4, 4)
    # the drawer and the thief
    o_ = drawer(t); dr.matrix_world = TR((0, FY - .06 - o_, DZ)); a, face_, e = thief(t); lid.matrix_local = TR((0, TL / 2 - .02, .2)) @ R3(-D(a))
    for k, m in FACE.items(): m.hide_render = k != face_
    if e is not None and OPEN - .1 < t < 40: bite.hide_render = False; put(bite, [((v - .5) * NH, max(-TL / 2 - .4, -TL / 2 - .5 + u * NW * .8 + e * 1.1), .24 + .12 * max(0, .5 - u) * math.sin(t * 9 if t > 34.3 else 1) - .16 * max(0, .3 - u - e * .4) + .02 * math.sin(v * 9)) for u, v in BUV])
    elif 55.4 < t < SLAM: bite.hide_render = False; k = ease(t, 55.4, 56.1); put(bite, [((.5 - v) * NH, -TL / 2 - .55 + .1 * u, 2.6 - 1.45 * k + u * NW * .7) for u, v in BUV])
    else: bite.hide_render = True
    jump = .1 * math.exp(-max(0, t - POP) * 8) * abs(math.sin((t - POP) * 20)) * (t > POP) + (.1 * abs(math.sin((t - 34.3) * 15.5 / 2)) if 34.3 < t < GULP else 0) + (.35 * ease(t, 56.05, 56.28) if 56 < t < SLAM else 0)
    th.location = (.05, .98, .13 + jump); th.rotation_euler = (.0, .04 * math.sin(t * 15.5) * (34.3 < t < GULP), -.1)
    for i, (o, s, v, p) in enumerate(CR2):
        k = t - GULP - .55 - .02 * i if t > GULP else (t * 1.7 + p) % 1 * .7 if 34.4 < t < GULP else -1; vis = 0 < k < .8; o.hide_render = not vis; o.location = (s * .3 + s * k * 1.1, -.45 - v * k * .8, .3 + 1.7 * v * k - 4.2 * k * k); o.rotation_euler = (k * 9, k * 7 * s, 0)
    # the warrant
    vis = 49.3 < t < 55.2; ltr.hide_render = not vis; u = ease(t, 49.35, 50.1); s = cl((t - 50.6) / (SLAP - 50.6)) ** 2; top = PC + Vector((0, .1, .12)); mid = Vector((0, -1.75, .85)); tip = dr.matrix_world @ TR(th.location) @ Matrix.Rotation(-.1, 4, "Z") @ TR((0, TL / 2 - .02, .2)) @ R3(-D(a)) @ TR((0, -TL * .5, -.03))
    if vis:
        A_ = TR(top.lerp(mid, u)) @ R3(.75 * u, 0, .03 * math.sin(t * 3)) @ Matrix.Scale(.05 + .95 * u, 4); B_ = tip @ R3(math.pi, 0, .06) @ Matrix.Scale(.82, 4)
        if s >= 1: ltr.matrix_world = B_
        else: qa, qb = A_.to_quaternion(), B_.to_quaternion(); ltr.matrix_world = TR(A_.translation.lerp(B_.translation, s) + Vector((0, -.4 * s * (1 - s), .6 * s * (1 - s)))) @ qa.slerp(qb, s).to_matrix().to_4x4() @ Matrix.Scale(mix(A_.to_scale()[0], .82, s), 4)
    shake = sum(a * math.exp(-(t - b) * 8) for a, b in ((.018, LAND), (.012, POP), (.02, SLAP), (.05, SLAM)) + tuple((.012, b) for b in SUSPECTS) if t >= b)
    vis = LAND - .55 <= t < 57.4; show(phone.o, vis); phone.o.matrix_world = phone_pose(t)
    if vis: phone.screen(fr)
    rig.at(t, shake); sc.frame_set(fr); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
