"""AFTERFALL trailer, KILN: every 3D shot as a function that builds a fresh Blender scene and renders it.
Usage: python shots.py <shot|all> [--preview]"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Euler
from kiln_lib import *
from kiln_lib import _nt
import creatures as CR
import timeline

TEX = os.path.join(WORK, 'tex')
PREVIEW = '--preview' in sys.argv
STEP = {}  # per-shot frame step (2 = render on twos)

C = {k: hexc(v) for k, v in dict(
    ink='#141821', black='#0a0708', slate='#25303b', brown='#2d2420', lslate='#394b58', mbrown='#4b3d3a',
    concrete='#5d6164', skin='#bc9685', tan='#95735c', steel='#688794', white='#c1cbc4', red='#a23729',
    red2='#b3261e', amber='#e0a32a', bone='#d8ccb4').items()}
SHOTS = {}


def shot(step=2, samples=4):
    def deco(fn):
        SHOTS[fn.__name__] = (fn, step, samples)
        return fn
    return deco


def start(name, samples):
    n = timeline.frames(name)
    sc = new_scene(n, samples=SHOTS[name][2], preview=PREVIEW)
    return sc, n


def mul(c, k):
    return (c[0] * k, c[1] * k, c[2] * k, 1)


# ============================================================ shared builders
def meteor(name, radius, loc, seed=3, glow=6.0, trail_len=8.0, trail_dir=(1, 0, 0.5), trail_r=None, sparks=0,
           vel=(0, 0, 0), frames=1, spin=0.3):
    """Faceted burning rock + emissive trail cone + optional spark particles (keyframed shards)."""
    root = empty(name, loc)
    rk = rock(name + '_rock', radius, (0, 0, 0), mat_flat(C['brown'], emit=0.05), seed=seed, sub=2, jitter=0.18)
    rk.parent = root
    # hot facets
    hot = mat_emit(hexc('#ff8a2a'), glow, name='hot')
    hot2 = mat_emit(hexc('#c0331d'), glow * 0.6, name='hot2')
    rk.data.materials.append(hot); rk.data.materials.append(hot2)
    rnd = random.Random(seed)
    tdir = Vector(trail_dir).normalized()
    for p in rk.data.polygons:
        lead = -p.normal.dot(tdir)  # faces pointing along travel direction burn hottest
        r = rnd.random()
        if lead > 0.2 or r < 0.25:
            p.material_index = 1 if (lead > 0.45 or r < 0.12) else 2
    key(rk, 'rotation_euler', 1, None, 'LINEAR')
    rk.rotation_euler.x += spin; rk.rotation_euler.z += spin * 0.7
    key(rk, 'rotation_euler', frames, None, 'LINEAR')
    # glow shell (soft corona)
    gs = rock(name + '_corona', radius * 1.55, (0, 0, 0), mat_beam(hexc('#ff7a1a'), 2.2, falloff=False, name='corona'),
              seed=seed + 1, sub=2, jitter=0.05)
    gs.parent = root
    # trail cone along +trail_dir
    L = trail_len; tr_r = trail_r or radius * 1.15
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=9, radius1=tr_r, radius2=tr_r * 0.08, depth=L)
    for v in bm.verts:
        v.co.z += L / 2
    tmat = trail_mat()
    tr = mesh_from_bm(name + '_trail', bm, tmat); tr.parent = root
    tr.rotation_euler = tdir.to_track_quat('Z', 'Y').to_euler()
    tr2 = mesh_from_bm(name + '_trail2', _cone_bm(tr_r * 0.6, L * 0.6), tmat); tr2.parent = root
    tr2.rotation_euler = tr.rotation_euler
    if sparks:
        smat = mat_emit(hexc('#ffa040'), 8.0, name='spark')
        smat2 = mat_emit(hexc('#d8401e'), 5.0, name='spark2')
        v = Vector(vel)
        for i in range(sparks):
            b = rnd.uniform(-45, frames)
            life = rnd.uniform(30, 75)
            d = (tdir * rnd.uniform(1.0, 3.0) + Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(-.5, .5)))) / 30.0
            p0 = Vector(loc) + v * (b - 1) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * radius * 0.6
            sz = radius * rnd.uniform(0.05, 0.13)
            sp = cone(f'{name}_sp{i}', sz, 0, sz * 2.2, 3, smat if rnd.random() < 0.6 else smat2,
                      rot=(rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6)))
            fa, fb = max(1, b), min(frames, b + life)
            if fb <= fa:
                sp.hide_render = True; continue
            for f in (fa, fb):
                sp.location = p0 + d * (f - b)
                sc_ = max(0.0, 1 - (f - b) / life)
                sp.scale = (sc_, sc_, sc_)
                key(sp, 'location', f, None, 'LINEAR'); key(sp, 'scale', f, None, 'LINEAR')
            if b > 1:
                sp.scale = (0, 0, 0); key(sp, 'scale', b - 1, None, 'CONSTANT')
    if any(vel):
        key(root, 'location', 1, Vector(loc), 'LINEAR')
        key(root, 'location', frames, Vector(loc) + Vector(vel) * (frames - 1), 'LINEAR')
    return root


def _cone_bm(r, L):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=7, radius1=r, radius2=r * 0.05, depth=L)
    for v in bm.verts: v.co.z += L / 2
    return bm


def trail_mat():
    m = bpy.data.materials.new('trail'); nt, out = _nt(m)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = hexc('#ffc060')
    cr.elements[1].position = 1.0; cr.elements[1].color = (0, 0, 0, 1)
    e2 = cr.elements.new(0.12); e2.color = hexc('#ff7020')
    e3 = cr.elements.new(0.45); e3.color = mul(hexc('#a02818'), 0.6)
    nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.5
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    sm = nt.nodes.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = 3.0
    nt.links.new(inv.outputs[0], sm.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(ramp.outputs[0], em.inputs[0]); nt.links.new(sm.outputs[0], em.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])
    return m


def city_block(rnd, x0, x1, y0, y1, side, hmin, hmax, mats, win_lit, win_dark, lit_p=0.12, face_x=None):
    """Row of box buildings along Y; windows on the street-facing facade (x = face_x)."""
    y = y0
    bm_l = bmesh.new(); bm_d = bmesh.new()
    while y < y1:
        w = rnd.uniform(6, 13); d = rnd.uniform(8, 14); h = rnd.uniform(hmin, hmax)
        cx = (x0 + side * d / 2)
        b = box('bld', (d, w - 0.4, h), (cx, y + w / 2, 0), rnd.choice(mats), origin='bottom')
        fx = x0 - side * 0.02
        # windows
        nfl = int(h / 3.2); ncol = max(1, int(w / 2.4))
        for fl in range(1, nfl):
            for c in range(ncol):
                wy = y + 0.9 + c * (w - 1.4) / ncol; wz = fl * 3.2
                tgt = bm_l if rnd.random() < lit_p else bm_d
                vs = [tgt.verts.new((fx, wy + a, wz + b_)) for a, b_ in ((0, 0), (0.8, 0), (0.8, 1.2), (0, 1.2))]
                tgt.faces.new(vs)
        y += w
    mesh_from_bm('win_lit', bm_l, win_lit); mesh_from_bm('win_dark', bm_d, win_dark)


def street_set(seed=5, meteor_loc=(60, 700, 260), meteor_r=30):
    rnd = random.Random(seed)
    world_gradient(hexc('#c0391f'), hexc('#2a0e10'), horizon=-0.02, strength=0.9)
    set_ambient([0.55, 0.2, 0.17])
    sun = light('SUN', 'meteor_sun', (0, 0, 50), 2.6, hexc('#ff6a3a'), 0.0)
    sun.rotation_euler = Vector((-0.55, -0.6, -0.45)).to_track_quat('-Z', 'Y').to_euler()
    for i, y in enumerate((45, 90, 150, 220)):
        fog_plane(f'haze{i}', 80, 90, (0, y, 40), hexc('#8a2a1c'), 0.22)
    ground = plane('ground', 400, 600, (0, 250, 0), mat=mat_flat(hexc('#1c1a1e')))
    box('kerbL', (3, 600, 0.18), (-7.5, 250, 0.09), mat_flat(hexc('#2b2a2e')))
    box('kerbR', (3, 600, 0.18), (7.5, 250, 0.09), mat_flat(hexc('#2b2a2e')))
    mats = [mat_flat(hexc(h)) for h in ('#2b3440', '#30282a', '#3a4552', '#352c2a', '#262d36')]
    wl = mat_emit(hexc('#d89a4a'), 1.3, name='winlit'); wd = mat_flat(hexc('#121419'))
    city_block(rnd, -9, -9, -10, 260, -1, 10, 46, mats, wl, wd)
    city_block(rnd, 9, 9, -10, 260, 1, 10, 46, mats, wl, wd)
    # abandoned cars
    cm = mat_flat(hexc('#3a3f46')); gm = mat_flat(hexc('#101216'))
    for i, (x, y, r) in enumerate(((-4.5, 14, 0.2), (3.8, 30, -0.4), (-2, 48, 1.3), (4.5, 70, 0.1))):
        c = box(f'car{i}', (1.8, 4.2, 0.8), (x, y, 0.55), cm, rot=(0, 0, r))
        k = box(f'cab{i}', (1.6, 2.2, 0.6), (0, -0.2, 0.65), gm); k.parent = c
    # meteor in sky
    met = meteor('sky_meteor', meteor_r, meteor_loc, glow=9, trail_len=meteor_r * 9, trail_dir=(0.5, 0.6, 0.62),
                 trail_r=meteor_r * 1.2)
    return met


def lowpoly_ground(name, size, n, mat, seed=0, amp=0.15, center=(0, 0, 0), crater=None):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    for v in bm.verts:
        v.co.x += rnd.uniform(-0.3, 0.3) * size / n; v.co.y += rnd.uniform(-0.3, 0.3) * size / n
        z = rnd.uniform(-amp, amp)
        if crater:
            R, D = crater
            r = math.hypot(v.co.x, v.co.y)
            z += -D * math.exp(-(r / R) ** 2 * 1.5) + D * 0.35 * math.exp(-((r - R * 1.1) / (R * 0.35)) ** 2)
        v.co.z = z
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    ob = mesh_from_bm(name, bm, mat); ob.location = center
    return ob


def fog_plane(name, w, h, loc, col, alpha, rot=(math.radians(90), 0, 0)):
    return plane(name, w, h, loc, rot, mat_emit(col, 1.0, alpha=alpha, name='fog'))


def glow_sprite(name, r, loc, col, strength):
    return rock(name, r, loc, mat_beam(col, strength, falloff=False, name='halo'), sub=2, jitter=0.0)


# ============================================================ shots
@shot(step=3)
def s02_space():
    sc, n = start('s02_space', 10)
    set_world(hexc('#030306'), 1.0)
    set_ambient([0.025, 0.03, 0.05])
    stars = scatter_tris('stars', 900, ((-420, 420), (380, 420), (-240, 240)), 0.55,
                         mat_emit(hexc('#c8d0da'), 2.2, name='star'), seed=2)
    # Earth (faceted)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=6.0)
    earth = mesh_from_bm('earth', bm, mat_flat(hexc('#1c3d63')))
    for c in ('#46603a', '#6b5b3e', '#c9d1d6', '#244f7a'):
        earth.data.materials.append(mat_flat(hexc(c)))
    for p in earth.data.polygons:
        x, y, z = p.center
        nval = math.sin(x * 0.9 + 1.3) * math.cos(y * 0.7) + math.sin(z * 1.1 + x * 0.4)
        if nval > 0.2: p.material_index = 1 if (z > -2) else 2
        elif math.sin(x * 2.1 + z * 1.7 + y) > 0.85: p.material_index = 3
        elif nval < -1.1: p.material_index = 4
    earth.location = (-7, 75, -3); earth.rotation_euler = (0.4, 0.2, 0)
    key(earth, 'rotation_euler', 1, None, 'LINEAR'); earth.rotation_euler.z += 0.12; key(earth, 'rotation_euler', n, None, 'LINEAR')
    atm = rock('atmo', 6.35, earth.location, mat_beam(hexc('#5b9bd5'), 0.45, falloff=False, name='atmo'), sub=3, jitter=0)
    sun = light('SUN', 'sun', (0, 0, 0), 3.5, hexc('#c6d4e4'), 0.0)
    sun.rotation_euler = Vector((1, 0.35, -0.2)).to_track_quat('-Z', 'Y').to_euler()
    # meteor heading for Earth
    v = (Vector((-7, 75, -3)) - Vector((9, 30, 4.5))).normalized() * 0.075
    met = meteor('meteor', 1.0, (9, 30, 4.5), glow=7, trail_len=13, trail_dir=-v, sparks=110, vel=v, frames=n)
    ml = light('POINT', 'met_light', (0, 0, 0), 9000, hexc('#ff7a2a'), 0.5); ml.parent = met
    cam, tgt = camera(lens=38)
    cam_move(cam, tgt, 1, n, (1.5, -3.0, 1.0), (2.6, 7.5, 1.9), (-1, 60, -0.5), (-1.5, 62, -1.0))
    return sc


def crt_texture():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    os.makedirs(TEX, exist_ok=True)
    W, H = 640, 480
    im = Image.new('RGB', (W, H), (18, 30, 34)); d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(os.path.join(HERE, 'fonts/BebasNeue-Regular.ttf'), 92)
    fs = ImageFont.truetype(os.path.join(HERE, 'fonts/BebasNeue-Regular.ttf'), 38)
    d.rectangle([0, 0, W, 64], fill=(162, 55, 41))
    d.text((24, 10), 'EMERGENCY BROADCAST', font=fs, fill=(230, 220, 198))
    d.text((W - 100, 10), 'LIVE', font=fs, fill=(230, 220, 198))
    # meteor glyph
    d.ellipse([430, 120, 520, 210], fill=(224, 163, 42))
    d.polygon([(500, 130), (620, 70), (632, 92), (515, 190)], fill=(179, 38, 30))
    d.text((40, 120), 'IMPACT IN', font=fb, fill=(230, 220, 198))
    d.text((40, 215), '6 HOURS', font=ImageFont.truetype(os.path.join(HERE, 'fonts/BebasNeue-Regular.ttf'), 150), fill=(224, 163, 42))
    d.rectangle([0, 400, W, 480], fill=(20, 24, 33))
    d.text((24, 420), 'SEEK SHELTER  /  STAY INDOORS  /  SEEK SHELTER', font=fs, fill=(193, 203, 196))
    for y in range(0, H, 4):
        d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1)
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(os.path.join(TEX, 'crt.png'))


@shot(step=3)
def s03_crt():
    sc, n = start('s03_crt', 10)
    crt_texture()
    set_world(hexc('#06070a'), 1.0)
    wall = plane('wall', 14, 7, (0, 3.0, 3.5), (math.radians(90), 0, 0), mat_flat(hexc('#2a3038')))
    floor = plane('floor', 14, 10, (0, -2, 0), mat=mat_flat(hexc('#1f1b1a')))
    # sideboard
    box('table', (2.6, 0.9, 0.85), (0.4, 1.9, 0), mat_flat(hexc('#3b2c24')), origin='bottom')
    # CRT body: tapered box
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        back = v.co.y > 0
        v.co = Vector((v.co.x * (0.62 if back else 0.95), v.co.y * 0.85, v.co.z * (0.55 if back else 0.78) + 0.39))
    tv = mesh_from_bm('tv', bm, mat_flat(hexc('#2d2a28'))); tv.location = (0.4, 1.8, 0.85)
    bez = box('bezel', (0.86, 0.05, 0.66), (0.4, 1.37, 1.24), mat_flat(hexc('#161414')))
    scr = plane('screen', 0.74, 0.555, (0.4, 1.34, 1.24), (math.radians(90), 0, 0),
                mat_image_emit(os.path.join(TEX, 'crt.png'), 1.6))
    # flicker
    m = scr.data.materials[0]
    for f in range(1, n + 1, 3):
        key_node(m, m['emit'], 1, f, 1.6 + (0.25 if random.Random(f).random() < 0.2 else 0) - (0.4 if f in (34, 35, 70) else 0), 'CONSTANT')
    box('knob', (0.04, 0.04, 0.04), (0.82, 1.38, 1.05), mat_flat(hexc('#504840')))
    # rabbit ears
    for s in (-1, 1):
        cone(f'ant{s}', 0.008, 0.004, 0.7, 4, mat_flat(hexc('#4a4744')), (0.4 + s * 0.05, 1.9, 1.62), (0, math.radians(25 * s), 0), top_origin=False)
    box('lamp_base', (0.14, 0.14, 0.03), (-0.6, 1.9, 0.85), mat_flat(hexc('#1d1c1c')), origin='bottom')
    # screen light + its cone
    L = light('AREA', 'screen_light', (0.4, 1.25, 1.24), 60, hexc('#bfe2e6'), 0.7, rot=(math.radians(90), 0, 0))
    L.data.shape = 'RECTANGLE'; L.data.size = 0.74; L.data.size_y = 0.55
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=4, radius1=1.9, radius2=0.45, depth=3.2)
    for v in bm.verts: v.co.z -= 1.6
    bm.free()
    # silhouetted watcher, foreground left
    skin = mat_flat(hexc('#3b302c')); dark = mat_flat(hexc('#141418'))
    P = person('watcher', dark, 1.8, skin_mat=skin, hair_mat=mat_flat(hexc('#0e0d0f')))
    P['root'].location = (-1.25, 0.3, -0.45); P['root'].rotation_euler = (0, 0, math.radians(195))
    pose(P, 1, torso=(8, 0, 0), neck=(-12, 0, 0), uarmL=(10, 0, 8), uarmR=(10, 0, -8))
    pose(P, 70, torso=(8, 0, 0), neck=(-12, 0, 0))
    pose(P, 110, torso=(4, 0, 0), neck=(-2, 0, 0))  # leans back, stunned
    # window with red glow behind? keep one source: just the screen.
    cam, tgt = camera(lens=32)
    cam_move(cam, tgt, 1, n, (-1.3, -1.6, 1.5), (-0.85, -0.7, 1.42), (0.3, 1.5, 1.15), (0.4, 1.5, 1.2))
    return sc


@shot(step=2)
def s05a_street():
    sc, n = start('s05a_street', 10)
    street_set(5)
    skin = mat_flat(hexc('#6a4a3e')); cloth = [mat_flat(hexc(h)) for h in ('#1a1d24', '#2a2226', '#232a33', '#3a2624')]
    rnd = random.Random(11)
    runners = [(-2.2, 6, 4.0), (1.4, 9, 4.6), (3.4, 13, 4.2), (-3.8, 16, 4.8), (0.2, 20, 4.0), (2.4, 26, 5.0), (-1.0, 31, 4.4),
               (4.2, 36, 4.0), (-3.0, 40, 4.5)]
    for i, (x, y, spd) in enumerate(runners):
        P = person(f'r{i}', rnd.choice(cloth), rnd.uniform(1.6, 1.85), female=(i % 3 == 1), skin_mat=skin,
                   hair_mat=mat_flat(hexc('#141010')))
        R = P['root']
        key(R, 'location', 1, Vector((x, y, 0)), 'LINEAR', index=-1)
        key(R, 'location', n, Vector((x + rnd.uniform(-1, 1), y - spd * n / 30, 0)), 'LINEAR')
        run_cycle(P, 1, n, speed=1.5 + rnd.uniform(-.1, .1), phase=rnd.uniform(0, 6), lean=14)
    cam, tgt = camera(lens=26)
    cam_move(cam, tgt, 1, n, (1.0, -6.5, 1.1), (0.7, -5.2, 1.2), (-1.0, 40, 8), (-1.0, 40, 9.5))
    return sc


@shot(step=2)
def s05g_sky():
    sc, n = start('s05g_sky', 10)
    met = street_set(5, meteor_loc=(40, 520, 230), meteor_r=36)
    cam, tgt = camera(lens=22)
    cam_move(cam, tgt, 1, n, (0.5, 10, 1.4), (0.5, 11.5, 1.6), (12, 200, 90), (13, 200, 96))
    return sc


@shot(step=3)
def s05b_roof():
    """v2: medium close-up of the couple. Her eyes closed against him; he stares up at the sky, brows up in fear."""
    sc, n = start('s05b_roof', 10)
    rnd = random.Random(21)
    world_gradient(hexc('#c8401f'), hexc('#2a0e12'), horizon=0.0, strength=1.0)
    set_ambient([0.32, 0.16, 0.16])
    key_l = light('SUN', 'meteor_key', (0, 0, 0), 3.0, hexc('#ff8a52'), 0.0)
    key_l.rotation_euler = Vector((0.45, 0.85, -0.45)).to_track_quat('-Z', 'Y').to_euler()
    for layer, (dist, hmax, col) in enumerate(((60, 30, '#2a1518'), (140, 55, '#4a1d1a'), (280, 90, '#6e2a1e'))):
        m = mat_emit(hexc(col), 1.0, name=f'sky{layer}')
        x = -200
        while x < 200:
            w = rnd.uniform(6, 20); h = rnd.uniform(8, hmax)
            box('b', (w, 10, h), (x, dist, -30), m, origin='bottom'); x += w + rnd.uniform(0, 4)
    box('roof', (30, 20, 1), (0, 4, -0.5), mat_flat(hexc('#2a2a2e')))
    skin = mat_flat(hexc('#bc9685')); skin2 = mat_flat(hexc('#c99a84'))
    coat = mat_flat(hexc('#2a2c36')); dress = mat_flat(hexc('#5a2a2e')); hair = mat_flat(hexc('#1a1210'))
    he = person('he', coat, 1.82, skin_mat=skin, hair_mat=hair)
    she = person('she', dress, 1.6, female=True, skin_mat=skin2, hair_mat=mat_flat(hexc('#2d1a14')))
    he['root'].location = (-0.08, 0.62, 0); he['root'].rotation_euler = (0, 0, math.radians(22))
    she['root'].location = (0.27, 0.36, 0); she['root'].rotation_euler = (0, 0, math.radians(-38))
    pose(he, 1, torso=(2, 0, 0), neck=(4, 8, 0), uarmR=(-75, 0, 52), farmR=(-55, 0, 40), uarmL=(-20, 0, 10))
    pose(she, 1, torso=(6, 0, 0), neck=(10, -24, 4), uarmL=(-70, 0, -40), farmL=(-50, 0, -40), uarmR=(-62, 0, 30), farmR=(-50, 0, 40))
    # one eased action: he slowly lifts his face to the sky
    pose(he, 14, neck=(4, 8, 0)); pose(he, n - 8, neck=(-16, 8, 6))
    expr(he['rig'], 1, eye=1.15, brow=0.6, mouth=0.1, look=(0.5, 0.3))
    expr(he['rig'], 14, eye=1.15, brow=0.6, mouth=0.1, look=(0.5, 0.3))
    expr(he['rig'], n - 8, eye=1.5, brow=1.0, mouth=0.4, look=(0.6, 0.9))
    expr(she['rig'], 1, eye=0.0, brow=0.5, mouth=0.0)
    cam, tgt = camera(lens=50)
    cam_move(cam, tgt, 1, n, (0.22, -1.6, 1.7), (0.2, -1.3, 1.7), (0.06, 0.5, 1.6), (0.06, 0.5, 1.62))
    return sc


@shot(step=2)
def s05c_smash():
    sc, n = start('s05c_smash', 10)
    rnd = random.Random(31)
    set_world(hexc('#1a0808'), 1.0)
    wallm = mat_flat(hexc('#3a2f2d'))
    # facade with window opening (x -2..2, z 0.6..2.8) at y=2
    box('wl', (3, 0.4, 4.5), (-3.5, 2.2, 0), wallm, origin='bottom'); box('wr', (3, 0.4, 4.5), (3.5, 2.2, 0), wallm, origin='bottom')
    box('wb', (4, 0.4, 0.6), (0, 2.2, 0), wallm, origin='bottom'); box('wt', (4, 0.4, 1.7), (0, 2.2, 2.8), wallm, origin='bottom')
    sign = box('sign', (3.6, 0.1, 0.6), (0, 1.95, 3.3), mat_emit(hexc('#a23729'), 1.2, name='sign'), origin='bottom')
    plane('pave', 30, 12, (0, -2, 0), mat=mat_flat(hexc('#1e1b1d')))
    # interior
    box('int_back', (6, 0.2, 4), (0, 6.5, 0), mat_flat(hexc('#3c3428')), origin='bottom')
    plane('int_floor', 6, 5, (0, 4.4, 0.01), mat=mat_flat(hexc('#2a2420')))
    shelf = mat_flat(hexc('#2b2320'))
    for z in (0.9, 1.7, 2.5):
        box('shelf', (4.6, 0.6, 0.06), (0, 6.0, z), shelf)
        for i in range(6):
            tvc = box('tvbox', (0.55, 0.4, 0.42), (-2 + i * 0.8, 6.0, z + 0.03), mat_flat(hexc('#1b1b1f')), origin='bottom')
            if rnd.random() < 0.5:
                plane('tvscr', 0.42, 0.3, (-2 + i * 0.8, 5.79, z + 0.24), (math.radians(90), 0, 0), mat_emit(hexc('#6fa7b4'), 1.4, name='scr'))
    light('POINT', 'shop', (0, 4.6, 3.2), 260, hexc('#ffb060'), 0.3)
    # glass pane
    glass = plane('glass', 4, 2.2, (0, 2.05, 1.7), (math.radians(90), 0, 0), mat_emit(hexc('#9fc0c8'), 0.25, alpha=0.18, name='glass'))
    hitf = 26
    key(glass, 'hide_render', hitf - 1, False, 'CONSTANT'); key(glass, 'hide_render', hitf, True, 'CONSTANT')
    shard_m = mat_emit(hexc('#c9dade'), 0.9, alpha=0.55, name='shard')
    for i in range(70):
        sx, sz = rnd.uniform(-1.9, 1.9), rnd.uniform(0.7, 2.7)
        s = rnd.uniform(0.06, 0.22)
        bm = bmesh.new(); vs = [bm.verts.new((rnd.uniform(-s, s), 0, rnd.uniform(-s, s))) for _ in range(3)]; bm.faces.new(vs)
        sh = mesh_from_bm(f'sh{i}', bm, shard_m)
        p0 = Vector((sx, 2.05, sz))
        vel = Vector((sx * 0.6 + rnd.uniform(-1, 1), rnd.uniform(-3.5, 2.5), rnd.uniform(-0.5, 2.0)))
        sh.hide_render = True; key(sh, 'hide_render', hitf - 1, None, 'CONSTANT')
        sh.hide_render = False; key(sh, 'hide_render', hitf, None, 'CONSTANT')
        for f in range(hitf, n + 1, 2):
            t = (f - hitf) / 30
            p = p0 + vel * t + Vector((0, 0, -4.9 * t * t))
            p.z = max(p.z, 0.02)
            sh.location = p; sh.rotation_euler = (t * rnd.uniform(5, 15), t * rnd.uniform(5, 15), 0)
            key(sh, 'location', f, None, 'LINEAR'); key(sh, 'rotation_euler', f, None, 'LINEAR')
    # looter with a bar, back three-quarter to camera
    hood = mat_flat(hexc('#22252c')); skin = mat_flat(hexc('#6a4a3e'))
    P = person('looter', hood, 1.8, build=1.1, skin_mat=skin, hair_mat=mat_flat(hexc('#22252c')))
    P['root'].location = (0.6, 0.6, 0); P['root'].rotation_euler = (0, 0, math.radians(170))
    bar = cone('bar', 0.025, 0.025, 1.1, 5, mat_flat(hexc('#6a6e72')), (0, 0, -0.3), (math.radians(90), 0, 0))
    bar.parent = P['farmR']
    pose(P, 1, torso=(5, 0, 10), uarmR=(-40, 0, -20), farmR=(-40, 0, 0), thighL=(-15, 0, 0), thighR=(10, 0, 0))
    pose(P, 18, torso=(-8, 0, 25), uarmR=(-160, 0, -30), farmR=(-50, 0, 0))   # wind-up
    pose(P, hitf, torso=(18, 0, -15), uarmR=(-70, 0, 10), farmR=(-10, 0, 0))   # strike
    pose(P, n, torso=(10, 0, -5), uarmR=(-40, 0, 0), farmR=(-30, 0, 0))
    cam, tgt = camera(lens=30)
    cam_move(cam, tgt, 1, n, (-2.6, -3.6, 1.5), (-2.3, -3.1, 1.5), (0.2, 2, 1.5), (0.2, 2, 1.55))
    return sc


@shot(step=2)
def s05d_run():
    sc, n = start('s05d_run', 10)
    street_set(9, meteor_loc=(-80, 700, 240), meteor_r=30)
    hood = mat_flat(hexc('#22252c')); skin = mat_flat(hexc('#6a4a3e'))
    P = person('looter', hood, 1.8, build=1.1, skin_mat=skin, hair_mat=hood)
    tvb = box('loot', (0.6, 0.45, 0.5), (0, -0.35, 0.25), mat_flat(hexc('#7a6a52')))
    tvb.parent = P['torso']; tvb.location = (0, -0.32, 0.28)
    R = P['root']; R.rotation_euler = (0, 0, math.radians(-60))
    key(R, 'location', 1, Vector((-3.0, 9.0, 0)), 'LINEAR'); key(R, 'location', n, Vector((3.2, 5.4, 0)), 'LINEAR')
    run_cycle(P, 1, n, speed=1.7, lean=16, step=1, carry=True)
    cam, tgt = camera(lens=30)
    cam_move(cam, tgt, 1, n, (1.6, -1.2, 0.9), (1.8, -0.9, 0.9), (-1.0, 9, 1.6), (2.4, 6.0, 1.5))
    return sc


@shot(step=2)
def s05e_tins():
    sc, n = start('s05e_tins', 10)
    rnd = random.Random(41)
    set_world(hexc('#050507'), 1.0)
    shelf = mat_flat(hexc('#2c2622'))
    box('back', (3, 0.1, 2), (0, 0.6, 0.4), mat_flat(hexc('#1d1a19')))
    for z in (0.0, 0.55):
        box('sh', (3, 0.5, 0.04), (0, 0.35, z), shelf)
    lab = [mat_flat(hexc(h)) for h in ('#a23729', '#c1cbc4', '#688794', '#e0a32a', '#95735c')]
    tinm = mat_flat(hexc('#8a8f94'))
    grab = None
    for row, z in enumerate((0.02, 0.57)):
        for i in range(9):
            x = -1.2 + i * 0.29 + rnd.uniform(-0.02, 0.02)
            if rnd.random() < 0.2 and not (row == 0 and i == 4): continue
            t = cone('tin', 0.1, 0.1, 0.24, 8, rnd.choice(lab), (x, 0.3, z + 0.12))
            cap = cone('cap', 0.1, 0.1, 0.015, 8, tinm, (0, 0, 0.125)); cap.parent = t
            if row == 0 and i == 4: grab = t
    # arm + hand reaching in from camera right
    skin = mat_flat(hexc('#95735c')); sleeve = mat_flat(hexc('#2a2d33'))
    arm = empty('arm')
    fa = cone('fore', 0.07, 0.055, 0.55, 6, sleeve, (0, 0, 0.275 - 0.55), top_origin=False); fa.parent = arm
    fa.location = (0, 0, -0.275);
    palm = box('palm', (0.11, 0.04, 0.12), (0, 0, -0.6), skin); palm.parent = arm
    for k in range(4):
        fg = box(f'fing{k}', (0.022, 0.03, 0.09), (-0.04 + k * 0.027, -0.03, -0.69), skin); fg.parent = arm
        fg.rotation_euler = (math.radians(-25), 0, 0)
    th = box('thumb', (0.025, 0.03, 0.08), (0.07, -0.02, -0.6), skin); th.parent = arm; th.rotation_euler = (0, math.radians(-40), 0)
    # arm comes from the right, hand points along -X
    arm.rotation_euler = (0, math.radians(90), 0)
    gx = grab.location.x
    key(arm, 'location', 1, Vector((1.9, 0.05, 0.16)), 'BEZIER')
    key(arm, 'location', 14, Vector((gx + 0.72, 0.18, 0.15)), 'BEZIER')
    key(arm, 'location', 19, Vector((gx + 0.72, 0.18, 0.15)), 'BEZIER')
    key(arm, 'location', n, Vector((gx + 1.55, -0.25, 0.22)), 'BEZIER')
    key(grab, 'location', 19, None, 'BEZIER')
    key(grab, 'location', n, grab.location + Vector((0.83, -0.43, 0.07)), 'BEZIER')
    # flashlight from the left: one hard source + visible cone
    sp = light('SPOT', 'torch', (-1.6, -1.2, 0.6), 140, hexc('#f3e4c0'), 0.02, spot=math.radians(40))
    aim(sp, (0.0, 0.3, 0.2))
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=8, radius1=0.6, radius2=0.03, depth=2.0)
    for v in bm.verts: v.co.z -= 1.0
    beam = mesh_from_bm('beam', bm, mat_beam(hexc('#f3e4c0'), 0.10, axis='Z', name='tbeam'))
    beam.location = sp.location
    beam.rotation_euler = (Vector((0.0, 0.3, 0.2)) - sp.location).to_track_quat('-Z', 'Y').to_euler()
    # bloom of dust in the beam
    scatter_tris('dust', 80, ((-1.4, 0.2), (-0.8, 0.2), (0.0, 0.9)), 0.006, mat_emit(hexc('#f3e4c0'), 3, name='dust'), seed=4)
    cam, tgt = camera(lens=40)
    cam_move(cam, tgt, 1, n, (0.35, -1.7, 0.55), (0.32, -1.45, 0.52), (0.1, 0.3, 0.22), (0.15, 0.3, 0.22))
    return sc


@shot(step=2)
def s05f_face():
    sc, n = start('s05f_face', 10)
    world_gradient(hexc('#4a1410'), hexc('#140808'), strength=0.6)
    set_ambient([0.3, 0.14, 0.14])
    R = head_rig('face', 1.0, skin=mat_flat(hexc('#c99a84')), hair=mat_flat(hexc('#1a1210')))
    root = R['root']
    neck = cone('neck', 0.05, 0.05, 0.2, 6, mat_flat(hexc('#7a5444')), (0, 0.01, -0.08)); neck.parent = root
    coat = cone('coat', 0.26, 0.09, 0.3, 6, mat_flat(hexc('#22252c')), (0, 0.02, -0.25)); coat.parent = root
    root.rotation_euler = (math.radians(4), 0, math.radians(-14)); key(root, 'rotation_euler', 1, None)
    root.rotation_euler = (math.radians(-14), 0, math.radians(-18)); key(root, 'rotation_euler', n - 6, None)
    expr(R, 1, eye=1.25, brow=0.8, mouth=0.35, look=(0.2, 0.4))
    expr(R, n - 6, eye=1.55, brow=1.0, mouth=1.0, look=(0.1, 1.0))
    key_light = light('SUN', 'sky', (0, 0, 0), 3.2, hexc('#ff6a40'), 0.0)
    key_light.rotation_euler = Vector((0.4, 0.7, -1)).to_track_quat('-Z', 'Y').to_euler()
    box('bgwall', (4, 0.2, 3), (0, 1.8, -0.5), mat_flat(hexc('#2a1616')))
    cam, tgt = camera(lens=55)
    cam_move(cam, tgt, 1, n, (0.06, -0.85, 0.15), (0.05, -0.72, 0.15), (0.0, 0, 0.13), (0.0, 0, 0.14))
    return sc


@shot(step=3)
def s07a_watch():
    sc, n = start('s07a_watch', 10)
    rnd = random.Random(71)
    world_gradient(hexc('#d04a20'), hexc('#2a0e12'), horizon=0.0, strength=1.1)
    met = meteor('big', 150, (40, 900, 330), glow=9, trail_len=1800, trail_dir=(0.3, 0.6, 0.75), trail_r=170, spin=0.06)
    key(met, 'location', 1, Vector((40, 900, 330)), 'LINEAR'); key(met, 'location', n, Vector((34, 780, 292)), 'LINEAR')
    sun = light('SUN', 'sun', (0, 0, 0), 2.0, hexc('#ff7040'), 0.03)
    sun.rotation_euler = Vector((-0.05, -0.9, -0.35)).to_track_quat('-Z', 'Y').to_euler()
    # hilltop ground + city far below
    lowpoly_ground('hill', 60, 18, mat_flat(hexc('#181416')), seed=3, amp=0.25, center=(0, 20, -0.2))
    for layer, (dist, hmax, col) in enumerate(((120, 40, '#3a1716'), (260, 70, '#5c2219'))):
        m = mat_emit(hexc(col), 1.0, name=f'sky{layer}')
        x = -300
        while x < 300:
            w = rnd.uniform(8, 22); h = rnd.uniform(10, hmax)
            box('b', (w, 12, h), (x, dist, -45), m, origin='bottom'); x += w + rnd.uniform(0, 6)
    dark = mat_flat(hexc('#121014')); skin = mat_flat(hexc('#2a1c1a'))
    fam = [('dad', -1.2, 1.85, False, False), ('mum', -0.35, 1.68, True, False), ('kid', 0.25, 1.15, False, True),
           ('old', 1.6, 1.72, False, False)]
    Ps = {}
    for nm, x, h, fem, ch in fam:
        P = person(nm, dark, h, female=fem, skin_mat=skin, hair_mat=dark)
        P['root'].location = (x, 2.0 + rnd.uniform(-0.3, 0.3), 0); P['root'].rotation_euler = (0, 0, math.radians(180))
        pose(P, 1, neck=(-10, 0, 0))
        Ps[nm] = P
    # mum holds the kid's hand
    pose(Ps['mum'], 1, uarmL=(0, 0, 18), farmL=(-10, 0, 0), neck=(-12, 0, 0))
    pose(Ps['kid'], 1, uarmR=(0, 0, -25), neck=(-8, 0, 0))
    pose(Ps['kid'], 20, neck=(-8, 0, 0))
    pose(Ps['kid'], 66, neck=(-14, 0, -30))     # the child turns to look at mum, then holds
    cam, tgt = camera(lens=30)
    cam_move(cam, tgt, 1, n, (0.3, -2.6, 0.75), (0.25, -1.7, 0.8), (0, 60, 21), (0, 60, 23))
    return sc



@shot(step=3)
def s07b_child():
    """v2: the child's face lit by the approaching meteor; mum's hand on the shoulder."""
    sc, n = start('s07b_child', 10)
    rnd = random.Random(72)
    world_gradient(hexc('#3a1210'), hexc('#120808'), strength=0.7)
    set_ambient([0.22, 0.12, 0.1])
    lowpoly_ground('hill', 40, 14, mat_flat(hexc('#181416')), seed=3, amp=0.25, center=(0, 10, -0.2))
    for layer, (dist, hmax, col) in enumerate(((60, 18, '#2a1214'), (140, 40, '#3e1816'))):
        m = mat_emit(hexc(col), 1.0, name=f'sky{layer}')
        x = -120
        while x < 120:
            w = rnd.uniform(6, 16); h = rnd.uniform(6, hmax)
            box('b', (w, 10, h), (x, dist, -20), m, origin='bottom'); x += w + rnd.uniform(0, 4)
    skin = mat_flat(hexc('#c99a84')); coat = mat_flat(hexc('#3b4a5a'))
    kid = person('kid', coat, 1.15, child=True, skin_mat=skin, hair_mat=mat_flat(hexc('#3a2418')))
    kid['root'].rotation_euler = (0, 0, math.radians(-12))
    pose(kid, 1, neck=(-8, 0, 0)); pose(kid, n - 10, neck=(-20, 0, 4))
    expr(kid['rig'], 1, eye=1.25, brow=0.7, mouth=0.2, look=(0.0, 0.8))
    expr(kid['rig'], n - 10, eye=1.6, brow=1.0, mouth=0.6, look=(0.0, 1.0))
    # the meteor's light grows as it closes in
    k = light('SUN', 'meteor', (0, 0, 0), 2.0, hexc('#ffa060'), 0.0)
    k.rotation_euler = Vector((0.15, 0.9, -0.6)).to_track_quat('-Z', 'Y').to_euler()
    key(k.data, 'energy', 1, 2.0, 'LINEAR'); key(k.data, 'energy', n, 4.2, 'LINEAR')
    cam, tgt = camera(lens=50)
    hz = 1.15 * (0.95 + 0.58) / 1.75 + 0.02 + 0.14
    cam_move(cam, tgt, 1, n, (0.1, -0.8, 1.1), (0.08, -0.62, 1.11), (0.0, 0, 1.1), (0.0, 0, 1.11))
    return sc

@shot(step=2)
def s08_impact():
    """v2: meteor strikes behind the skyline; full white-out (post), then a ring of dust and debris sweeps toward camera,
    buildings tilt as it passes, 3D camera shake; the edit hard-cuts to black."""
    sc, n = start('s08_impact', 10)
    rnd = random.Random(81)
    world_gradient(hexc('#a83a1e'), hexc('#2a0e12'), strength=1.0)
    set_ambient([0.35, 0.18, 0.15])
    hit = Vector((20, 330, 0)); hf = 10
    m = meteor('fall', 30, (260, 900, 600), glow=10, trail_len=700, trail_dir=(0.33, 0.6, 0.72), trail_r=30)
    key(m, 'location', 1, Vector((150, 760, 330)), 'LINEAR'); key(m, 'location', hf, hit + Vector((0, 0, 10)), 'LINEAR')
    for c in [m] + list(m.children_recursive):
        c.hide_render = False; key(c, 'hide_render', hf, None, 'CONSTANT')
        c.hide_render = True; key(c, 'hide_render', hf + 1, None, 'CONSTANT')
    plane('ground', 3000, 3000, (0, 400, -0.5), mat=mat_flat(hexc('#191517')))
    flash = light('SUN', 'flash', (0, 0, 0), 0, hexc('#ffe0b0'), 0)
    flash.rotation_euler = Vector((-0.06, -1, -0.35)).to_track_quat('-Z', 'Y').to_euler()
    key(flash.data, 'energy', hf - 1, 0, 'LINEAR'); key(flash.data, 'energy', hf + 2, 14, 'LINEAR'); key(flash.data, 'energy', n, 3.5, 'LINEAR')
    # fireball: an orange faceted dome rising behind the skyline
    dome = rock('dome', 1, hit, mat_emit(hexc('#ffb060'), 7, name='dome'), sub=2, jitter=0.12, squash=(1, 1, 0.75))
    dome.scale = (0.01,) * 3; key(dome, 'scale', hf, None, 'LINEAR')
    dome.scale = (70, 70, 70); key(dome, 'scale', hf + 14, None, 'BEZIER')
    dome.scale = (110, 110, 120); key(dome, 'scale', n, None, 'LINEAR')
    speed = 4.8  # m per frame: the dust front reaches the lens on the last frames
    arrive = lambda d: hf + 4 + d / speed
    # buildings: each tilts away from the blast as the ring reaches it
    mats = [mat_flat(hexc(h)) for h in ('#2b3440', '#30282a', '#3a4552', '#352c2a')]
    for i in range(170):
        x = rnd.uniform(-140, 170); y = rnd.uniform(25, 300); w = rnd.uniform(5, 14)
        h = rnd.uniform(8, 55) * (1.25 - y / 500)
        b = box('b', (w, w, h), (x, y, 0), rnd.choice(mats), origin='bottom')
        d = (Vector((x, y, 0)) - hit).length
        fa = arrive(d)
        if fa < n:
            dirv = (Vector((x, y, 0)) - hit).normalized()
            key(b, 'rotation_euler', max(1, fa - 1), Vector((0, 0, 0)), 'LINEAR')
            ang = math.radians(rnd.uniform(12, 30))
            b.rotation_euler = (-dirv.y * ang, dirv.x * ang, rnd.uniform(-0.1, 0.1))
            key(b, 'rotation_euler', min(n, fa + 10), None, 'BEZIER')
    # the shockwave: a ring of dust puffs + flying debris, expanding toward camera
    dust = [mat_flat(hexc(h), emit=0.7) for h in ('#a08670', '#8a7260', '#b89a7a')]
    hot = mat_emit(hexc('#ffb070'), 2.5, name='hotdust')
    for i in range(90):
        a = i / 90 * 2 * math.pi + rnd.uniform(-0.03, 0.03)
        dv = Vector((math.cos(a), math.sin(a), 0))
        r0 = rnd.uniform(9, 16)
        p = rock(f'puff{i}', 1.0, hit, hot if rnd.random() < 0.15 else rnd.choice(dust), seed=i, sub=1, jitter=0.25, squash=(1.3, 1.3, 0.9))
        p.scale = (0.01,) * 3; key(p, 'scale', hf + 2, None, 'LINEAR'); key(p, 'location', hf + 2, hit, 'LINEAR')
        for f in range(hf + 4, n + 1, 6):
            R_ = (f - hf - 4) * speed
            p.location = hit + dv * R_ + Vector((0, 0, r0 * 0.4))
            sc_ = r0 * (0.8 + 1.6 * min(1, R_ / 250))
            p.scale = (sc_, sc_, sc_ * rnd.uniform(0.8, 1.3))
            key(p, 'location', f, None, 'LINEAR'); key(p, 'scale', f, None, 'LINEAR')
    deb = mat_flat(hexc('#141214'))
    for i in range(110):
        a = rnd.uniform(-1.9, -0.1) if rnd.random() < 0.7 else rnd.uniform(0, 2 * math.pi)
        dv = Vector((math.cos(a), math.sin(a), 0))
        d0 = rnd.uniform(20, 220)
        fa = int(arrive(d0))
        if fa >= n - 2: continue
        o = rock(f'deb{i}', rnd.uniform(0.6, 2.6), hit + dv * d0, deb, seed=200 + i, sub=0, jitter=0.4)
        o.scale = (0.001,) * 3; key(o, 'scale', fa - 1, None, 'CONSTANT')
        o.scale = (1, 1, 1); key(o, 'scale', fa, None, 'CONSTANT')
        v = dv * speed * rnd.uniform(0.9, 1.3) + Vector((0, 0, rnd.uniform(1.5, 4)))
        for f in range(fa, n + 1, 3):
            t = f - fa
            o.location = hit + dv * d0 + v * t + Vector((0, 0, -0.06 * t * t))
            o.rotation_euler = (t * 0.2, t * 0.13, 0)
            key(o, 'location', f, None, 'LINEAR'); key(o, 'rotation_euler', f, None, 'LINEAR')
    cam, tgt = camera(lens=30)
    p0 = Vector((0, -24, 10)); t0 = Vector((20, 300, 22))
    for f in range(1, n + 1):
        amp = 0.0 if f < hf else 1.6 * math.exp(-(f - hf) / 30.0) + (0.9 if f > n - 22 else 0)
        cam.location = p0 + Vector((rnd.uniform(-amp, amp), 0, rnd.uniform(-amp, amp))) + Vector((0, f * 0.04, 0))
        tgt.location = t0 + Vector((rnd.uniform(-amp, amp), 0, rnd.uniform(-amp, amp))) * 5
        key(cam, 'location', f, None, 'LINEAR'); key(tgt, 'location', f, None, 'LINEAR')
    return sc


@shot(step=3)
def s10a_crater():
    sc, n = start('s10a_crater', 10)
    rnd = random.Random(101)
    world_gradient(hexc('#3a3434'), hexc('#121318'), strength=0.6)
    g = lowpoly_ground('crater', 140, 46, mat_flat(hexc('#2c2826')), seed=5, amp=0.35, center=(0, 40, 0), crater=(22, 9))
    g.data.materials.append(mat_emit(hexc('#ff8a2a'), 4.0, name='lava'))
    g.data.materials.append(mat_flat(hexc('#3a3330')))
    for p in g.data.polygons:
        r = math.hypot(p.center.x, p.center.y)
        if r < 9 and rnd.random() < 0.28: p.material_index = 1
        elif rnd.random() < 0.3: p.material_index = 2
    light('POINT', 'core', (0, 40, -2), 90000, hexc('#ff7a2a'), 3)
    sun = light('SUN', 'grey', (0, 0, 0), 0.6, hexc('#8a95a8'), 0.05); sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    # ruined stumps on the rim
    for i in range(18):
        a = rnd.uniform(0.3, 2.8); r = rnd.uniform(34, 60)
        box('ruin', (rnd.uniform(3, 9), rnd.uniform(3, 8), rnd.uniform(3, 18)), (math.cos(a) * r, 40 + math.sin(a) * r, -1),
            mat_flat(hexc('#1d1b1d')), rot=(rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), rnd.uniform(0, 3)), origin='bottom')
    # spores rising
    sp = scatter_tris('spores', 140, ((-25, 25), (15, 60), (-4, 10)), 0.12, mat_emit(hexc('#b8e070'), 6, name='spore'), seed=7)
    key(sp, 'location', 1, Vector((0, 0, 0)), 'LINEAR'); key(sp, 'location', n, Vector((0, 0, 2.2)), 'LINEAR')
    # ash: three depth layers falling at different speeds
    ashm = mat_flat(hexc('#9a958e'), emit=0.4)
    for i, (y0, y1, spd) in enumerate(((-6, 4, 2.4), (4, 25, 1.8), (25, 70, 1.2))):
        a = scatter_tris(f'ash{i}', 260, ((-30, 30), (y0, y1), (-5, 30)), 0.05 + i * 0.05, ashm, seed=20 + i)
        key(a, 'location', 1, Vector((0, 0, 0)), 'LINEAR'); key(a, 'location', n, Vector((0.8, 0, -spd * n / 30)), 'LINEAR')
    cam, tgt = camera(lens=30)
    cam_move(cam, tgt, 1, n, (-14, -22, 16), (-11, -16, 12.5), (0, 40, -3), (0, 40, -3.5))
    return sc


@shot(step=2)
def s10b_crystal():
    sc, n = start('s10b_crystal', 10)
    rnd = random.Random(111)
    set_world(hexc('#06070a'), 1.0)
    # scaly hide: jittered grid with alternating tones
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=26, y_segments=26, size=1.2)
    for v in bm.verts:
        v.co.z = rnd.uniform(0, 0.03) - 0.05 * (v.co.x ** 2 + v.co.y ** 2)
    hide = mesh_from_bm('hide', bm, mat_flat(hexc('#3c3d42')))
    hide.data.materials.append(mat_flat(hexc('#2b2c31'))); hide.data.materials.append(mat_flat(hexc('#5d6164')))
    for p in hide.data.polygons:
        p.material_index = rnd.choice((0, 0, 1, 2))
    cm = bpy.data.materials.new('crystal')
    nt, out = _nt(cm)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = hexc('#e6eef0')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = hexc('#d8e6ea'); em.inputs[1].default_value = 0.5
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.3
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = hexc('#c1cbc4')
    mx2 = nt.nodes.new('ShaderNodeMixShader'); mx2.inputs[0].default_value = 0.3
    nt.links.new(mx.outputs[0], mx2.inputs[1]); nt.links.new(d.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs[0])
    for i in range(9):
        x, y = rnd.uniform(-0.35, 0.35), rnd.uniform(-0.15, 0.35)
        h = rnd.uniform(0.25, 0.6)
        c = cone(f'cr{i}', rnd.uniform(0.04, 0.09), 0.0, h, rnd.choice((4, 5, 6)), cm, (x, y, -0.02), top_origin=False)
        for v in c.data.vertices: v.co.z += h / 2
        c.rotation_euler = (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, 3))
        t0 = rnd.uniform(1, 16)
        c.scale = (0.3, 0.3, 0.0); key(c, 'scale', t0, None, 'BEZIER')
        c.scale = (1, 1, 1); key(c, 'scale', t0 + 22, None, 'BEZIER')
    light('POINT', 'under', (0.2, 0.6, 0.3), 25, hexc('#e0a32a'), 0.05)
    light('SUN', 'cold', (0, 0, 0), 1.2, hexc('#9aaec0'), 0.02, rot=(math.radians(40), math.radians(-30), 0))
    cam, tgt = camera(lens=50)
    cam_move(cam, tgt, 1, n, (0.15, -1.35, 0.42), (0.12, -1.15, 0.38), (0, 0.05, 0.12), (0, 0.05, 0.14))
    return sc


@shot(step=2)
def s10c_abdomen():
    """Macro: a widow's abdomen pulsing in the dark (built mesh, no sheet pixels)."""
    sc, n = start('s10c_abdomen', 10)
    set_world(hexc('#050405'), 1.0)
    set_ambient([0.05, 0.04, 0.04])
    W = CR.widow('mac')
    gm = W['abd_mat']
    for f, g in ((1, 0.8), (14, 1.9), (26, 0.9), (n, 1.7)):
        key_node(gm, 'pulse', 1, f, g)
    L = light('POINT', 'in', (0, 0.85, 0.45), 120, hexc('#ffb02e'), 0.4); L.parent = W['abd']
    sp = scatter_tris('mote', 60, ((-1.5, 1.5), (-0.5, 0.5), (-0.5, 1.8)), 0.008, mat_emit(hexc('#ffd070'), 5, name='mote'), seed=3)
    key(sp, 'location', 1, Vector((0, 0, 0)), 'LINEAR'); key(sp, 'location', n, Vector((0, 0, 0.12)), 'LINEAR')
    cam, tgt = camera(lens=45)
    cam_move(cam, tgt, 1, n, (3.4, -1.2, 2.2), (3.0, -0.9, 2.05), (0.0, 1.1, 0.55), (0.0, 1.1, 0.6))
    return sc


@shot(step=3)
def s11a_glass():
    sc, n = start('s11a_glass', 10)
    rnd = random.Random(121)
    set_world(hexc('#0b0d12'), 1.0)
    set_ambient([0.2, 0.22, 0.27])
    lowpoly_ground('ground', 60, 30, mat_flat(hexc('#26262a')), seed=2, amp=0.15, center=(0, 10, 0))
    rm = [mat_flat(hexc(h)) for h in ('#3a3c40', '#2c2e33', '#4a4642', '#5d6164')]
    for i in range(60):
        x = rnd.uniform(-14, 14); y = rnd.uniform(-1, 22)
        if abs(x) < 7 and y < 10: continue      # keep the Glassback's band clear
        rock('rb', rnd.uniform(0.2, 1.0), (x, y, 0), rnd.choice(rm), seed=i, sub=0, jitter=0.3, squash=(1.3, 1, 0.6))
    for i in range(7):
        box('slab', (rnd.uniform(2, 4), 0.35, rnd.uniform(1.5, 3)), (rnd.uniform(-12, 12), rnd.uniform(9, 20), 0),
            rnd.choice(rm), rot=(rnd.uniform(-.5, .5), rnd.uniform(-.6, .6), rnd.uniform(-1, 1)))
    for i in range(10):
        cone('rebar', 0.02, 0.02, rnd.uniform(1, 2.5), 4, mat_flat(hexc('#5a3a2c')),
             (rnd.uniform(-10, 10), rnd.uniform(8, 18), 0.6), (rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), 0))
    # foreground rubble (parallax layer)
    for i in range(6):   # low foreground rubble at the frame edges only
        rock('fg', rnd.uniform(0.25, 0.45), (rnd.choice((-1, 1)) * rnd.uniform(5.5, 7.5) + 1.0, rnd.uniform(-1.0, 0.5), 0),
             mat_flat(hexc('#17181b')), seed=50 + i, sub=0, jitter=0.3, squash=(1.4, 1, 0.5))
    # broken sodium street lamp: the one motivated source
    pole = box('pole', (0.14, 0.14, 5.2), (4.2, 6.4, 0), mat_flat(hexc('#1c1d20')), origin='bottom',
               rot=(0, math.radians(-14), 0))
    lamp = light('SPOT', 'mercury', (3.1, 6.2, 4.9), 1400, hexc('#b8cce0'), 0.05, spot=math.radians(75))
    aim(lamp, (0.5, 6.4, 0))
    for f in range(1, n + 1, 2):
        r = random.Random(f).random()
        key(lamp.data, 'energy', f, 1400 if r > 0.1 else 450, 'CONSTANT')
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=8, radius1=3.6, radius2=0.12, depth=5.0)
    for v in bm.verts: v.co.z -= 2.5
    beam = mesh_from_bm('beam', bm, mat_beam(hexc('#b8cce0'), 0.045, axis='Z', name='lbeam'))
    beam.location = lamp.location; beam.rotation_euler = (Vector((0.5, 6.4, 0)) - lamp.location).to_track_quat('-Z', 'Y').to_euler()
    # the Glassback: rigged low-poly build, stalking left, head raise + tongue flicks
    G = CR.glassback()
    G['root'].rotation_euler = (0, 0, math.radians(-90))
    v = CR.stride_speed(0.8, 15, 1.8)            # body speed that keeps stance feet planted
    key(G['root'], 'location', 1, Vector((1.1, 6.4, 0)), 'LINEAR'); key(G['root'], 'location', n, Vector((1.1 - v * (n - 1) / 30, 6.4, 0)), 'LINEAR')
    CR.gait(G['legs'], 1, n, period=1.8, amp=15, lift=26, step=2, settle=0)
    rim = light('SUN', 'rim', (0, 0, 0), 1.2, hexc('#9fb6d0'), 0.0)
    rim.rotation_euler = Vector((0.2, -1.0, -0.5)).to_track_quat('-Z', 'Y').to_euler()
    for f in range(1, n + 1, 2):
        t = f / 30
        CR.rk(G['chest'], f, 1.5 * math.sin(2 * math.pi * t / 2.2), 0, 2 * math.sin(2 * math.pi * t / 1.7), 'LINEAR')
        for i, j in enumerate(G['tail'][:-1]):
            CR.rk(j, f, 0, 0, 7 * math.sin(2 * math.pi * t / 2.0 - i * 0.6), 'LINEAR')
    CR.rk(G['neck'], 1, 4, 0, 0); CR.rk(G['neck'], 26, 4, 0, 0); CR.rk(G['neck'], 56, -15, 0, 0); CR.rk(G['neck'], n, -15, 0, 0)
    CR.rk(G['head'], 1, 0, 0, 0); CR.rk(G['head'], 30, 0, 0, 0); CR.rk(G['head'], 58, -6, 0, 6); CR.rk(G['head'], n, -6, 0, 6)
    CR.rk(G['jaw'], 1, 0); CR.rk(G['jaw'], 48, 0); CR.rk(G['jaw'], 58, 14); CR.rk(G['jaw'], 82, 10)
    tg = G['tongue']
    for f, v in ((1, 0.02), (54, 0.02), (59, 1.0), (64, 0.02), (69, 1.0), (74, 0.02), (n, 0.02)):
        tg.scale = (1, v, 1); key(tg, 'scale', f, None, 'BEZIER')
    fog_plane('fog1', 40, 8, (0, 9.5, 2), hexc('#1a2230'), 0.35)
    fog_plane('fog2', 40, 10, (0, 16, 2), hexc('#1a2230'), 0.45)
    cam, tgt = camera(lens=26)
    cam_move(cam, tgt, 1, n, (1.0, -1.8, 1.5), (0.7, -1.3, 1.45), (0.7, 6.4, 1.0), (0.4, 6.4, 1.05))
    return sc


@shot(step=3)
def s11b_mother():
    sc, n = start('s11b_mother', 10)
    rnd = random.Random(131)
    set_world(hexc('#07080b'), 1.0)
    lowpoly_ground('ground', 60, 26, mat_flat(hexc('#1c1a18')), seed=4, amp=0.2, center=(0, 12, 0))
    tm = [mat_flat(hexc(h)) for h in ('#231c19', '#2d2420', '#1a1615')]
    for i in range(26):
        x = rnd.uniform(-16, 16); y = rnd.uniform(2, 30)
        if abs(x - 1) < 3.2 and 5 < y < 10: continue
        r = rnd.uniform(0.15, 0.45)
        cone('trunk', r, r * 0.6, 14, 6, rnd.choice(tm), (x, y, 7), (rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), 0))
    # collapsed tent + dying campfire = the one source
    for i in range(6):
        cone('log', 0.06, 0.06, 0.9, 5, mat_flat(hexc('#1e1612')), (-0.6, 3.2, 0.1), (math.radians(90), 0, i * 0.5))
    scatter_tris('coals', 30, ((-1.0, -0.2), (2.9, 3.5), (0.05, 0.2)), 0.05, mat_emit(hexc('#ff7a2a'), 8, name='coal'), seed=2)
    fire = light('POINT', 'fire', (-0.6, 3.2, 0.5), 90, hexc('#ff9a50'), 0.15)
    for f in range(1, n + 1, 2):
        key(fire.data, 'energy', f, 80 + 35 * random.Random(f * 7).random(), 'LINEAR')
    moon = light('SUN', 'moon', (0, 0, 0), 1.1, hexc('#9fb2c8'), 0.0)   # cold rim so the hump silhouette reads
    moon.rotation_euler = Vector((0.5, 1.0, -0.45)).to_track_quat('-Z', 'Y').to_euler()
    M = CR.mother()
    M['root'].rotation_euler = (0, 0, math.radians(-58))
    M['root'].location = (1.6, 7.0, 0)   # planted: only the reaching forelimb moves
    for f in range(1, n + 1, 2):
        t = f / 30
        CR.rk(M['hump'], f, 2.5 * math.sin(2 * math.pi * t / 2.3), 0, 0, 'LINEAR')
        CR.rk(M['pelvis'], f, 0, 2 * math.sin(2 * math.pi * t / 2.9), 1.5 * math.sin(2 * math.pi * t / 2.9), 'LINEAR')
    # one forelimb steps in (weight shift), the other plants
    arm = M['legs'][2][0]
    CR.rk(arm[0], 1, 0); CR.rk(arm[0], 10, 0); CR.rk(arm[0], 26, -30); CR.rk(arm[0], 44, -16)
    CR.rk(arm[1], 1, 0); CR.rk(arm[1], 10, 0); CR.rk(arm[1], 24, 40); CR.rk(arm[1], 44, 10)
    CR.rk(arm[2], 1, 0); CR.rk(arm[2], 10, 0); CR.rk(arm[2], 24, -20); CR.rk(arm[2], 44, 0)
    # signature: the head lifts and the segmented jaw splits as she "cries"
    CR.rk(M['neck'], 1, 6); CR.rk(M['neck'], 30, 6); CR.rk(M['neck'], 56, -24); CR.rk(M['neck'], n, -26)
    for jj, sx in M['jaws']:
        CR.rk(jj, 1, 0); CR.rk(jj, 44, 0); CR.rk(jj, 64, 35, 0, sx * 20); CR.rk(jj, n, 32, 0, sx * 22)
    CR.rk(M['chin'], 1, 0); CR.rk(M['chin'], 44, 0); CR.rk(M['chin'], 64, 38); CR.rk(M['chin'], n, 36)
    CR.sway(M['sways'], 1, n, amp=9, period=1.9, step=3)
    fog_plane('fog1', 40, 12, (0, 11, 3), hexc('#161c24'), 0.4)
    fog_plane('fog2', 50, 16, (0, 19, 4), hexc('#161c24'), 0.55)
    cam, tgt = camera(lens=32)
    cam_move(cam, tgt, 1, n, (-1.2, -1.6, 1.3), (-0.9, -0.6, 1.35), (0.8, 7.2, 2.35), (0.8, 7.2, 2.45))
    return sc


@shot(step=3)
def s11c_widow():
    sc, n = start('s11c_widow', 10)
    rnd = random.Random(141)
    set_world(hexc('#060608'), 1.0)
    plane('floor', 40, 40, (0, 10, 0), mat=mat_flat(hexc('#26262a')))
    stl = mat_flat(hexc('#2b3038'))
    for x in (-6, 6):
        for y in (4, 12, 20):
            box('col', (0.4, 0.4, 9), (x, y, 0), stl, origin='bottom')
    for y in (2, 6, 10, 14, 18):
        box('truss', (14, 0.25, 0.5), (0, y, 8.6), stl)
        for k in range(-6, 7, 2):
            box('diag', (0.08, 0.08, 1.2), (k, y, 8.0), stl, rot=(0, math.radians(35 * (1 if k % 4 else -1)), 0))
    box('purlin', (0.2, 20, 0.2), (0, 10, 8.9), stl)
    for i in range(10):
        box('crate', (1.2, 1.2, 1.0), (rnd.choice((-1, 1)) * rnd.uniform(2.5, 5.5), rnd.uniform(4, 16), 0),
            mat_flat(hexc('#3b2e24')), rot=(0, 0, rnd.uniform(0, 1)), origin='bottom')
    W = CR.widow()
    pitch = Euler((math.radians(52), 0, 0))
    spin = Vector((0, 2.35, 0.95))           # spinnerets at the abdomen tip (root frame)
    hang = empty('hang')
    W['root'].parent = hang; W['root'].rotation_euler = pitch; W['root'].location = -(pitch.to_matrix() @ spin)
    key(hang, 'location', 1, Vector((0.3, 9.6, 7.6)), 'BEZIER'); key(hang, 'location', n, Vector((0.3, 9.6, 6.7)), 'BEZIER')
    for f in range(1, n + 1, 3):  # pendulum sway on the silk
        t = f / 30
        hang.rotation_euler = (math.radians(3 * math.sin(t * 2.1)), math.radians(2 * math.sin(t * 1.3 + 1)), math.radians(6 * math.sin(t * 0.9)))
        key(hang, 'rotation_euler', f, None, 'LINEAR')
    th = cone('silk', 0.012, 0.012, 1.0, 4, mat_emit(hexc('#c8c4b8'), 0.6, name='silk'), (0, 0, 0), top_origin=False)
    for v in th.data.vertices: v.co.z += 0.5
    th.parent = hang
    key(th, 'scale', 1, Vector((1, 1, 8.7 - 7.6)), 'BEZIER'); key(th, 'scale', n, Vector((1, 1, 8.7 - 6.7)), 'BEZIER')
    for i in range(6):
        a = rnd.uniform(-1, 1)
        cone('web', 0.005, 0.005, 4, 3, mat_emit(hexc('#bdb8ac'), 0.35, name='web'), (a * 3, 9 + rnd.uniform(-1, 1), 7),
             (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), 0))
    # legs flex as she descends: each leg its own slow phase, front legs open to reach
    for li, lj in enumerate(W['legs']):
        ph = li * 0.7; front = li % 4 == 0
        for f in range(1, n + 1, 3):
            t = f / 30
            CR.rk(lj[0], f, 6 * math.sin(t * 2.2 + ph), 0, (10 * min(1, t / 2.5) * (1 if li < 4 else -1)) if front else 0, 'LINEAR')
            CR.rk(lj[1], f, 9 * math.sin(t * 2.2 + ph + 0.8), 0, 0, 'LINEAR')
            CR.rk(lj[2], f, -7 * math.sin(t * 2.2 + ph + 1.4), 0, 0, 'LINEAR')
    gm = W['abd_mat']
    glow = light('POINT', 'abdomen', (0, 0.85, 0.45), 120, hexc('#ffb02e'), 0.5); glow.parent = W['abd']
    for f, e, g in ((1, 70, 1.6), (16, 240, 3.4), (34, 90, 1.8), (52, 260, 3.6), (70, 100, 1.9), (n, 240, 3.4)):
        key(glow.data, 'energy', f, e); key_node(gm, 'pulse', 1, f, g)
        sc_ = 1.0 + (g - 1.6) * 0.02
        W['abd'].scale = (sc_, sc_, sc_); key(W['abd'], 'scale', f, None)
    fog_plane('haze', 30, 12, (0, 14, 4), hexc('#1d1a16'), 0.35)
    cam, tgt = camera(lens=26)
    cam_move(cam, tgt, 1, n, (-0.9, 3.4, 1.2), (-0.6, 4.5, 1.3), (0.3, 9.4, 5.0), (0.3, 9.4, 4.5))
    return sc


@shot(step=3)
def s11d_stag():
    """v2: overgrown street. Low full-body angle (reverse-jointed legs), then a push to the skull past a survivor's face."""
    sc, n = start('s11d_stag', 10)
    rnd = random.Random(151)
    set_world(hexc('#0a0d12'), 1.0)
    set_ambient([0.12, 0.13, 0.16])
    plane('road', 30, 60, (0, 15, 0), mat=mat_flat(hexc('#1f2024')))
    crack = mat_flat(hexc('#101114'))
    for i in range(40):
        bm = bmesh.new(); x, y = rnd.uniform(-5, 5), rnd.uniform(0, 30)
        vs = [bm.verts.new((x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-0.6, 0.6), 0.005)) for _ in range(3)]; bm.faces.new(vs)
        mesh_from_bm('crack', bm, crack)
    wm = [mat_flat(hexc(h)) for h in ('#262c33', '#2d2a2c', '#30363e')]
    for side in (-1, 1):
        y = -4
        while y < 40:
            w = rnd.uniform(5, 9); h = rnd.uniform(6, 16)
            box('ruin', (6, w - 0.3, h), (side * 9, y + w / 2, 0), rnd.choice(wm), origin='bottom',
                rot=(0, side * rnd.uniform(-0.04, 0.04), 0))
            for k in range(5):  # hanging vines
                cone('vine', 0.05, 0.02, rnd.uniform(1.5, 4), 4, mat_flat(hexc('#1d2a1e')),
                     (side * 5.95, y + rnd.uniform(0.3, w - 0.3), h - 1.5), (0, 0, 0))
            y += w
    weed = [mat_flat(hexc(h)) for h in ('#25331f', '#1c2818', '#33402a')]
    for i in range(160):
        x, y = rnd.uniform(-6, 6), rnd.uniform(-1, 26)
        if abs(x - 1.1) < 1.2 and 7 < y < 9: continue
        hgt = rnd.uniform(0.2, 0.9)
        cone('weed', rnd.uniform(0.04, 0.12), 0.0, hgt, 3, rnd.choice(weed), (x, y, hgt / 2),
             (rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 0))
    box('car', (1.9, 4.3, 0.9), (-3.6, 13, 0.0), mat_flat(hexc('#2b2626')), origin='bottom', rot=(0.05, 0, 0.3))
    moon = light('SUN', 'moon', (0, 0, 0), 1.3, hexc('#9fb2c8'), 0.0)
    moon.rotation_euler = Vector((0.3, -1.0, -0.6)).to_track_quat('-Z', 'Y').to_euler()
    H = CR.stag()
    yaw = math.radians(-65)
    H['root'].rotation_euler = (0, 0, yaw)
    fwd = Vector((math.sin(-yaw) * -1, -math.cos(yaw), 0))
    fwd = Vector((-math.sin(yaw) * -1, 0, 0))
    fwd = Euler((0, 0, yaw)).to_matrix() @ Vector((0, -1, 0))
    v = CR.stride_speed(1.85, 10, 2.0)
    p0 = Vector((2.8, 8.8, 0)); p1 = p0 + fwd * v * 77 / 30
    key(H['root'], 'location', 1, p0, 'LINEAR'); key(H['root'], 'location', 78, p1, 'LINEAR'); key(H['root'], 'location', n, p1, 'LINEAR')
    CR.gait(H['legs'], 1, 78, period=2.0, amp=10, lift=34, step=2, settle=8)
    for f in range(1, n + 1, 2):
        t = f / 30
        CR.rk(H['withers'], f, 1.2 * math.sin(2 * math.pi * t / 1.4), 0, 0, 'LINEAR')
    # signature: the skull turns to camera and lifts
    CR.rk(H['neck2'], 1, 0); CR.rk(H['neck2'], 70, 0); CR.rk(H['neck2'], 105, -10, 0, 0); CR.rk(H['neck2'], n, -10)
    CR.rk(H['head'], 1, 0); CR.rk(H['head'], 72, 0); CR.rk(H['head'], 108, -4, 0, 40); CR.rk(H['head'], n, -4, 0, 42)
    CR.sway(H['sways'], 1, n, amp=10, period=1.5, step=3)
    for k, tj in enumerate(H['tendrils']):
        for f in range(1, n + 1, 3):
            t = f / 30
            for i, j in enumerate(tj[:-1]):
                CR.rk(j, f, 8 * math.sin(t * 2.4 + k + i * 0.7), 0, 6 * math.sin(t * 1.7 + k), 'LINEAR')
    for f, g in ((1, 4.0), (40, 7.0), (80, 4.0), (110, 8.0), (n, 6.0)):
        key_node(H['core_mat'], H['core_mat']['emit'], 1, f, g)
    rib = light('POINT', 'rib', (0, -0.6, -0.3), 8, hexc('#ffb02e'), 0.05); rib.parent = H['withers']
    key(rib.data, 'energy', 1, 6); key(rib.data, 'energy', 110, 14); key(rib.data, 'energy', n, 12)
    # survivor in the foreground, back to the creature, eyes sliding sideways
    P = person('surv', mat_flat(hexc('#2a2d33')), 1.78, skin_mat=mat_flat(hexc('#a88470')), hair_mat=mat_flat(hexc('#141010')))
    P['root'].location = (-0.45, 6.2, 0); P['root'].rotation_euler = (0, 0, math.radians(-12))
    pose(P, 1, neck=(2, 0, 0)); pose(P, 60, neck=(2, 0, 0)); pose(P, n - 6, neck=(4, 0, 14))
    expr(P['rig'], 1, eye=1.1, brow=0.5, mouth=0.05, look=(0.0, 0.0))
    expr(P['rig'], 60, eye=1.1, brow=0.5, mouth=0.05, look=(0.0, 0.0))
    expr(P['rig'], n - 6, eye=1.5, brow=1.0, mouth=0.3, look=(0.9, 0.0))
    fill = light('POINT', 'fill', (-0.4, 4.9, 1.9), 5, hexc('#8fa3bd'), 0.05)
    cam, tgt = camera(lens=26)
    # low full-body angle, then an eased push past the survivor to the skull
    key(cam, 'location', 1, Vector((0.3, 0.6, 0.35))); key(tgt, 'location', 1, Vector((1.2, 8.6, 2.0)))
    key(cam, 'location', 30, Vector((0.25, 1.0, 0.4))); key(tgt, 'location', 30, Vector((1.1, 8.4, 2.0)))
    key(cam, 'location', n, Vector((-0.6, 4.6, 2.35))); key(tgt, 'location', n, Vector((0.75, 7.6, 3.0)))
    key(cam.data, 'lens', 1, 26); key(cam.data, 'lens', 30, 26); key(cam.data, 'lens', n, 34)
    return sc


# ============================================================ main
def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    names = list(SHOTS) if (not args or args == ['all']) else args
    for nm in names:
        fn, step, samples = SHOTS[nm]
        fn()
        render_shot(nm, step=step, preview=PREVIEW, stills='--stills' in sys.argv)
        print('RENDERED', nm, flush=True)


if __name__ == '__main__':
    main()
