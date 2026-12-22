"""January, 39 days: the kitchen table. Every frame is computed from january_timeline.py.
Usage: Blender -b --factory-startup -P tools/blender_january_scene.py -- <screens> <out> <first> <last> [step] [res%] [samples]"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import blender_kit as K
from blender_kit import M, Matrix, Vector, area, box, cl, ease, empty, flat, grid, lathe, mix, obj, out, put, show
from january_timeline import END3D, FPS, SCREEN_FROM
J = os.path.join(HERE, "../assets/january"); av = sys.argv[sys.argv.index("--") + 1:]
SCR, OUT = av[:2]; F0, F1 = int(av[2]), int(av[3]); STEP = int(av[4]) if len(av) > 4 else 1
os.makedirs(OUT, exist_ok=True); random.seed(12); sc = K.begin(int(av[6]) if len(av) > 6 else 24, int(av[5]) if len(av) > 5 else 100, ((.92, .9, .86, 1), .4))
R3 = lambda x, y=0, z=0: Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")
TR = Matrix.Translation

# ---------- the room
wood = M("wood", Roughness=.5); wood.picture(f"{HERE}/../assets/book/tex_wood.png", bump=.12, coord="Object", scale=(.24, .24, .24), ext="MIRROR")
box("table", (16, 9.4, .5), (0, -1.4, -.25), wood, .06)
wall = M("wall", Roughness=.9); z = wall.n("SeparateXYZ", {"Vector": wall.n("TexCoord").outputs["Object"]}).outputs[1]
ns = wall.n("TexNoise", {"Scale": 1.2, "Detail": 5}).outputs[0]; c = wall.mixc(wall.math("GREATER_THAN", z, .35), (.12, .24, .2, 1), (.86, .72, .5, 1)); wall.link(wall.mixc(wall.math("MULTIPLY", ns, .25), c, (.5, .4, .28, 1)), wall.p.inputs["Base Color"])
w = flat("wall", 30, 16, wall); w.matrix_world = TR((0, 5.2, 1.4)) @ R3(math.radians(90))
cloth = M("cloth", Roughness=.95); cloth.picture(f"{J}/shweshwe.png", bump=.2, scale=(2.1, 1.35, 1)); cloth.p.inputs["Sheen Weight"].default_value = .15
cv, cf, cu = grid(60, 40, lambda u, v: ((u - .5) * 4.4, (v - .5) * 2.8 - .75, .012 + .006 * math.sin(u * 31) * math.sin(v * 23) + .012 * (abs(u - .5) > .485 or abs(v - .5) > .48) * math.sin(u * 60 + v * 50))); obj("cloth", cv, cf, cloth, cu)

# ---------- bread: a loaf along x, cut face to the right
crumb = M("crumb", Roughness=.95); crumb.picture(f"{J}/slice.png", bump=.35, glow=.12); crust = M("crust", Roughness=.75); crust.picture(f"{J}/crust.png", bump=.3, coord="Object", scale=(.9, .9, .9), ext="MIRROR")
for nd in crust.t.nodes:
    if nd.type == "TEX_IMAGE": nd.projection = "BOX"; nd.projection_blend = .3; hs = crust.n("HueSaturation", {"Color": nd.outputs[0], "Hue": .53, "Saturation": .86, "Value": 1.1}); crust.link(hs.outputs[0], crust.p.inputs["Base Color"])
board = M("board", Base_Color=(.5, .27, .1, 1), Roughness=.6); bx = box("board", (2.5, 1.05, .07), (-1.95, .75, .035), board, .03)
def outline(n=40):
    p = [(-.34, 0), (.34, 0), (.345, .2), (.35, .46)]; 
    for i in range(n + 1): a = math.pi * i / n; p.append((.37 * math.cos(a) * (1 - .08 * math.sin(a)), .5 + .25 * math.sin(a) ** .8))
    return p + [(-.35, .46), (-.345, .2)]
OL = outline(); NS, TH = 13, .145; SL = []
for i in range(NS):
    n = len(OL); vs = [(x, y, z) for x in (0, TH * .94) for y, z in OL]; uv = [((y + .37) / .74, z / .745) for _ in (0, 1) for y, z in OL]
    o = obj(f"slice{i}", vs, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], [crumb, crust], uv, smooth=False)
    for f in o.data.polygons: f.material_index = 0 if len(f.vertices) > 4 and not (i == 0 and f.index == 0) else 1
    SL.append((o, Vector((-2.95 + i * TH, .75, .07)), random.uniform(-.02, .02), random.uniform(-1, 1)))
def slice_at(i, age):
    o, p, tw, r = SL[i]; o.hide_render = age > .62; q = cl(age / .62)
    o.matrix_world = TR(p + Vector((.5 * q + .25 * math.sin(q * 3), -4.2 * q * q, 1.9 * math.sin(q * 2.2)))) @ R3(-2.6 * q * r, 1.9 * q, tw + 1.2 * q * r) @ Matrix.Scale(1 - .25 * q, 4)

# ---------- the calendar
base = M("base", Base_Color=(.2, .1, .045, 1), Roughness=.5); steel = M("steel", Base_Color=(.7, .7, .7, 1), Metallic=1, Roughness=.25); CW, CH = 1.2, 1.3
cal = empty("cal"); cal.matrix_world = TR((.02, 1.35, .1)) @ R3(math.radians(74))
box("back", (CW + .16, CH + .14, .1), (0, CH / 2, -.08), base, .02, cal); box("bar", (CW + .1, .09, .06), (0, CH + .01, .035), steel, .02, cal)
ft = box("foot", (CW + .3, .8, .1), (.02, 1.42, .05), base, .03)
PG, PV = [], []
for d in range(40):
    m = M(f"p{d}", Roughness=.8); m.picture(f"{J}/cal/{d:02d}.png", glow=.16); vs, fs, uv = grid(6, 10, lambda u, v: ((u - .5) * CW, v * CH, 0)); PV = uv; PG.append(obj(f"page{d}", vs, fs, m, uv))
HELD = {}
def page_at(d, age):
    """age < 0: still on the block. Then it tears from the bottom and flies over the camera."""
    o = PG[d]; q = cl(age / .6)
    if q == 0:
        if HELD.get(d) != 0: put(o, [((u - .5) * CW, v * CH, 0) for u, v in PV]); HELD[d] = 0
        o.matrix_world = cal.matrix_world @ TR((0, 0, .004)); return
    HELD[d] = 1; b = 1.1 * math.sin(math.pi * cl(q * 1.3)); s = random.Random(d).uniform(-1, 1)
    put(o, [((u - .5) * CW, CH - (1 - v) * CH * math.cos((1 - v) * b * .9), (1 - v) ** 1.5 * CH * math.sin((1 - v) * b)) for u, v in PV])
    o.matrix_world = TR((2.6 * s * q * q, -3.4 * q * q, 2.7 * q * q)) @ cal.matrix_world @ TR((0, 0, .02 + .5 * q)) @ R3(-1.4 * q * q, .9 * s * q, 1.3 * s * q)

# ---------- jars and coins
glass = M("glass"); t = glass.t; lw = glass.n("LayerWeight", {"Blend": .35}).outputs[1]; tr = glass.n("BsdfTransparent", {"Color": (.93, .97, .96, 1)}); gl = glass.n("BsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": .04})
mx = glass.n("MixShader", {0: glass.math("ADD", glass.math("MULTIPLY", lw, .55), .04), 1: tr.outputs[0], 2: gl.outputs[0]}); t.links.new(mx.outputs[0], t.nodes["Material Output"].inputs[0]); glass.m.surface_render_method = "BLENDED"
def jar(name, at, r, h, label):
    e = empty(name); e.location = at
    o = lathe(name + "g", [(0, .015), (r * .9, .015), (r, .09), (r, h * .78), (r * .82, h * .9), (r * .82, h), (r * .87, h + .02), (r * .8, h + .03)], glass, parent=e); o.visible_shadow = False
    m = M(name + "l", Roughness=.85); m.picture(f"{J}/label_{label}.png", glow=.15); a = .95 * (1 if r > .35 else 1.15); q = r + .006; lh = 2 * a * q * 460 / 900
    vs, fs, uv = grid(24, 1, lambda u, v: (q * math.sin((u - .5) * 2 * a), -q * math.cos((u - .5) * 2 * a), h * .4 + (v - .5) * lh)); obj(name + "lb", vs, fs, m, uv, parent=e); return e
J1, J2 = Vector((1.75, .85, 0)), Vector((1.0, .28, 0)); R1, R2 = .47, .36
jar("dec", J1, R1, 1.2, "december"); jan = jar("jan", J2, R2, .92, "january")
gold = M("gold", Base_Color=(.83, .56, .16, 1), Metallic=1, Roughness=.3); silver = M("silver", Base_Color=(.75, .75, .76, 1), Metallic=1, Roughness=.28)
def coin(i, r=.125):
    m = gold if i % 3 else silver; return lathe(f"coin{i}", [(0, -.013), (r * .86, -.013), (r * .9, -.017), (r, -.014), (r, .014), (r * .9, .017), (r * .86, .013), (0, .013)], m, 32)
def heap(at, r, n, z0=.05):
    s = []; k = 0; z = z0
    while len(s) < n:
        ring = r - .16; m = 7
        for j in range(m):
            a = 2 * math.pi * j / 6 + k * .5; q = 0 if j == 6 else ring * random.uniform(.85, 1)
            s.append((at + Vector((q * math.cos(a), q * math.sin(a), z + random.uniform(0, .02) + (.02 if j == 6 else 0))), (random.uniform(-.28, .28), random.uniform(-.28, .28), 0)))
        k += 1; z += .042
    return s[:n]
NC = 98; H1 = heap(J1, R1, NC); C1 = [coin(i) for i in range(NC)]; NJ = 35; H2 = heap(J2, R2, NJ)
def coin_pose(o, p, r, sc_=1): o.hide_render = False; o.matrix_world = TR(p) @ R3(*r) @ Matrix.Scale(sc_, 4)
def coin_drop(i, age):
    p, r = H1[i]; q = cl(age / .42)
    if q <= 0: C1[i].hide_render = True; return
    coin_pose(C1[i], p + Vector((0, 0, (1 - q * q) * (3.4 - p.z))), (r[0] + 5 * (1 - q), r[1] + 7 * (1 - q), 0))
def coin_leave(i, age):
    p, r = H1[i]; q = cl(age / .75); s = random.Random(i).uniform(-1, 1)
    if q >= 1: C1[i].hide_render = True; return
    up = cl(q / .4); p = p.lerp(J1 + Vector((0, 0, 1.45)), up ** .7) if q < .4 else J1 + Vector((2.4 * (q - .4) + s * (q - .4), -5 * (q - .4), 1.45 + 2.2 * (q - .4) - 5 * (q - .4) ** 2)); coin_pose(C1[i], p, (r[0] + 14 * q, r[1] + 9 * q, 0))
def coin_hop(i, j, q):
    a, ra = H1[i]; b, rb = H2[j]
    if q <= 0: return coin_pose(C1[i], a, ra)
    if q >= 1: return coin_pose(C1[i], b, rb)
    m1, m2 = J1 + Vector((0, 0, 1.5)), J2 + Vector((0, 0, 1.4))
    p = a.lerp(m1, q / .3) if q < .3 else m1.lerp(m2, (q - .3) / .35) + Vector((0, 0, .5 * math.sin(math.pi * (q - .3) / .35))) if q < .65 else m2.lerp(b, ((q - .65) / .35) ** 1.6)
    coin_pose(C1[i], p, (ra[0] + 12 * q, ra[1] + 8 * q, 0))

# ---------- school books with the slip on top
books = empty("books"); brown = M("brown", Roughness=.8); nz = brown.n("TexNoise", {"Scale": 9, "Detail": 7}).outputs[0]; brown.link(brown.mixc(nz, (.38, .2, .08, 1), (.52, .3, .14, 1)), brown.p.inputs["Base Color"]); leafs = M("leafs", Base_Color=(.85, .81, .7, 1), Roughness=.9); lab = M("lab", Roughness=.8); lab.picture(f"{J}/label_maths.png", glow=.12); z = 0
for i, (th, a) in enumerate(((.17, .05), (.13, -.09), (.19, .03), (.12, -.04))):
    e = empty(f"bk{i}"); e.parent = books; e.location = (0, 0, z); e.rotation_euler = (0, 0, a); box("lv", (1.0, 1.36, th - .03), (.015, 0, th / 2), leafs, .005, e); box("cu", (1.06, 1.42, .018), (0, 0, th - .009), brown, .008, e); box("cd", (1.06, 1.42, .018), (0, 0, .009), brown, .008, e); box("sp", (.03, 1.42, th), (-.52, 0, th / 2), brown, .012, e); z += th
flat("lb", .55, .35, lab, books, (-.12, .42, z + .004)).rotation_euler = (0, 0, -.04)
slip = M("slip", Roughness=.75); slip.picture(f"{J}/fees.png", glow=.2); sv, sf, su = grid(12, 14, lambda u, v: ((u - .5) * .86, (v - .5) * 1.13, .02 + .05 * (u * v) ** 3)); so = obj("slip", sv, sf, slip, su, parent=books); so.location = (.06, -.1, z); so.rotation_euler = (0, 0, .1)
pc = M("pencil", Base_Color=(.8, .1, .05, 1), Roughness=.35); pl = lathe("pencil", [(0, -.5), (.035, -.5), (.035, .42), (.008, .55), (0, .56)], pc, 6, books); pl.matrix_world = TR((-.36, -.35, z + .035)) @ R3(math.radians(90), 0, .5)
BOOKS = Vector((1.75, -.95, .02))

# ---------- the couch
couch = empty("couch"); fab = M("fab", Roughness=.95); fn = fab.n("TexNoise", {"Scale": 70, "Detail": 3}).outputs[0]; fab.link(fab.mixc(fn, (.62, .16, .07, 1), (.82, .28, .12, 1)), fab.p.inputs["Base Color"]); fab.link(fab.n("Bump", {"Height": fn, "Strength": .3, "Distance": .01}).outputs[0], fab.p.inputs["Normal"]); leg = M("leg", Base_Color=(.12, .06, .03, 1), Roughness=.4)
for s, a, b in (((1.1, .46, .16), (0, 0, .17), .05), ((1.1, .15, .5), (0, .2, .33), .06), ((.15, .5, .36), (-.54, 0, .27), .06), ((.15, .5, .36), (.54, 0, .27), .06), ((.46, .36, .12), (-.235, -.05, .3), .05), ((.46, .36, .12), (.235, -.05, .3), .05), ((.44, .11, .27), (-.235, .1, .45), .05), ((.44, .11, .27), (.235, .1, .45), .05)): box("cs", s, a, fab, b, couch, 5)
for x in (-.5, .5):
    for y in (-.17, .2): lathe("lg", [(0, 0), (.022, 0), (.034, .1), (0, .1)], leg, 14, couch).location = (x, y, 0)
yel = M("yel", Base_Color=(.86, .6, .12, 1), Roughness=.9); cs = box("cushion", (.24, .09, .24), (-.36, -.03, .47), yel, .045, couch, 5); cs.rotation_euler = (-.3, .2, .3)
COUCH = Vector((-1.08, -.78, .02))

# ---------- phone, light, camera
PC = Vector((0, -.95, .02)); phone = K.Phone(SCR, int(SCREEN_FROM * FPS), int(END3D * FPS))
def phone_pose(t):
    k = out(t, 14.7, 15.5); d = max(0, t - 15.5); u = ease(t, 65.6, 67.2)
    p = PC + Vector((mix(-1.5, 0, k), mix(-1.5, 0, k), mix(5, 0, k) + .05 * math.exp(-d * 7) * abs(math.sin(d * 14)))); r = [mix(-.9, 0, k), mix(-.8, 0, k), mix(1.6, .02, k)]
    if u: p = p + Vector((-.8 * u, .1 * u, (.72 + .03 * math.sin(t * 1.6)) * u)); r = [mix(0, .62, u), .05 * math.sin(t) * u, .02]
    return TR(p) @ R3(*r)
P = lambda x, y, wpx, tilt=20, yaw=0: ((lambda t: phone_pose(t) @ phone.point(x, y)), wpx / 1206 * phone.SW, tilt, yaw)
V = lambda x, y, z, w, tilt, yaw: ((lambda t: Vector((x, y, z))), w, tilt, yaw)
area((-5.5, 1.5, 5), 700, (1, .88, .72), 1.8); area((5, -4, 5), 170, (.8, .89, 1), 4); area((-2, 3.2, 4), 130, (1, .8, .55), 2.5, (0, 5.2, 1.8))
WIDE = V(-.1, .5, .55, 5.2, 64, 0)
rig = K.Rig([(-1, 0, V(1.7, .85, .55, 2.5, 70, 14)), (1.5, 2.9, V(.02, 1.3, .8, 2.5, 72, -4)), (5.2, 6.3, V(-1.0, .85, .6, 3.7, 66, 12)), (8.6, 9.8, V(.6, .1, .45, 4.5, 60, 9)), (11.0, 12.2, WIDE), (12.6, 14.2, V(.1, .4, .6, 5.6, 58, -6)),
    (14.6, 15.6, V(0, -.7, .1, 2.6, 40, -9)), (15.8, 16.9, P(603, 1130, 1500, 24, -5)), (19.6, 20.2, P(603, 2100, 1420, 24, 6)), (20.45, 21.0, P(603, 1560, 1420, 22, -5)), (21.15, 21.6, P(603, 860, 1380, 20, -4)), (24.2, 24.9, P(603, 1280, 1420, 22, 4)), (25.0, 25.45, P(603, 1640, 1420, 22, 5)),
    (26.05, 26.65, P(603, 2020, 1500, 24, -5)), (26.95, 27.5, P(603, 880, 1500, 22, -4)), (27.7, 28.15, P(603, 2080, 1450, 24, 6)), (28.5, 29.1, P(603, 1700, 1450, 22, 4)), (29.6, 30.1, P(603, 800, 1450, 22, -5)), (30.5, 31.3, P(603, 1000, 1500, 24, -6)),
    (31.7, 32.7, P(480, 830, 1130, 28, 7)), (33.2, 34.2, P(603, 1500, 1380, 22, 4)), (38.3, 39.1, V(-.42, -.82, .22, 2.35, 50, -12)), (40.3, 41.1, P(603, 1540, 1380, 22, -4)), (42.0, 42.6, P(603, 1520, 1400, 22, 4)), (44.0, 44.5, V(-.5, -.8, .22, 2.5, 50, 9)),
    (45.6, 46.5, P(603, 1560, 1380, 22, -4)), (47.0, 48.4, P(603, 1740, 1240, 26, 4)), (50.2, 51.2, P(603, 1600, 1420, 22, -5)), (52.9, 53.5, P(603, 1880, 1400, 24, -5)), (53.9, 54.5, P(603, 1960, 1420, 24, 5)), (55.7, 56.2, P(603, 1250, 1480, 22, -4)), (56.5, 57.0, P(603, 2000, 1450, 22, 4)), (57.25, 57.6, P(603, 1300, 1480, 22, 4)), (57.65, 57.95, P(603, 2020, 1480, 22, 4)),
    (58.15, 58.9, V(1.3, .55, .62, 2.7, 66, 12)), (59.8, 60.6, P(603, 1130, 1500, 24, -6)), (61.4, 62.3, P(520, 900, 1230, 26, 6)), (62.6, 63.6, V(-.15, .6, .6, 5.0, 64, 0)), (64.9, 65.7, V(-1.6, .8, .5, 2.6, 66, 18)), (66.2, 67.4, V(.12, .2, .68, 3.9, 60, 3))])

# ---------- the story clock: the lean weeks run 5.4-10.8 s, then rewind
RIP = [5.4 + 5.4 * (k / 33) ** .72 for k in range(1, 34)]; RIP2 = [62.95 + 1.9 * (k / 39) ** .85 for k in range(1, 40)]
EAT = [5.75 + i * .37 for i in range(NS - 1)]; EAT2 = [63.3 + i * .27 for i in range(7)]; GO = [5.5 + 5.0 * (i / (NC - 2)) ** .9 for i in range(NC - 1)]; HOP = [58.35 + i * .034 for i in range(NJ)]
def story(t): return t if t < 12.75 else mix(12.0, 2.9, ease(t, 12.75, 14.05))
for fr in range(F0, F1 + 1, STEP):
    fp = f"{OUT}/{fr:05d}.jpg"
    if os.path.exists(fp): continue
    t = fr / FPS; u = story(t); late = t > 62.5
    rips = RIP2 if late else RIP; now = t if late else u; gone = sum(1 for r in rips if now >= r)
    for d in range(40):
        k = 39 - d; age = now - rips[k] if k < len(rips) else -1   # page d is torn k-th
        vis = (k in (gone, gone + 1)) or 0 <= age < .6; PG[d].hide_render = not vis
        if vis: page_at(d, max(0, age)); 
        if vis and k == gone + 1: PG[d].matrix_world = cal.matrix_world @ TR((0, 0, .001))
    for i in range(NS):
        j = NS - 1 - i; e = EAT2 if late else EAT; slice_at(i, max(0, now - e[j]) if j < len(e) else 0)
    for i in range(NC):
        top = NC - 1 - i
        if 58 < t: coin_hop(i, top, cl((t - HOP[top]) / .8)) if top < NJ else coin_pose(C1[i], *H1[i])
        elif u < 5.4: coin_drop(i, u + .55 - i * .021)
        elif top < len(GO): coin_leave(i, u - GO[top]) if u >= GO[top] else coin_pose(C1[i], *H1[i])
        else: coin_pose(C1[i], *H1[i])
    show(jan, t > 57.9)
    # books land, and everything jumps
    k = cl((u - 9.95) / .3); on = 9.95 <= u < 13 and t < 14.2; show(books, on)
    books.matrix_world = TR(BOOKS + Vector((0, 0, 4.5 * (1 - k * k) + .12 * math.exp(-max(0, u - 10.25) * 9) * abs(math.sin(max(0, u - 10.25) * 15))))) @ R3(.25 * (1 - k), 0, -.16 - .5 * (1 - k))
    shake = .03 * math.exp(-max(0, t - 10.25) * 7) * (t >= 10.25) + .012 * math.exp(-max(0, t - 39.2) * 8) * (t >= 39.2)
    # couch arrives on its word, then goes, in two sulky pushes
    show(couch, 38.75 <= t < 46); k = cl((t - 38.75) / .42); b = max(0, t - 39.17); go = .35 * ease(t, 44.35, 44.75) + 4.6 * ease(t, 44.95, 45.9)
    couch.matrix_world = TR(COUCH + Vector((-go, .25 * go * .3, 3.2 * (1 - k * k) + .1 * math.exp(-b * 8) * abs(math.sin(b * 15))))) @ R3(.06 * math.sin(b * 25) * math.exp(-b * 6), -.05 * ease(t, 44.95, 45.2), .28 + .5 * ease(t, 44.35, 44.9))
    vis = t >= 14.65; show(phone.o, vis); phone.o.matrix_world = phone_pose(t)
    if vis: phone.screen(fr)
    rig.at(t, shake); sc.frame_set(fr); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
