"""Shared kit for the 3D story videos. 1 unit = 10 cm. Import after bpy starts; it empties the file and sets up Eevee, then gives you
materials (M), meshes, the phone with a live screen, lights, and a camera driven by timed poses. See blender_january_scene.py."""
import bpy, math, os, sys
from mathutils import Matrix, Vector
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def ease(t, a, b): x = cl((t - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10)
def out(t, a, b): return 1 - (1 - cl((t - a) / (b - a))) ** 3
mix = lambda a, b, k: a + (b - a) * k
def begin(samples=24, percent=100, world=((.95, .86, .74, 1), .5)):
    bpy.ops.wm.read_factory_settings(use_empty=True); global sc; sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = samples; sc.render.resolution_x = sc.render.resolution_y = 1080; sc.render.resolution_percentage = percent
    sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95; sc.render.use_persistent_data = True
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs; b[0].default_value, b[1].default_value = world; return sc
def img(p): return bpy.data.images.load(os.path.abspath(p))
class M:
    """A Principled material. n() adds a node, math() a maths node; sockets can be passed as inputs."""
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
    def link(s, a, b): s.t.links.new(a, b); return s
    def mixc(s, f, a, b):
        x = s.t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"
        for k, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[k])
            else: x.inputs[k].default_value = v
        return x.outputs[2]
    def picture(s, path, bump=0, coord="UV", scale=None, ext="REPEAT", glow=0):
        c = s.n("TexCoord").outputs[coord]
        if scale: c = s.n("Mapping", {"Vector": c, "Scale": scale}).outputs[0]
        i = s.n("TexImage", {"Vector": c}, image=img(path), extension=ext).outputs[0]; s.link(i, s.p.inputs["Base Color"])
        if bump: s.link(s.n("Bump", {"Height": i, "Strength": bump, "Distance": .01}).outputs[0], s.p.inputs["Normal"])
        if glow: s.link(i, s.p.inputs["Emission Color"]); s.p.inputs["Emission Strength"].default_value = glow
        return s
def obj(name, vs, fs, mat, uvs=None, smooth=True, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    for x in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(x.m if isinstance(x, M) else x)
    if uvs:
        l = me.uv_layers.new()
        for lp in me.loops: l.data[lp.index].uv = uvs[lp.vertex_index]
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent; return o
def grid(nx, ny, f):
    vs, uv, fs = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1): u, v = i / nx, j / ny; vs.append(f(u, v)); uv.append((u, v))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    return vs, fs, uv
def put(o, vs): o.data.vertices.foreach_set("co", [c for v in vs for c in v]); o.data.update()
def lathe(name, prof, mat, n=64, parent=None):
    vs = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in prof for k in range(n)]
    return obj(name, vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)], mat, parent=parent)
def rrect(W, H, r, n=14):
    p = []
    for cx, cy, a0 in ((W/2-r, H/2-r, 0), (-W/2+r, H/2-r, 90), (-W/2+r, -H/2+r, 180), (W/2-r, -H/2+r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return p
def box(name, size, at, mat, bevel=.02, parent=None, seg=4):
    x, y, z = (v / 2 for v in size); vs = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    o = obj(name, vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], mat, parent=parent); o.location = at
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg
    return o
def flat(name, w, h, mat, parent=None, at=(0, 0, 0)):
    o = obj(name, [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], mat, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False, parent=parent); o.location = at; return o
def empty(name): o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); return o
def show(o, on):
    o.hide_render = not on
    for c in o.children: show(c, on)
def area(loc, e, c, size, to=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.color = c; l.size = size; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
class Phone:
    """An iPhone-sized slab lying on its back; screen(frame) swaps in the recorded picture."""
    W, H, D = .755, 1.636, .082; SW = W * .945; SH = SW * 2622 / 1206
    def __init__(s, folder, first, last):
        s.dir, s.first, s.last, s.o = folder, first, last, empty("phone"); W, H, D, SW, SH = s.W, s.H, s.D, s.SW, s.SH
        alu = M("alu", Base_Color=(.09, .095, .1, 1), Metallic=.95, Roughness=.27); glass = M("bz", Base_Color=(.003, .003, .004, 1), Roughness=.08)
        prof = [(-.012, 0), (-.003, .006), (0, .016), (0, D - .016), (-.003, D - .006), (-.01, D)]; rings = [rrect(W + 2 * a, H + 2 * a, .118 + a) for a, _ in prof]; n = len(rings[0])
        vs = [(x, y, z) for r, (_, z) in zip(rings, prof) for x, y in r]; fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
        obj("body", vs, fs + [tuple(range(n - 1, -1, -1))], alu, parent=s.o); obj("bezel", [(x, y, D) for x, y in rings[-1]], [tuple(range(n))], glass, smooth=False, parent=s.o)
        m = M("screen"); s.im = img(f"{folder}/{first:05d}.jpg"); t = m.n("TexImage", {"Vector": m.n("UVMap").outputs[0]}, image=s.im, interpolation="Cubic", extension="EXTEND"); e = m.n("Emission", {"Color": t.outputs[0]}); m.link(e.outputs[0], m.t.nodes["Material Output"].inputs[0])
        r = rrect(SW, SH, .098); obj("glass", [(x, y, D + .0008) for x, y in r], [tuple(range(n))], m, [(x / SW + .5, y / SH + .5) for x, y in r], smooth=False, parent=s.o)
    def screen(s, fr): s.im.filepath = f"{s.dir}/{min(max(fr, s.first), s.last):05d}.jpg"; s.im.reload()
    def point(s, x, y): return Vector(((x / 1206 - .5) * s.SW, (.5 - y / 2622) * s.SH, s.D))
class Rig:
    """Camera poses: (move starts, move ends, (target(t), width of view, tilt from vertical, yaw))."""
    def __init__(s, poses):
        s.poses = poses; cd = bpy.data.cameras.new("cam"); s.cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(s.cam); sc.camera = s.cam; s.cd = cd
        cd.lens = 50; cd.clip_start = .02; cd.shift_y = -.1; cd.dof.use_dof = True
    def at(s, t, shake=0, near=5.5, far=2.2):
        T0 = None
        for a, b, (tg, ww, tl, yw) in s.poses:
            if t < a: break
            k = ease(t, a, b); ww = ww * (1 - .012 * cl(t - b, 0, 4)); yw = yw + 1.1 * cl(t - b, 0, 4) * (1 if yw <= 0 else -1)
            if T0 is None: T0, w0, ti, ya = tg(t), ww, tl, yw
            else: T0 = T0.lerp(tg(t), k); w0 = math.exp(mix(math.log(w0), math.log(ww), k)); ti = mix(ti, tl, k); ya = mix(ya, yw, k)
        d = w0 * 50 / 36; a, b = math.radians(ti + .35 * math.sin(t * .9)), math.radians(ya + .4 * math.sin(t * .7 + 1)); T0 = T0 + Vector((shake * math.sin(t * 90), 0, shake * math.cos(t * 77)))
        R = Matrix.Rotation(b, 4, "Z") @ Matrix.Rotation(a, 4, "X"); s.cam.matrix_world = Matrix.Translation(T0) @ R @ Matrix.Translation((0, 0, d))
        s.cd.dof.focus_distance = d; s.cd.dof.aperture_fstop = mix(near, far, cl((w0 - .9) / 2)); return R, d, w0
