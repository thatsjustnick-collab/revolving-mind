"""The photo studio: a Blender (bpy) toolkit for staging small 3D scenes for social posts.

A scene file is content/social/scenes/<slug>.py with WORLD = "<backdrop>" and one function per slide, s1(t), s2(t)...
t is seconds since the scene started (None means the finished pose, used for stills). Units: the frame is about 6 wide,
the floor is z=0, the camera looks from the front (-y). Keep objects under about z=3.9 so the headline has clear wall.
"""
import math, random
from pathlib import Path
import bpy
from mathutils import Vector, Euler

HERE = Path(__file__).resolve().parent
WORLDS = {"pistachio": "#A9BF7C", "lilac": "#B7A4E6", "orchid": "#DE9DC0", "plum": "#431733", "stone": "#CDBFA9", "mint": "#8CC7B0"}
CREAM, INK, ORANGE, WHITE, GREY = "#F2E8D8", "#191614", "#F4631E", "#FBF7F0", "#A79F94"
pi = math.pi; rad = math.radians
_m, _f = {}, {}

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

def mat(color=CREAM, rough=.45, metal=0, coat=0, glass=0, glow=0, grain=0):
    k = (color, rough, metal, coat, glass, glow, grain)
    if k in _m: return _m[k]
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = lin(color); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal
    I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .08; I["Transmission Weight"].default_value = glass; I["IOR"].default_value = 1.45
    if glow: I["Emission Color"].default_value = lin(color); I["Emission Strength"].default_value = glow
    if grain:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 60; n.inputs["Detail"].default_value = 4
        u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = grain; u.inputs["Distance"].default_value = .02
        nt.links.new(n.outputs[0], u.inputs["Height"]); nt.links.new(u.outputs[0], I["Normal"])
    _m[k] = m; return m

chrome = lambda: mat("#E9E6E1", .12, 1)
gloss = lambda c=ORANGE: mat(c, .28, 0, .6)
matte = lambda c=CREAM: mat(c, .7)
paper = lambda c=WHITE: mat(c, .85, grain=.12)
def glass(c="#FFFFFF"):
    """Clear glass that lets light through to the floor instead of casting a black shadow."""
    k = ("glass", c)
    if k in _m: return _m[k]
    m = mat(c, .02, glass=1).copy(); nt = m.node_tree; out = nt.nodes["Material Output"]; b = nt.nodes["Principled BSDF"]
    lp, tr, mx, a = (nt.nodes.new(x) for x in ("ShaderNodeLightPath", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeMath")); a.operation = "MAXIMUM"; tr.inputs[0].default_value = (.93, .93, .93, 1)
    nt.links.new(lp.outputs["Is Shadow Ray"], a.inputs[0]); nt.links.new(lp.outputs["Is Diffuse Ray"], a.inputs[1]); nt.links.new(a.outputs[0], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    _m[k] = m; return m

def add(o, m=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False, parent=None):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = [rad(r) for r in rot]
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type == "MESH":
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def group(loc=(0, 0, 0), rot=(0, 0, 0), scale=1, parent=None):
    o = bpy.data.objects.new("g", None); add(o, None, loc, rot, parent=parent); o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; return o

def mesh(v, f, m, **k): d = bpy.data.meshes.new("x"); d.from_pydata(v, [], f); d.update(); return add(bpy.data.objects.new("x", d), m, **k)

def bevel(o, r, seg=5):
    b = o.modifiers.new("b", "BEVEL"); b.width = r; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = rad(35)
    for p in o.data.polygons: p.use_smooth = True
    return o

def box(size, m, loc=(0, 0, 0), rot=(0, 0, 0), r=.05, parent=None):
    """Rounded box centred on loc."""
    x, y, z = (s / 2 for s in size)
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, loc=loc, rot=rot, parent=parent)
    return bevel(o, min(r, x * .98, y * .98, z * .98)) if r else o

def lathe(profile, m, loc=(0, 0, 0), rot=(0, 0, 0), seg=72, parent=None, smooth=True, sharp=40):
    """Spin [(radius, z), ...] around the z axis. Good for cups, bells, bottles, buttons, plungers."""
    v, f, n = [], [], len(profile)
    for i in range(seg):
        a = 2 * pi * i / seg; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in profile]
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1): f.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    o = mesh(v, f, m, loc=loc, rot=rot, parent=parent)
    w = o.modifiers.new("w", "WELD"); w.merge_threshold = .0005
    for p in o.data.polygons: p.use_smooth = smooth
    if smooth: o.data.set_sharp_from_angle(angle=rad(sharp))
    return o

def cyl(r, h, m, loc=(0, 0, 0), rot=(0, 0, 0), b=.03, parent=None):
    """Cylinder standing on loc, with a rounded edge."""
    b = min(b, r * .9, h * .45); arc = [(r - b + b * math.sin(a * pi / 12), b - b * math.cos(a * pi / 12)) for a in range(7)]
    return lathe([(0, 0)] + arc + [(x, h - z) for x, z in reversed(arc)] + [(0, h)], m, loc, rot, parent=parent)

def ball(r, m, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), parent=None, seg=48):
    o = lathe([(r * math.sin(a * pi / 24), -r * math.cos(a * pi / 24)) for a in range(25)], m, loc, rot, seg=seg, parent=parent, sharp=180); o.scale = scale; return o

def tube(pts, r, m, closed=False, smooth=True, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """A bent rod, wire, cord or pipe through the points."""
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.resolution_u = 14; c.use_fill_caps = True
    s = c.splines.new("BEZIER" if smooth else "POLY"); P = s.bezier_points if smooth else s.points; P.add(len(pts) - 1)
    for p, q in zip(P, pts):
        if smooth: p.co = q; p.handle_left_type = p.handle_right_type = "AUTO"
        else: p.co = (*q, 1)
    s.use_cyclic_u = closed
    return add(bpy.data.objects.new("c", c), m, loc, rot, parent=parent)

def words(text, size, m, loc=(0, 0, 0), rot=(90, 0, 0), font="sora600", depth=.004, align="CENTER", parent=None, gap=.95, round_=0):
    """Lettering. rot (90,0,0) faces the camera. font 'hand' is handwriting. depth makes chunky 3D letters."""
    if font not in _f: _f[font] = bpy.data.fonts.load(str(HERE / f"fonts/{font}.ttf"))
    c = bpy.data.curves.new("t", "FONT"); c.body = text; c.font = _f[font]; c.size = size; c.extrude = depth; c.align_x = align; c.align_y = "CENTER"; c.space_line = gap
    c.bevel_depth = round_; c.offset = -round_; c.bevel_resolution = 3
    if font == "sora600": c.space_character = .97
    return add(bpy.data.objects.new("t", c), m, loc, rot, parent=parent)

def note(text, loc, rot=(0, 0, 0), s=.7, color=CREAM, curl=.12, size=None, parent=None):
    """A sticky note facing the camera, stuck at the top and curling at the bottom."""
    n = 8; v = []; f = []
    for i in range(n + 1):
        for j in (0, 1): z = .5 - i / n; v.append(((j - .5) * s, -curl * s * (i / n) ** 2.4, z * s))
    for i in range(n): f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    g = group(loc, rot, parent=parent); o = mesh(v, f, paper(color), parent=g, smooth=True)
    k = o.modifiers.new("s", "SOLIDIFY"); k.thickness = .008
    if text:
        w = words(text, size or s * .3, mat(INK, .8), (0, -.012 - curl * s * (.2 if '\n' not in text else .42), .06 * s), (90, 0, 0), "hand", .001, parent=g, gap=.8); w.visible_shadow = False
    return g

def tubepack(m, cap, loc, rot=(0, 0, 0), scale=1, parent=None):
    """A squeezy tube (toothpaste, glue) lying along x."""
    g = group(loc, rot, scale, parent); n, k, L = 24, 14, 1.7; v = []
    for i in range(k + 1):
        u = i / k; ry = .3 + .1 * u; rz = .3 * (1 - u ** 1.6) + .012
        v += [(u * L, ry * math.cos(2 * pi * j / n), rz * math.sin(2 * pi * j / n) - .3 + rz) for j in range(n)]
    mesh(v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k) for j in range(n)] + [tuple(range(n))], m, smooth=True, parent=g)
    box((.12, .84, .05), m, (L, 0, -.28), r=.01, parent=g); cyl(.17, .3, cap, (-.3, 0, 0), (0, 90, 0), parent=g); return g

def handset(m, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, parent=None, lod=1):
    """A telephone handset lying along x, about 2.4 long."""
    g = group(loc, rot, scale, parent)
    tube([(-.95, 0, .02), (-.7, 0, .3), (0, 0, .42), (.7, 0, .3), (.95, 0, .02)], .17, m, parent=g)
    for x in (-1, 1): lathe([(0, -.3), (.3, -.3), (.37, -.26), (.38, -.12), (.3, .06), (.16, .16), (0, .18)], m, (x * .98, 0, 0), (0, x * 10, 0), seg=48 if lod else 20, parent=g)
    return g

def step(t, n, at=0, every=.13):
    """How many of n things have landed by second t. All of them when t is None."""
    return n if t is None else max(0, min(n, int((t - at) / every) + 1 if t >= at else 0))

def place(text, loc, w=1.5, h=.5, size=.2, color=CREAM, ink=INK, rot=(0, 0, 0), parent=None):
    """A small folded place card standing on the floor."""
    g = group(loc, rot, parent=parent); a = 14
    for s in (-1, 1): box((w, .025, h), paper(color), (0, s * h * .5 * math.sin(rad(a)), h / 2 * math.cos(rad(a))), (s * a, 0, 0), .008, g)
    words(text, size, mat(ink, .7), (0, -h * .5 * math.sin(rad(a)) - .018, h / 2 * math.cos(rad(a))), (90 - a, 0, 0), parent=g, gap=.9); return g

ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
def pop(t, at, d=.3):
    """0 to 1 with a small overshoot, starting at second `at`. Finished pose when t is None."""
    if t is None: return 1
    x = max(0, min(1, (t - at) / d)); return 0.0001 if x == 0 else 1 + 1.9 * (x - 1) ** 3 + .9 * (x - 1) ** 2
def drop(t, at, h=1.1, d=.3):
    """Height still to fall, for things that land at second `at`+d, with one little bounce."""
    if t is None: return 0
    x = (t - at) / d
    if x < 0: return 99
    return h * (1 - x * x) if x < 1 else .05 * h * max(0, 1 - ((x - 1.35) / .35) ** 2) if x < 1.7 else 0

def studio(world, w=6, look=2.6, elev=9, side=0, dist=22, light="day", lens_blur=0):
    """Backdrop, lights and camera. w is the frame width at the subject, look the height at the centre of the frame."""
    S = bpy.context.scene; c = WORLDS.get(world, world)
    back, R, n = 7, 3.5, 24; prof = [(-40, 0), (back - R, 0)] + [(back - R + R * math.sin(a * pi / 2 / n), R - R * math.cos(a * pi / 2 / n)) for a in range(1, n + 1)] + [(back, 40)]
    v = [(x, y, z) for y, z in prof for x in (-50, 50)]; mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], mat(c, .9), smooth=True)
    def area(loc, to, size, power, col=(1, 1, 1)):
        l = bpy.data.lights.new("l", "AREA"); l.shape = "DISK"; l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new("l", l); S.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
    wd = S.world or bpy.data.worlds.new("w"); S.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]
    if light == "day": area((-9, -9, 13), (0, 0, 1), 2.2, 2350, (1, .96, .9)); area((10, -12, 6), (0, 0, 2), 9, 380); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .5
    if light == "evening": area((-13, -6, 5.5), (0, 0, 1.4), 1.0, 2900, (1, .74, .5)); area((8, -12, 9), (0, 0, 2), 8, 420, (.8, .82, 1)); bg.inputs[0].default_value = (.82, .82, 1, 1); bg.inputs[1].default_value = .4
    if light == "stage": area((-3.5, -8, 14), (0, 0, .8), 1.4, 5200, (1, .95, .88)); area((9, 3, 7), (0, 0, 1.5), 4, 900, (1, .7, .6)); bg.inputs[0].default_value = (1, .9, .95, 1); bg.inputs[1].default_value = .42
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; e, a = rad(elev), rad(side); T = Vector((0, 0, look))
    cam.location = T + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.rotation_euler = (T - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.lens = 36 * dist / w; cam.data.clip_end = 300; return cam

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); _f.clear()

def shoot(path, w, h, samples=32, band=None, draft=False):
    """Take the picture. band=(top, bottom) as fractions renders only that strip of the frame (used for Reel movement)."""
    S = bpy.context.scene; S.render.engine = "CYCLES"; C = S.cycles; C.samples = samples; C.use_denoising = True; C.adaptive_threshold = .03
    C.max_bounces = 5 if draft else 8; C.transmission_bounces = 5 if draft else 8; C.caustics_reflective = C.caustics_refractive = False; C.sample_clamp_indirect = 4
    if draft: C.denoising_prefilter = "NONE" if draft == 2 else "FAST"; C.denoising_quality = "BALANCED"
    S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"; S.view_settings.exposure = 0
    R = S.render; R.resolution_x, R.resolution_y = w, h; R.image_settings.file_format = "PNG"; R.image_settings.compression = 10; R.filepath = str(path)
    if band: R.use_border = R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = 0, 1, 1 - band[1], 1 - band[0]
    bpy.ops.render.render(write_still=True)
