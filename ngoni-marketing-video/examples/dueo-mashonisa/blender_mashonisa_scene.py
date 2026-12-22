"""Mashonisa v3, the 3D scene. 1 unit = 10 cm. Every frame is computed from the clock in mashonisa3_timeline.py.
Usage: Blender -b --factory-startup -P tools/blender_mashonisa_scene.py -- <screens dir> <out dir> <first> <last> [step] [res%] [samples]"""
import bpy, math, os, random, sys
from mathutils import Matrix, Vector, noise
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mashonisa3_timeline import FPS, END3D
A = os.path.join(HERE, "..", "assets"); av = sys.argv[sys.argv.index("--") + 1:]
SCR, OUT = av[:2]; F0, F1 = int(av[2]), int(av[3]); STEP = int(av[4]) if len(av) > 4 else 1; PCT = int(av[5]) if len(av) > 5 else 100; SMP = int(av[6]) if len(av) > 6 else 24
os.makedirs(OUT, exist_ok=True); random.seed(9)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
sc.eevee.taa_render_samples = SMP
sc.render.resolution_x = sc.render.resolution_y = 1080; sc.render.resolution_percentage = PCT; sc.render.fps = FPS
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95; sc.render.use_persistent_data = True
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.95, .86, .74, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .5

# ---------- helpers
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def ease(t, a, b): x = cl((t - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10)
def out(t, a, b): return 1 - (1 - cl((t - a) / (b - a))) ** 3
mix = lambda a, b, k: a + (b - a) * k
def img(p, cs="sRGB"): i = bpy.data.images.load(os.path.abspath(p)); i.colorspace_settings.name = cs; return i
class M:
    def __init__(s, name, **kw):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.p = s.t.nodes["Principled BSDF"]
        for k, v in kw.items(): s.p.inputs[k.replace("_", " ")].default_value = v
    def n(s, kind, ins={}, **props):
        x = s.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items(): setattr(x, k, v)
        for k, v in ins.items():
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[k])
            else: x.inputs[k].default_value = v
        return x
    def math(s, op, a, b=0., c=0., clamp=False): return s.n("Math", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def link(s, a, b): s.t.links.new(a, b)
    def val(s, v=0.): x = s.t.nodes.new("ShaderNodeValue"); x.outputs[0].default_value = v; return x.outputs[0]
    def mixc(s, f, a, b):
        x = s.t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"
        for k, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[k])
            else: x.inputs[k].default_value = v
        return x.outputs[2]
def obj(name, vs, fs, mat, uvs=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(mat.m if isinstance(mat, M) else mat)
    if uvs:
        l = me.uv_layers.new()
        for lp in me.loops: l.data[lp.index].uv = uvs[lp.vertex_index]
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def grid(nx, ny, f):
    vs, uv, fs = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1): u, v = i / nx, j / ny; vs.append(f(u, v)); uv.append((u, v))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    return vs, fs, uv
def put(o, vs): o.data.vertices.foreach_set("co", [c for v in vs for c in v]); o.data.update()
def lathe(name, prof, mat, n=64):
    vs = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in prof for k in range(n)]
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
    return obj(name, vs, fs, mat)
def rrect(W, H, r, n=14):
    p = []
    for cx, cy, a0 in ((W/2-r, H/2-r, 0), (-W/2+r, H/2-r, 90), (-W/2+r, -H/2+r, 180), (W/2-r, -H/2+r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return p
def empty(name): o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); return o

# ---------- table
wood = M("wood", Roughness=.5); tc = wood.n("TexCoord").outputs["Object"]
mp = wood.n("Mapping", {"Vector": tc, "Scale": (.24, .24, .24), "Location": (.42, .5, 0)}).outputs[0]
wi = wood.n("TexImage", {"Vector": mp}, image=img(f"{A}/book/tex_wood.png"), extension="MIRROR").outputs[0]
wood.link(wood.n("HueSaturation", {"Color": wi, "Value": 1.25, "Saturation": 1.0}).outputs[0], wood.p.inputs["Base Color"])
wood.link(wood.n("Bump", {"Height": wi, "Strength": .12, "Distance": .02}).outputs[0], wood.p.inputs["Normal"])
obj("table", [(-14, -14, 0), (14, -14, 0), (14, 14, 0), (-14, 14, 0)], [(0, 1, 2, 3)], wood, smooth=False)

# ---------- book (gutter at x = 0)
PW, PH = 1.48, 2.22; book = empty("book")
def pz(x): x = abs(x); return .045 + .1 * (1 - math.exp(-x / .11)) - .012 * (x / PW) ** 3
cover = M("cover", Base_Color=(.035, .012, .012, 1), Roughness=.62)
cv = obj("cover", [(x, y, z) for z in (.002, .03) for x, y in rrect(2 * PW + .12, PH + .12, .05, 6)], [tuple(range(27, -1, -1)), tuple(range(28, 56))] + [(i, (i + 1) % 28, 28 + (i + 1) % 28, 28 + i) for i in range(28)], cover, smooth=False); cv.parent = book
edge = M("edge", Roughness=.9); g = edge.n("TexCoord").outputs["Object"]
wv = edge.n("TexWave", {"Vector": g, "Scale": 26, "Distortion": 1.5}, bands_direction="Z").outputs[1]
edge.link(edge.mixc(wv, (.42, .33, .22, 1), (.72, .61, .44, 1)), edge.p.inputs["Base Color"])
for sgn in (-1, 1):
    N = 48; prof = [(sgn * PW * i / N, pz(PW * i / N)) for i in range(N + 1)]; vs, fs = [], []
    for y in (-PH / 2, PH / 2):
        for x, z in prof: vs += [(x, y, z - .002), (x, y, .03)]
    m = 2 * (N + 1)
    for b in (0, m): fs += [(b + 2 * i, b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1) for i in range(N)]
    fs += [(2 * i, 2 * i + 2, m + 2 * i + 2, m + 2 * i) for i in range(N)]; fs.append((2 * N, 2 * N + 1, m + 2 * N + 1, m + 2 * N))
    obj("block", vs, fs, edge, smooth=False).parent = book
bump = lambda m, c, d=.004: m.link(m.n("Bump", {"Height": c, "Strength": .25, "Distance": d}).outputs[0], m.p.inputs["Normal"])
# left: page eight, clean until the tea lands on it
p8 = M("p8", Roughness=.85); uvn = p8.n("UVMap").outputs[0]
ca = p8.n("TexImage", {"Vector": uvn}, image=img(f"{A}/book/tex_p8_clean.png")).outputs[0]; cb = p8.n("TexImage", {"Vector": uvn}, image=img(f"{A}/book/tex_p8.png")).outputs[0]
sx = p8.n("SeparateXYZ", {"Vector": uvn}).outputs; TEA = (.72, .765)
dx = p8.math("SUBTRACT", sx[0], TEA[0]); dy = p8.math("MULTIPLY", p8.math("SUBTRACT", sx[1], TEA[1]), 1.5)
dist = p8.math("SQRT", p8.math("ADD", p8.math("MULTIPLY", dx, dx), p8.math("MULTIPLY", dy, dy)))
nz = p8.n("TexNoise", {"Vector": uvn, "Scale": 7, "Detail": 6}).outputs[0]; teaR = p8.val(-1)
front = p8.math("SUBTRACT", p8.math("ADD", teaR, p8.math("MULTIPLY", p8.math("SUBTRACT", nz, .5), .28)), dist)
got = p8.math("MULTIPLY", front, 22, clamp=True); wetrim = p8.math("MULTIPLY", got, p8.math("SUBTRACT", 1, p8.math("MULTIPLY", front, 9, clamp=True)))
teaWet = p8.val(0); col = p8.mixc(got, ca, cb); col = p8.mixc(p8.math("MULTIPLY", wetrim, p8.math("MULTIPLY", teaWet, .75)), col, (.2, .07, .015, 1))
p8.link(col, p8.p.inputs["Base Color"]); p8.link(p8.math("SUBTRACT", .85, p8.math("MULTIPLY", got, p8.math("MULTIPLY", teaWet, .7))), p8.p.inputs["Roughness"]); bump(p8, cb)
page = lambda x0, x1, dz=0: (lambda u, v: (mix(x0, x1, u), (v - .5) * PH, pz(mix(x0, x1, u)) + dz))
vs, fs, uv = grid(60, 40, page(-PW, 0)); obj("page8", vs, fs, p8, uv).parent = book
bl = M("blank", Roughness=.88); bi = bl.n("TexImage", image=img(f"{A}/book/tex_blank.png")).outputs[0]; bl.link(bi, bl.p.inputs["Base Color"]); bump(bl, bi)
vs, fs, uv = grid(60, 40, page(0, PW)); obj("page11", vs, fs, bl, uv).parent = book
# right: page nine, which burns from the outside in and leaves a stub
p9 = M("p9", Roughness=.86); uvn = p9.n("UVMap").outputs[0]; ci = p9.n("TexImage", {"Vector": uvn}, image=img(f"{A}/book/tex_p9.png")).outputs[0]; s9 = p9.n("SeparateXYZ", {"Vector": uvn}).outputs
nz = p9.math("ADD", p9.math("MULTIPLY", p9.math("SUBTRACT", p9.n("TexNoise", {"Vector": uvn, "Scale": 5, "Detail": 8, "Roughness": .62}).outputs[0], .5), .42), p9.math("MULTIPLY", s9[1], .28))
T9 = p9.val(9); glow = p9.val(0); left = p9.math("SUBTRACT", T9, p9.math("ADD", s9[0], nz))      # > 0: still paper
char = p9.math("SUBTRACT", 1, p9.math("MULTIPLY", left, 7, clamp=True)); black = p9.math("SUBTRACT", 1, p9.math("MULTIPLY", left, 22, clamp=True))
c = p9.mixc(char, ci, (.16, .06, .02, 1)); c = p9.mixc(black, c, (.006, .004, .003, 1)); p9.link(c, p9.p.inputs["Base Color"]); bump(p9, ci)
em = p9.math("MULTIPLY", p9.math("SUBTRACT", 1, p9.math("MULTIPLY", left, 75, clamp=True)), glow)
p9.p.inputs["Emission Color"].default_value = (1, .23, .03, 1); p9.link(p9.math("MULTIPLY", em, 9), p9.p.inputs["Emission Strength"])
p9.link(p9.math("GREATER_THAN", left, 0), p9.p.inputs["Alpha"]); p9.m.surface_render_method = "DITHERED"
P9 = page(.012, PW, .006); vs, fs, UV9 = grid(70, 60, P9); BASE9 = vs; page9 = obj("page9", vs, fs, p9, UV9); page9.parent = book
BURN0, BURN1 = 6.95, 9.25; T = lambda t: mix(1.5, .3, cl((t - BURN0) / (BURN1 - BURN0)) ** .85) if t >= BURN0 else 9
def burn_x(v, t):   # where the front is along the page at height v (shader noise not included)
    return cl(T(t) - .28 * v - .0, 0, 1.02)
# flames and embers
fl = M("flame"); nt = fl.t; uvf = fl.n("UVMap").outputs[0]; rnd = fl.n("ObjectInfo").outputs["Random"]; ft = fl.val(0); power = fl.n("Attribute", attribute_type="OBJECT", attribute_name="power").outputs["Fac"]
s = fl.n("SeparateXYZ", {"Vector": uvf}).outputs
cmb = fl.n("CombineXYZ", {0: fl.math("ADD", fl.math("MULTIPLY", s[0], 1.6), fl.math("MULTIPLY", rnd, 40)), 1: fl.math("SUBTRACT", fl.math("MULTIPLY", s[1], 1.7), fl.math("MULTIPLY", ft, 2.6)), 2: fl.math("MULTIPLY", ft, .6)}).outputs[0]
ns = fl.math("SUBTRACT", fl.n("TexNoise", {"Vector": cmb, "Scale": 1.7, "Detail": 3}).outputs[0], .5)
xx = fl.math("ADD", fl.math("SUBTRACT", s[0], .5), fl.math("MULTIPLY", ns, fl.math("MULTIPLY", s[1], .95)))
half = fl.math("MULTIPLY", fl.math("POWER", fl.math("SUBTRACT", 1, s[1], clamp=True), .8), fl.math("MULTIPLY", fl.math("POWER", fl.math("ADD", s[1], .02), .35), .42))
body = fl.math("SUBTRACT", 1, fl.math("DIVIDE", fl.math("ABSOLUTE", xx), fl.math("ADD", half, .001)), clamp=True)
rp = fl.n("ValToRGB", {"Fac": body}); e = rp.color_ramp.elements; e[0].color = (.9, .1, .01, 1); e[1].color = (1, .78, .3, 1); e[1].position = .8; k = e.new(.35); k.color = (1, .33, .03, 1)
emn = fl.n("Emission", {"Color": rp.outputs[0], "Strength": 1.45}); trn = fl.n("BsdfTransparent")
mx = fl.n("MixShader", {0: fl.math("MULTIPLY", fl.math("MULTIPLY", body, 2.2, clamp=True), power), 1: trn.outputs[0], 2: emn.outputs[0]}); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0]); fl.m.surface_render_method = "BLENDED"
FL = []
for i in range(30):
    o = obj(f"fl{i}", [(-.5, 0, 0), (.5, 0, 0), (.5, 1, 0), (-.5, 1, 0)], [(0, 1, 2, 3)], fl, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False); o.visible_shadow = False
    o["power"] = 1.0; FL.append((o, (i + random.random() * .7) / 30, random.uniform(.32, .72), random.uniform(0, 6)))
ember = M("ember", Base_Color=(0, 0, 0, 1)); ember.p.inputs["Emission Color"].default_value = (1, .33, .06, 1); ember.p.inputs["Emission Strength"].default_value = 6
EM = []
for i in range(70):
    o = lathe(f"em{i}", [(0, -1), (.8, -.5), (.9, .4), (0, 1)], ember, 6); o.visible_shadow = False
    EM.append((o, random.uniform(BURN0 + .1, BURN1), random.random(), random.uniform(.8, 1.7), random.uniform(.004, .011), random.uniform(0, 9)))
fire = bpy.data.objects.new("fire", bpy.data.lights.new("fire", "POINT")); sc.collection.objects.link(fire); fire.data.color = (1, .42, .12); fire.data.shadow_soft_size = .3

# ---------- mug of tea, pen, tea drops
mug = empty("mug"); en = M("enamel", Base_Color=(.86, .85, .8, 1), Roughness=.22, Coat_Weight=.6); blue = M("rim", Base_Color=(.012, .03, .16, 1), Roughness=.25)
lathe("cup", [(0, .012), (.36, .012), (.39, .03), (.4, .08), (.4, .76), (.375, .76), (.375, .1), (0, .1)], en).parent = mug
lathe("lip", [(.408, .735), (.415, .76), (.4, .785), (.375, .78), (.37, .75)], blue).parent = mug
tea = M("tea", Base_Color=(.16, .035, .006, 1), Roughness=.04); lathe("teatop", [(0, .62), (.376, .62)], tea).parent = mug
cu = bpy.data.curves.new("h", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .045; cu.bevel_resolution = 6; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
for b, (co, h1, h2) in zip(sp.bezier_points, (((.39, 0, .62), (.3, 0, .62), (.6, 0, .66)), ((.7, 0, .4), (.7, 0, .55), (.7, 0, .25)), ((.39, 0, .18), (.55, 0, .14), (.3, 0, .18)))): b.co, b.handle_left, b.handle_right = co, h1, h2
hd = bpy.data.objects.new("handle", cu); cu.materials.append(en.m); sc.collection.objects.link(hd); hd.parent = mug
pen = empty("pen"); clear = M("barrel", Base_Color=(.75, .3, .02, 1), Roughness=.25, Coat_Weight=.5); cap = M("cap", Base_Color=(.01, .03, .3, 1), Roughness=.3); metal = M("tip", Base_Color=(.8, .62, .3, 1), Metallic=1, Roughness=.3)
for o in (lathe("barrel", [(0, -.62), (.04, -.62), (.04, .62), (.026, .7)], clear, 6), lathe("tip", [(.026, .7), (.008, .79), (0, .8)], metal, 16), lathe("cap", [(0, -.68), (.046, -.68), (.05, -.2), (.044, -.2)], cap, 24)): o.parent = pen
drops = [(lathe(f"dr{i}", [(0, -1), (.6, -.8), (1, -.1), (.75, .6), (.25, 1.5), (0, 2)], tea, 20), t0, dx, dy, r) for i, (t0, dx, dy, r) in enumerate(((3.45, 0, 0, .06), (3.85, -.12, .06, .045), (4.1, .09, -.08, .05)))]
SPL = [(lathe(f"sp{i}", [(0, -1), (.9, -.4), (.9, .4), (0, 1)], tea, 10), random.uniform(0, 6.3), random.uniform(.25, .75), random.uniform(.006, .013), random.choice((3.75, 4.15, 4.4))) for i in range(18)]
tx, ty = -PW + TEA[0] * PW, (TEA[1] - .5) * PH

# ---------- phone
W, H, D, SW = .755, 1.636, .082, .755 * .945; SH = SW * 2622 / 1206; phone = empty("phone"); PXC = (.79, -.02)
alu = M("alu", Base_Color=(.09, .095, .1, 1), Metallic=.95, Roughness=.27); glass = M("glass", Base_Color=(.003, .003, .004, 1), Roughness=.08)
prof = [(-.012, 0), (-.003, .006), (0, .016), (0, D - .016), (-.003, D - .006), (-.01, D)]; rings = [rrect(W + 2 * a, H + 2 * a, .118 + a) for a, _ in prof]; n = len(rings[0])
vs = [(x, y, z) for r, (_, z) in zip(rings, prof) for x, y in r]; fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
obj("body", vs, fs + [tuple(range(n - 1, -1, -1))], alu).parent = phone
obj("bezel", [(x, y, D) for x, y in rings[-1]], [tuple(range(n))], glass, smooth=False).parent = phone
sm = M("screen"); si = img(f"{SCR}/00300.jpg"); sn = sm.n("TexImage", {"Vector": sm.n("UVMap").outputs[0]}, image=si, interpolation="Cubic", extension="EXTEND"); se = sm.n("Emission", {"Color": sn.outputs[0]}); sm.link(se.outputs[0], sm.t.nodes["Material Output"].inputs[0])
sr = rrect(SW, SH, .098); obj("screen", [(x, y, D + .0008) for x, y in sr], [tuple(range(n))], sm, [(x / SW + .5, y / SH + .5) for x, y in sr], smooth=False).parent = phone

# ---------- the signed agreement
AW, AH = 1.3, 1.3 * 842 / 595; pm = M("pdf", Roughness=.7); pi = pm.n("TexImage", {"Vector": pm.n("UVMap").outputs[0]}, image=img(f"{A}/pdf/joyce.png"), interpolation="Cubic").outputs[0]
pm.link(pm.mixc(.72, pi, (0, 0, 0, 1)), pm.p.inputs["Base Color"]); pm.link(pi, pm.p.inputs["Emission Color"]); pm.p.inputs["Emission Strength"].default_value = .62
vs, fs, uv = grid(24, 34, lambda u, v: ((u - .5) * AW, (v - .5) * AH, 0)); pdf = obj("pdf", vs, fs, pm, uv); PB = uv

# ---------- light and camera
def area(loc, e, c, size, to=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.color = c; l.size = size; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
area((-5.5, 3.5, 4.6), 620, (1, .84, .66), 1.6); area((4.5, -2.5, 5), 130, (.78, .88, 1), 4)
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 50; cd.clip_start = .02; cd.shift_y = -.1; cd.dof.use_dof = True

# ---------- where things are at time t
def phone_pose(t):
    k = out(t, 9.15, 9.95); z = mix(5, 0, k) + .05 * math.exp(-max(0, t - 9.95) * 7) * abs(math.sin(max(0, t - 9.95) * 14)); u = ease(t, 53.9, 54.9)
    loc = Vector((PXC[0] + mix(1.6, 0, k), PXC[1] + mix(-1.4, 0, k), .146 + z)); rot = [mix(-.9, 0, k), mix(.8, 0, k), mix(-1.6, -.03, k)]
    if u > 0: loc = loc.lerp(Vector((PXC[0], PXC[1], .75 + .03 * math.sin(t * 1.6))), u); rot = [mix(rot[0], .2, u), mix(0, .05 * math.sin(t * 1.1), u), mix(-.03, -.05, u)]
    return Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
def px(x, y, t): return phone_pose(t) @ Vector(((x / 1206 - .5) * SW, (.5 - y / 2622) * SH, D))
PDFC = Vector((PXC[0], PXC[1] + .1, 1.0))
pd = lambda u, v: PDFC + Vector(((u - .5) * AW, (.5 - v) * AH, 0))
def P(x, y, wpx, tilt=20, yaw=0): return (lambda t: px(x, y, t), wpx / 1206 * SW, tilt, yaw)
def V(x, y, z, w, tilt, yaw): return (lambda t: Vector((x, y, z)), w, tilt, yaw)
CAM = [  # move starts, move ends, pose
    (-1, 0, V(-.1, .35, .1, 4.3, 54, -34)), (0, 2.6, V(-.15, .15, .1, 3.7, 38, -10)), (2.7, 3.6, V(-.72, .56, .14, 1.75, 30, -14)), (3.6, 5.6, V(-.68, .57, .14, 1.4, 24, -4)),
    (5.6, 6.6, V(.66, .3, .15, 2.1, 38, 14)), (6.9, 9.0, V(.55, .1, .15, 2.6, 44, 22)), (9.1, 10.1, V(.55, -.05, .15, 3.3, 36, -12)), (10.4, 12.5, P(603, 1311, 3500, 26, -6)),
    (12.7, 13.6, P(603, 2140, 1420, 24, 7)), (14.05, 14.8, P(603, 800, 1380, 22, -7)), (16.0, 16.6, P(603, 1130, 1380, 22, -5)), (17.6, 18.2, P(603, 1560, 1380, 24, 5)), (19.5, 20.6, P(603, 1800, 1340, 20, 0)),
    (20.8, 23.4, P(603, 1880, 1215, 26, 4)), (23.7, 24.5, P(603, 1500, 1400, 22, -6)), (24.75, 25.3, P(603, 2090, 1440, 24, -4)), (25.9, 26.55, P(603, 2100, 1420, 22, 6)), (26.8, 27.5, P(603, 1560, 1420, 22, 5)),
    (28.1, 28.7, P(603, 1960, 1420, 22, -4)), (29.0, 29.5, P(603, 1330, 1420, 20, -4)), (30.0, 30.6, P(603, 1870, 1440, 24, 5)), (31.5, 32.1, P(603, 2020, 1420, 22, 3)), (33.0, 33.7, P(603, 1700, 1420, 22, -6)),
    (35.15, 35.85, (lambda t: pd(.5, .3), 1.46, 20, -8)), (36.7, 37.4, (lambda t: pd(.5, .61), 1.34, 24, 7)), (38.4, 39.2, P(603, 1250, 1420, 22, -6)), (40.0, 40.7, P(603, 1150, 1450, 22, 5)), (40.75, 41.15, P(603, 2080, 1420, 22, 6)),
    (41.4, 42.0, P(603, 1900, 1420, 24, -5)), (43.4, 44.1, P(603, 1130, 1380, 20, 3)), (46.9, 47.5, P(603, 1880, 1400, 22, -7)), (49.0, 50.2, P(603, 1350, 1800, 22, 5)), (51.6, 53.6, P(603, 1300, 1400, 20, -5)),
    (53.9, 55.0, V(.4, .15, .5, 3.9, 32, -14)), (55.0, 57.6, V(PXC[0], .0, .75, 2.1, 24, -3)), (57.8, 61.4, V(PXC[0], .0, .75, 1.85, 14, 0))]
def camera(t):
    T0 = w0 = ti = ya = None
    for a, b, (tg, ww, tl, yw) in CAM:
        if t < a: break
        k = ease(t, a, b); ww = ww * (1 - .012 * cl(t - b, 0, 4)); yw = yw + 1.1 * cl(t - b, 0, 4) * (1 if yw <= 0 else -1)
        if T0 is None: T0, w0, ti, ya = tg(t), ww, tl, yw
        else: T0 = T0.lerp(tg(t), k); w0 = math.exp(mix(math.log(w0), math.log(ww), k)); ti = mix(ti, tl, k); ya = mix(ya, yw, k)
    d = w0 * 50 / 36; a, b = math.radians(ti + .35 * math.sin(t * .9)), math.radians(ya + .4 * math.sin(t * .7 + 1))
    R = Matrix.Rotation(b, 4, "Z") @ Matrix.Rotation(a, 4, "X"); cam.matrix_world = Matrix.Translation(T0) @ R @ Matrix.Translation((0, 0, d)); return R, d, w0

for fr in range(F0, F1 + 1, STEP):
    fp = f"{OUT}/{fr:05d}.jpg"
    if os.path.exists(fp): continue
    t = fr / FPS; R, d, w0 = camera(t); cd.dof.focus_distance = d; cd.dof.aperture_fstop = mix(5.5, 2.2, cl((w0 - .9) / 2)) if t < 53.9 else 3.2
    # tea
    for o, t0, ox, oy, r in drops:
        k = (t - t0) / .3; o.hide_render = not 0 <= k < 1; o.scale = (r, r, r * (1 + .4 * k)); o.location = (tx + ox, ty + oy, .14 + 2.4 * (1 - k * k))
    teaR.node.outputs[0].default_value = -1 if t < 3.75 else mix(.02, .2, out(t, 3.75, 4.15)) + .15 * out(t, 4.15, 4.5) + .2 * out(t, 4.4, 5.8); teaWet.node.outputs[0].default_value = 1 - .8 * ease(t, 6, 9)
    for o, an, sp_, r, t0 in SPL:
        k = (t - t0) / .4; o.hide_render = not 0 <= k < 1; o.scale = (r,) * 3; o.location = (tx + math.cos(an) * sp_ * k, ty + math.sin(an) * sp_ * k, .15 + 1.5 * k * (1 - k) * sp_)
    # fire
    th = T(t); T9.node.outputs[0].default_value = th; on = cl((t - BURN0) / .25) * (1 - ease(t, BURN1 - .1, BURN1 + .55)); glow.node.outputs[0].default_value = on; ft.node.outputs[0].default_value = t
    if BURN0 - .1 < t < BURN1 + .8:
        nv = []
        for (x, y, z), (u, v) in zip(BASE9, UV9):
            q = th - .28 * v - .1 - u; c = math.exp(-max(0, q) / .16) * on * cl(u * 3); wob = noise.noise((u * 3, v * 3, t * 2)) * .05 * on * cl(u * 3)
            nv.append((x - .16 * c * u, y, z + .27 * c + max(0, wob)))
        put(page9, nv)
    for o, v, h, ph in FL:
        x = burn_x(v, t) - .06 + .05 * math.sin(ph * 3 + t * 5); live = on * (1 if .03 < x < .99 else 0); o.hide_render = live < .02
        if live >= .02:
            hh = h * (.75 + .35 * math.sin(t * 9 + ph)) * (.4 + .6 * on); o["power"] = float(on)
            o.matrix_world = Matrix.Translation((.012 + x * PW, (v - .5) * PH, .19)) @ R @ Matrix.Diagonal((hh * .62, hh, 1, 1))
    for o, t0, v, life, r, ph in EM:
        k = (t - t0) / life; o.hide_render = not 0 <= k < 1
        if 0 <= k < 1: o.scale = (r * (1 - k * .7),) * 3; o.location = (.05 + cl(burn_x(v, t0), .05, 1) * PW + .16 * math.sin(ph + k * 5), (v - .5) * PH + .1 * math.cos(ph + k * 4) + .35 * k, .25 + 1.5 * k)
    fire.location = (.1 + burn_x(.5, t) * PW, 0, .55); fire.data.energy = 26 * on * (1 + .3 * math.sin(t * 31) * math.sin(t * 17))
    # phone, paper, and clearing the table at the end
    fire.hide_render = on < .02; phone.matrix_world = phone_pose(t); vis = t >= 9.1
    for o in phone.children: o.hide_render = not vis
    if vis: si.filepath = f"{SCR}/{min(max(fr, 264), int(END3D * FPS)):05d}.jpg"; si.reload()
    k = out(t, 35.5, 36.3); q = ease(t, 38.35, 39.05); pdf.hide_render = not 35.5 <= t < 39.05
    if not pdf.hide_render:
        put(pdf, [((u - .5) * AW, (v - .5) * AH, .16 * (1 - k) * math.sin(v * 5 + t * 9) + .012 * math.sin(v * 4 + u * 2 + t * 2.2)) for u, v in PB])
        pdf.matrix_world = Matrix.Translation(Vector((PXC[0], PXC[1] - .1, .26)).lerp(PDFC, k) + Vector((-3.2 * q, 1.6 * q, .8 * q))) @ Matrix.Rotation(.7 * q, 4, "Z") @ Matrix.Rotation(mix(-.9, 0, k), 4, "X") @ Matrix.Rotation(-.8 * q, 4, "Y") @ Matrix.Scale(mix(.42, 1, k), 4)
    a, b, c = ease(t, 54.35, 55.3), ease(t, 55.35, 56.5), ease(t, 56.7, 57.7)
    mug.location = (-1.0 - 4.5 * a, 1.72 + .8 * a, 0); mug.rotation_euler = (0, 0, 2.5 - 1.2 * a)
    book.location = (-5.5 * b, -2.2 * b, 0); book.rotation_euler = (0, 0, .75 * b)
    pen.location = (1.86 + 4 * c, -.1 - .5 * c, .042); pen.rotation_euler = (math.radians(90), 9 * c, math.radians(-14))
    sc.frame_set(fr); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
