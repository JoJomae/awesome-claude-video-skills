"""Helpers for building flat-shaded low-poly Blender scenes headless (pip bpy, Cycles CPU)."""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

WORK = os.environ.get('WORK', '/tmp/afterfall-kiln')
HERE = os.path.dirname(os.path.abspath(__file__))


def hexc(h, a=1.0):
    h = h.lstrip('#')
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


# ---------------------------------------------------------------- scene
AMB = [0.10, 0.10, 0.12]


def set_ambient(rgb):
    """Flat 'sky fill' added to every mat_flat as emission (keeps shadows noise-free and never pitch black)."""
    AMB[:] = rgb


def new_scene(frames, res=(960, 540), samples=4, preview=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 3 if preview else samples
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = False
    sc.cycles.use_light_tree = False
    sc.render.use_persistent_data = True
    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = 0
    sc.cycles.glossy_bounces = 0
    sc.cycles.transmission_bounces = 2
    sc.cycles.volume_bounces = 0
    sc.cycles.transparent_max_bounces = 10
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.filter_width = 1.2
    sc.cycles.sample_clamp_indirect = 2.0
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = int(os.environ.get('KILN_THREADS', '2'))
    if preview:
        res = (480, 270)
    set_ambient([0.10, 0.10, 0.12])
    _mats.clear()
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.frame_start, sc.frame_end = 1, frames
    sc.render.fps = 30
    w = bpy.data.worlds.new('W'); sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    set_world(hexc('#0a0b10'), 1.0)
    try:
        w.cycles.sampling_method = 'NONE'
    except Exception:
        pass
    return sc


def set_world(col, strength=1.0):
    w = bpy.context.scene.world
    bg = w.node_tree.nodes.get('Background')
    if bg is None:
        nt = w.node_tree; nt.nodes.clear()
        bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
        nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = col
    bg.inputs[1].default_value = strength
    return bg


def world_gradient(bottom, top, horizon=0.0, strength=1.0):
    """Sky gradient by view-direction Z; also lights scene lightly (ambient)."""
    w = bpy.context.scene.world; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.5 + horizon
    ramp.color_ramp.elements[0].color = bottom
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = top
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])
    return bg


def render_shot(name, step=1, preview=False, stills=False):
    sc = bpy.context.scene
    for m in bpy.data.materials:
        try:
            m.cycles.emission_sampling = 'NONE'
        except Exception:
            pass
    for ob in sc.objects:
        if ob.type == 'LIGHT' and ob.data.type == 'SUN':
            ob.data.angle = 0.0
    if stills:
        d = os.path.join(WORK, 'stills'); os.makedirs(d, exist_ok=True)
        n = sc.frame_end
        for f in sorted({1, n // 2, n}):
            sc.frame_set(f); sc.render.filepath = os.path.join(d, f'{name}_{f:04d}.png')
            bpy.ops.render.render(write_still=True)
        return
    d = os.path.join(WORK, 'frames' + ('_prev' if preview else ''), name)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    sc.frame_step = step
    sc.render.filepath = os.path.join(d, 'f_')
    bpy.ops.render.render(animation=True)


# ---------------------------------------------------------------- keys
def key(obj, path, frame, value=None, interp='BEZIER', index=-1):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    if value is not None:
        if index >= 0:
            getattr(obj, path)[index] = value
        else:
            setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame, index=index)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- materials
_mats = {}


def _nt(mat):
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return nt, out


def mat_flat(col, name=None, emit=None, rough=1.0):
    k = ('flat', tuple(col), emit, tuple(AMB))
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new(name or 'flat'); nt, out = _nt(m)
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = col
    if emit is None:
        ecol = (col[0] * AMB[0], col[1] * AMB[1], col[2] * AMB[2], 1); estr = 1.0
    else:
        ecol = col; estr = emit
    if estr > 0:
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ecol; e.inputs[1].default_value = estr
        add = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(d.outputs[0], add.inputs[0]); nt.links.new(e.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs[0])
    else:
        nt.links.new(d.outputs[0], out.inputs[0])
    m.diffuse_color = col
    _mats[k] = m
    return m


def mat_emit(col, strength=1.0, alpha=1.0, name='emit'):
    m = bpy.data.materials.new(name); nt, out = _nt(m)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = strength
    if alpha < 1.0:
        t = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = alpha
        nt.links.new(t.outputs[0], mix.inputs[1]); nt.links.new(e.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        m['mix'] = mix.name
    else:
        nt.links.new(e.outputs[0], out.inputs[0])
    m['emit'] = e.name
    return m


def mat_beam(col, strength=0.4, axis='Z', falloff=True, name='beam'):
    """Additive translucent light cone: emission * gradient along a generated axis, mixed with transparent."""
    m = bpy.data.materials.new(name); nt, out = _nt(m)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(inv.outputs[0], mul.inputs[0])
    if falloff:
        nt.links.new(sep.outputs[axis], mul.inputs[1])
    else:
        mul.inputs[1].default_value = 1.0
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col
    sm = nt.nodes.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = strength
    nt.links.new(mul.outputs[0], sm.inputs[0])
    nt.links.new(sm.outputs[0], e.inputs[1])
    t = nt.nodes.new('ShaderNodeBsdfTransparent')
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(t.outputs[0], add.inputs[0]); nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])
    m['strength'] = sm.name
    return m


def load_img(path):
    return bpy.data.images.load(path, check_existing=True)


def mat_card(path, emit=0.35, diffuse=1.0, glow_mask=None, glow=0.0, tint=(1, 1, 1, 1), name='card'):
    """Alpha card: texture -> (diffuse + emission) mixed with transparency. Optional glow mask image."""
    m = bpy.data.materials.new(name); nt, out = _nt(m)
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = load_img(path); tex.interpolation = 'Cubic'
    tex.extension = 'CLIP'
    tn = nt.nodes.new('ShaderNodeMixRGB'); tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1.0
    tn.inputs[2].default_value = tint
    nt.links.new(tex.outputs['Color'], tn.inputs[1])
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(tn.outputs[0], d.inputs[0])
    dmul = nt.nodes.new('ShaderNodeMixShader'); dmul.inputs[0].default_value = diffuse
    blk = nt.nodes.new('ShaderNodeBsdfTransparent'); blk.inputs[0].default_value = (0, 0, 0, 1)
    nt.links.new(blk.outputs[0], dmul.inputs[1]); nt.links.new(d.outputs[0], dmul.inputs[2])
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(tn.outputs[0], e.inputs[0]); e.inputs[1].default_value = emit
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(dmul.outputs[0], add.inputs[0]); nt.links.new(e.outputs[0], add.inputs[1])
    surf = add
    if glow_mask:
        gt = nt.nodes.new('ShaderNodeTexImage'); gt.image = load_img(glow_mask); gt.extension = 'CLIP'
        gt.image.colorspace_settings.name = 'Non-Color'
        ge = nt.nodes.new('ShaderNodeEmission'); ge.inputs[0].default_value = hexc('#ffb02e')
        gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.inputs[1].default_value = glow
        gm.name = 'glow'
        nt.links.new(gt.outputs['Color'], gm.inputs[0]); nt.links.new(gm.outputs[0], ge.inputs[1])
        add2 = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(add.outputs[0], add2.inputs[0]); nt.links.new(ge.outputs[0], add2.inputs[1])
        surf = add2
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tex.outputs['Alpha'], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(surf.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m['emit'] = e.name
    return m


def mat_image_emit(path, strength=1.0, name='screen'):
    m = bpy.data.materials.new(name); nt, out = _nt(m)
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = load_img(path)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = strength
    nt.links.new(tex.outputs['Color'], e.inputs[0]); nt.links.new(e.outputs[0], out.inputs[0])
    m['emit'] = e.name
    return m


def key_node(mat, node_name, socket, frame, value, interp='BEZIER'):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    n = mat.node_tree.nodes[node_name]
    n.inputs[socket].default_value = value
    n.inputs[socket].keyframe_insert('default_value', frame=frame)


# ---------------------------------------------------------------- objects
def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def mesh_from_bm(name, bm, mat=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob)
    if mat: ob.data.materials.append(mat)
    return ob


def box(name, size, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), origin='center'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz + (sz / 2 if origin == 'bottom' else 0)))
    ob = mesh_from_bm(name, bm, mat); ob.location = loc; ob.rotation_euler = rot
    return ob


def rock(name, radius, loc, mat, seed=0, sub=1, jitter=0.25, squash=(1, 1, 1)):
    rnd = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=radius)
    for v in bm.verts:
        f = 1 + rnd.uniform(-jitter, jitter)
        v.co = Vector((v.co.x * f * squash[0], v.co.y * f * squash[1], v.co.z * f * squash[2]))
    ob = mesh_from_bm(name, bm, mat); ob.location = loc
    ob.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
    return ob


def cone(name, r1, r2, depth, segs, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), top_origin=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=depth)
    if top_origin:
        for v in bm.verts: v.co.z -= depth / 2
    ob = mesh_from_bm(name, bm, mat); ob.location = loc; ob.rotation_euler = rot
    return ob


def plane(name, w, h, loc=(0, 0, 0), rot=(0, 0, 0), mat=None):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * h, 0))
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
    ob = mesh_from_bm(name, bm, mat); ob.location = loc; ob.rotation_euler = rot
    return ob


def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc
    return e


def light(kind, name, loc, energy, col=(1, 1, 1), size=0.0, rot=(0, 0, 0), spot=None):
    L = bpy.data.lights.new(name, kind)
    L.energy = energy; L.color = col[:3]
    if kind in ('POINT', 'SPOT'): L.shadow_soft_size = size
    if kind == 'SUN': L.angle = size
    if kind == 'AREA': L.size = size or 1.0
    if kind == 'SPOT' and spot:
        L.spot_size = spot; L.spot_blend = 0.3
    ob = bpy.data.objects.new(name, L); link(ob); ob.location = loc; ob.rotation_euler = rot
    return ob


def aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def camera(lens=35, clip=(0.05, 2000)):
    c = bpy.data.cameras.new('Cam'); c.lens = lens; c.clip_start, c.clip_end = clip
    ob = bpy.data.objects.new('Cam', c); link(ob)
    bpy.context.scene.camera = ob
    tgt = empty('CamTarget')
    tc = ob.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    return ob, tgt


def cam_move(cam, tgt, f0, f1, p0, p1, t0, t1, interp='LINEAR', lens=None):
    key(cam, 'location', f0, Vector(p0), interp); key(cam, 'location', f1, Vector(p1), interp)
    key(tgt, 'location', f0, Vector(t0), interp); key(tgt, 'location', f1, Vector(t1), interp)
    if lens:
        key(cam.data, 'lens', f0, lens[0], interp); key(cam.data, 'lens', f1, lens[1], interp)


def scatter_tris(name, n, region, size, mat, seed=1, face_dir=None):
    """One mesh holding n small random triangles (stars, ash, embers, specks)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    (x0, x1), (y0, y1), (z0, z1) = region
    for i in range(n):
        c = Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1)))
        s = size * rnd.uniform(0.5, 1.3)
        a = rnd.uniform(0, 6.28)
        vs = []
        for k in range(3):
            ang = a + k * 2.094 + rnd.uniform(-0.4, 0.4)
            if face_dir == 'Y':
                off = Vector((math.cos(ang) * s, 0, math.sin(ang) * s))
            else:
                off = Vector((math.cos(ang) * s, math.sin(ang) * s * rnd.uniform(-1, 1), math.sin(ang) * s))
            vs.append(bm.verts.new(c + off))
        bm.faces.new(vs)
    return mesh_from_bm(name, bm, mat)


# ---------------------------------------------------------------- warp card (cut-out puppet)
def warp_card(name, img_path, height, mat, nx=48, ny=48, actions=()):
    """Grid mesh in the XZ plane (faces -Y), bottom centre at origin, UV-mapped to the image.
    actions: list of (shape_key_name, fn(u, v) -> (du, dv) offsets in normalised units)."""
    img = load_img(img_path)
    W, H = img.size
    aspect = W / H
    width = height * aspect
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    verts = [[bm.verts.new(((i / nx - 0.5) * width, 0, j / ny * height)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
            for l in f.loops:
                l[uvl].uv = (l.vert.co.x / width + 0.5, l.vert.co.z / height)
    ob = mesh_from_bm(name, bm, mat)
    if actions:
        ob.shape_key_add(name='Basis')
        for kname, fn in actions:
            kb = ob.shape_key_add(name=kname)
            for v, bv in zip(kb.data, ob.data.vertices):
                u = bv.co.x / width + 0.5; vv = bv.co.z / height
                du, dv = fn(u, vv)
                v.co = Vector((bv.co.x + du * width, bv.co.y, bv.co.z + dv * height))
    ob['aspect'] = aspect
    return ob


def rot_region(pivot, angle, weight_fn, aspect):
    """Return fn(u,v) rotating points about pivot (u,v normalised) by angle*weight. Works in aspect-correct space."""
    px, py = pivot

    def fn(u, v):
        w = weight_fn(u, v)
        if w <= 0: return (0.0, 0.0)
        x = (u - px) * aspect; y = v - py
        a = angle * w
        xr = x * math.cos(a) - y * math.sin(a); yr = x * math.sin(a) + y * math.cos(a)
        return ((xr - x) / aspect, yr - y)
    return fn


def smooth01(x0, x1, x):
    if x1 == x0: return 1.0 if x >= x0 else 0.0
    t = max(0.0, min(1.0, (x - x0) / (x1 - x0)))
    return t * t * (3 - 2 * t)


def key_shape(ob, kname, frame, value, interp='BEZIER'):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    kb = ob.data.shape_keys.key_blocks[kname]; kb.value = value
    kb.keyframe_insert('value', frame=frame)


# ---------------------------------------------------------------- low-poly people
def _limb(name, length, r_top, r_bot, mat, segs=5):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r_bot, radius2=r_top, depth=length)
    for v in bm.verts: v.co.z -= length / 2
    return mesh_from_bm(name, bm, mat)


def _poly(name, pts, mat, y=0.0):
    """Flat polygon in the XZ plane (faces -Y) from (x, z) points."""
    bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, z in pts]; bm.faces.new(vs)
    return mesh_from_bm(name, bm, mat)


def head_rig(name, s=1.0, skin=None, skin_d=None, hair=None, female=False, child=False):
    """Faceted cut-paper head: skull block + jaw block in the shadow tone, an angled face plane in the light tone,
    almond eyes with irises, upper-lid wedges, brow wedges, a nose wedge and a mouth polygon. Root = neck base.
    Expressions are keyed with expr(rig, frame, ...)."""
    R = {}
    root = empty(name); R['root'] = root
    skin = skin or mat_flat(hexc('#bc9685'))
    if skin_d is None:
        c = skin.diffuse_color; skin_d = mat_flat((c[0] * 0.55, c[1] * 0.5, c[2] * 0.5, 1))
    dark = mat_flat(hexc('#1a1210'), emit=0.0); white = mat_flat(hexc('#e6dcc6'), emit=0.35)
    iris_m = mat_flat(hexc('#2a1a12'), emit=0.0)
    chin = 0.06 if (female or child) else 0.092
    ew = 0.04 if child else 0.034
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.086 * s, v.co.y * 0.1 * s + 0.015 * s, v.co.z * 0.102 * s + 0.16 * s))
    cr = mesh_from_bm(name + '_skull', bm, skin_d); cr.parent = root
    bm = bmesh.new()
    top = [(-0.07, -0.06, 0.13), (0.07, -0.06, 0.13), (0.07, 0.05, 0.14), (-0.07, 0.05, 0.14)]
    bot = [(-chin / 2, -0.078, 0.0), (chin / 2, -0.078, 0.0), (chin / 2 * 0.8, -0.02, 0.02), (-chin / 2 * 0.8, -0.02, 0.02)]
    vt = [bm.verts.new(Vector(p) * s) for p in top]; vb = [bm.verts.new(Vector(p) * s) for p in bot]
    bm.faces.new(vt[::-1]); bm.faces.new(vb)
    for i in range(4):
        bm.faces.new((vt[i], vt[(i + 1) % 4], vb[(i + 1) % 4], vb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    jaw = mesh_from_bm(name + '_jaw', bm, skin_d); jaw.parent = root
    hw = chin / 2
    face = _poly(name + '_face', [(-0.064, 0.21), (0.064, 0.21), (0.074, 0.13), (0.058, 0.06), (hw, 0.004), (-hw, 0.004),
                                  (-0.058, 0.06), (-0.074, 0.13)], skin)
    face.parent = root; face.location = (0, -0.089 * s, 0); face.rotation_euler = (math.radians(-6), 0, 0)
    face.scale = (s, s, s); R['face'] = face
    for side, sx in (('L', 1), ('R', -1)):
        ex, ez = sx * 0.034, 0.138
        eye = _poly(f'{name}_eye{side}', [(-ew / 2, 0), (-ew / 6, 0.009), (ew / 6, 0.009), (ew / 2, 0), (ew / 6, -0.008), (-ew / 6, -0.008)], white, y=-0.002)
        eye.parent = face; eye.location = (ex, 0, ez); R['eye' + side] = eye
        ir = _poly(f'{name}_iris{side}', [(0.0068 * math.cos(a * 1.047), 0.0068 * math.sin(a * 1.047)) for a in range(6)], iris_m, y=-0.0045)
        ir.parent = eye; R['iris' + side] = ir
        lid = _poly(f'{name}_lid{side}', [(-ew / 2 - 0.004, 0.003), (ew / 2 + 0.004, 0.003), (ew / 4, 0.014), (-ew / 4, 0.014)], dark, y=-0.0025)
        lid.parent = face; lid.location = (ex, 0, ez); R['lid' + side] = lid
        lash = _poly(f'{name}_lash{side}', [(-ew / 2, 0.001), (0, -0.004), (ew / 2, 0.001), (0, -0.0015)], dark, y=-0.003)
        lash.parent = face; lash.location = (ex, 0, ez); lash.scale = (1, 1, 0.0001); R['lash' + side] = lash
        br = _poly(f'{name}_brow{side}', [(-0.024, -0.004), (0.024, -0.003), (0.022, 0.004), (-0.02, 0.007)], dark, y=-0.003)
        br.parent = face; br.location = (ex, 0, 0.166); R['brow' + side] = br
        bm = bmesh.new()
        ev = [bm.verts.new(Vector(p) * s) for p in ((sx * 0.084, 0.0, 0.15), (sx * 0.084, 0.03, 0.15), (sx * 0.09, 0.015, 0.09))]
        bm.faces.new(ev); e = mesh_from_bm(f'{name}_ear{side}', bm, skin_d); e.parent = root
    bm = bmesh.new()
    nv = [bm.verts.new(p) for p in ((0, 0, 0.15), (-0.014, 0, 0.082), (0.014, 0, 0.082), (0, -0.026, 0.09))]
    for f in ((0, 1, 3), (0, 3, 2), (1, 2, 3)): bm.faces.new([nv[i] for i in f])
    nose = mesh_from_bm(name + '_nose', bm, skin); nose.parent = face
    mo = _poly(name + '_mouth', [(-0.02, 0), (-0.01, 0.012), (0.01, 0.012), (0.02, 0), (0.012, -0.016), (-0.012, -0.016)], dark, y=-0.002)
    mo.parent = face; mo.location = (0, 0, 0.052); mo.scale = (1, 1, 0.18); R['mouth'] = mo
    if hair:
        slabs = [(-0.05, 0.03, 0.245, 0.11, 0.2, 0.05, 20), (0.045, 0.03, 0.25, 0.12, 0.2, 0.05, -18), (0, 0.06, 0.26, 0.12, 0.16, 0.05, 0),
                 (-0.088, 0.03, 0.18, 0.03, 0.17, 0.12, 0), (0.088, 0.03, 0.18, 0.03, 0.17, 0.12, 0)]
        if female:
            slabs += [(-0.09, 0.05, 0.08, 0.035, 0.15, 0.24, 6), (0.09, 0.05, 0.08, 0.035, 0.15, 0.24, -6), (0, 0.11, 0.1, 0.16, 0.05, 0.3, 0)]
        for i, (x, y, z, w, d, h, ry) in enumerate(slabs):
            hb = box(f'{name}_hair{i}', (w * s, d * s, h * s), (x * s, y * s, z * s), hair, rot=(0, math.radians(ry), 0)); hb.parent = root
    return R


def expr(R, frame, eye=1.0, brow=0.0, mouth=0.0, look=(0.0, 0.0), interp='BEZIER'):
    """Key an expression. eye: 0 closed .. 1 normal .. 1.5 wide; brow: +1 fear (inner ends up), -1 anger; mouth 0..1."""
    for side, sx in (('L', 1), ('R', -1)):
        e = R['eye' + side]
        e.scale = (1, 1, max(0.0001, eye if eye > 0.15 else 0.0001)); key(e, 'scale', frame, None, interp)
        ir = R['iris' + side]
        k = 0.72 if eye > 1.2 else 1.0
        ir.scale = (k, 1, k / max(0.2, e.scale.z) if eye > 0.15 else 1); key(ir, 'scale', frame, None, interp)
        ir.location = (look[0] * 0.008, 0, look[1] * 0.004 / max(0.3, e.scale.z)); key(ir, 'location', frame, None, interp)
        ls = R['lash' + side]; ls.scale = (1, 1, 1 if eye <= 0.15 else 0.0001); key(ls, 'scale', frame, None, interp)
        ld = R['lid' + side]; ld.location.z = 0.138 + (0.006 * (eye - 1) if eye > 0.15 else -0.004)
        ld.scale = (1, 1, 0.0001 if eye <= 0.15 else 1); key(ld, 'location', frame, None, interp); key(ld, 'scale', frame, None, interp)
        b = R['brow' + side]
        b.rotation_euler = (0, sx * math.radians(17) * brow, 0); b.location.z = 0.166 + 0.009 * max(0, brow) - 0.004 * max(0, -brow)
        key(b, 'rotation_euler', frame, None, interp); key(b, 'location', frame, None, interp)
    m = R['mouth']; m.scale = (1 - 0.3 * mouth, 1, 0.15 + 0.95 * mouth); key(m, 'scale', frame, None, interp)


def person(name, mat, height=1.75, build=1.0, female=False, hair_mat=None, skin_mat=None, child=False):
    """Low-poly cut-out person. Faces -Y. Returns dict of parts; root at hip height (z=0 at feet)."""
    s = height / 1.75
    P = {}
    root = empty(name + '_root'); P['root'] = root
    hip = empty(name + '_hip'); hip.parent = root; hip.location = (0, 0, 0.95 * s); P['hip'] = hip
    # torso: tapered box from hip upward
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    tw = (0.34 if female else 0.40) * build * s; td = 0.22 * s; th = 0.58 * s
    for v in bm.verts:
        top = v.co.z > 0
        wx = tw * (0.5 if top else (0.46 if female else 0.36))
        v.co = Vector((math.copysign(wx, v.co.x), v.co.y * td, (v.co.z + 0.5) * th))
    torso = mesh_from_bm(name + '_torso', bm, mat); torso.parent = hip; P['torso'] = torso
    neck = empty(name + '_neck'); neck.parent = torso; neck.location = (0, 0, th + 0.02 * s); P['neck'] = neck
    rig = head_rig(name + '_h', s=s * (1.12 if child else 1.0), skin=skin_mat or mat, hair=hair_mat, female=female, child=child)
    rig['root'].parent = neck; P['head'] = rig['root']; P['rig'] = rig
    sh = tw * 0.5
    for side, sx in (('L', 1), ('R', -1)):
        ua = _limb(f'{name}_uarm{side}', 0.30 * s, 0.055 * s, 0.045 * s, mat); ua.parent = torso
        ua.location = (sx * (sh + 0.03 * s), 0, th - 0.04 * s); P['uarm' + side] = ua
        fa = _limb(f'{name}_farm{side}', 0.30 * s, 0.045 * s, 0.03 * s, skin_mat or mat); fa.parent = ua
        fa.location = (0, 0, -0.30 * s); P['farm' + side] = fa
        th_ = _limb(f'{name}_thigh{side}', 0.46 * s, 0.085 * s, 0.06 * s, mat); th_.parent = hip
        th_.location = (sx * 0.10 * s * build, 0, 0); P['thigh' + side] = th_
        sn = _limb(f'{name}_shin{side}', 0.47 * s, 0.06 * s, 0.04 * s, mat); sn.parent = th_
        sn.location = (0, 0, -0.46 * s); P['shin' + side] = sn
        ft = box(f'{name}_foot{side}', (0.09 * s, 0.22 * s, 0.07 * s), (0, -0.06 * s, -0.47 * s), mat); ft.parent = sn
    return P


def pose(P, frame, interp='BEZIER', **rots):
    """rots: part=(rx, ry, rz) in degrees."""
    for part, r in rots.items():
        ob = P[part]
        ob.rotation_euler = Euler([math.radians(a) for a in r])
        key(ob, 'rotation_euler', frame, None, interp)


def run_cycle(P, f0, f1, speed=1.2, phase=0.0, lean=18, step=2, carry=False):
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / 30.0
        p = 2 * math.pi * speed * t + phase
        s = math.sin(p)
        pose(P, f, 'LINEAR',
             torso=(lean, 0, 3 * s), neck=(-lean * 0.6, 0, -3 * s),
             thighL=(-45 * s - 5, 0, 0), thighR=(45 * s - 5, 0, 0),
             shinL=(max(0, 70 * math.sin(p + 1.4)) + 5, 0, 0), shinR=(max(0, 70 * math.sin(p + 1.4 + math.pi)) + 5, 0, 0),
             uarmL=((-60 if carry else 45 * s), 0, 6), uarmR=((-60 if carry else -45 * s), 0, -6),
             farmL=((-70 if carry else -60), 0, 0), farmR=((-70 if carry else -60), 0, 0))
        P['hip'].location.z = P['hip'].location.z  # keep
        P['root'].location.z = 0.05 * abs(math.cos(p))
        key(P['root'], 'location', f, None, 'LINEAR', index=2)
