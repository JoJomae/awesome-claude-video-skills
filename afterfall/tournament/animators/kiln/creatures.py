"""Rigged low-poly AFTERFALL creatures, built by hand from primitives (no sheet pixels).

Rig model: FK chains of joint empties. Every joint empty is aligned with the creature's body frame at rest
(forward = -Y, up = +Z, side = X), so animation is plain Euler offsets in body axes:
  rx < 0 lifts a forward-pointing chain, rz > 0 swings a forward-pointing chain toward +X.
Each bone is a faceted tapered prism parented to its joint. Root empty carries world placement.
"""
import math, random
import bpy, bmesh
from mathutils import Vector, Euler, Quaternion
from kiln_lib import *
from kiln_lib import _nt


# ---------------------------------------------------------------- rig primitives
def bone_mesh(name, d, r0, r1, mat, sides=6, sx=1.0, sy=1.0, jit=0.0, seed=0):
    """Prism from the origin along vector d (parent frame), radius r0 -> r1, cross-section scaled (sx wide, sy tall)."""
    L = d.length
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r1, radius2=r0, depth=L)
    for v in bm.verts:
        v.co.z -= L / 2
        f = 1 + (rnd.uniform(-jit, jit) if jit else 0)
        v.co.x *= sx * f; v.co.y *= sy * f
    ob = mesh_from_bm(name, bm, mat)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def chain(name, parent, pts, radii, mat, sides=6, sx=1.0, sy=1.0, jit=0.08, seed=0, base=None):
    """FK chain through points given in the parent's (body-aligned) frame. Returns list of joint empties
    (one per bone; joint i sits at pts[i]). The bone meshes are children of their joint."""
    joints = []
    prev = parent
    origin = Vector(pts[0])
    for i in range(len(pts) - 1):
        j = empty(f'{name}_j{i}')
        j.parent = prev
        p = Vector(pts[i]); q = Vector(pts[i + 1])
        j.location = (p - (Vector(pts[i - 1]) if i > 0 else Vector((0, 0, 0)))) if i > 0 else p
        r0 = radii[i]; r1 = radii[i + 1]
        b = bone_mesh(f'{name}_b{i}', q - p, r0, r1, mat, sides, sx, sy, jit, seed + i)
        b.parent = j
        joints.append(j)
        prev = j
    tip = empty(f'{name}_tip'); tip.parent = prev; tip.location = Vector(pts[-1]) - Vector(pts[-2])
    joints.append(tip)
    return joints


def blob(name, parent, loc, size, mat, sub=1, jit=0.15, seed=0, rot=(0, 0, 0)):
    rnd = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        f = 1 + rnd.uniform(-jit, jit)
        v.co = Vector((v.co.x * size[0] * f, v.co.y * size[1] * f, v.co.z * size[2] * f))
    ob = mesh_from_bm(name, bm, mat); ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    return ob


def spike(name, parent, loc, d, r, mat, sides=4, seed=0):
    """Cone from loc pointing along d (parent frame)."""
    ob = bone_mesh(name, Vector(d), r, 0.0, mat, sides, jit=0.15, seed=seed)
    ob.parent = parent; ob.location = loc
    return ob


def shard(name, parent, loc, w, h, mat, tilt=(0, 0, 0)):
    """Flat hanging hide/fur shard: a thin triangle pointing down (parent frame)."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-w / 2, 0, 0), (w / 2, 0, 0), (w * 0.1, 0, -h))]
    bm.faces.new(vs)
    ob = mesh_from_bm(name, bm, mat); ob.parent = parent; ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in tilt]
    return ob


def rk(ob, f, rx=0.0, ry=0.0, rz=0.0, interp='BEZIER'):
    ob.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    key(ob, 'rotation_euler', f, None, interp)


def eye(name, parent, loc, r=0.04, strength=8.0):
    m = mat_emit(hexc('#ffb02e'), strength, name='eye')
    return blob(name, parent, loc, (r, r, r), m, sub=1, jit=0.0)


def crystal_mat():
    m = bpy.data.materials.new('crystal'); nt, out = _nt(m)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = hexc('#dfe8ea')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = hexc('#cfdde2'); em.inputs[1].default_value = 0.45
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = hexc('#c1cbc4')
    mx2 = nt.nodes.new('ShaderNodeMixShader'); mx2.inputs[0].default_value = 0.35
    nt.links.new(mx.outputs[0], mx2.inputs[1]); nt.links.new(d.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs[0])
    return m


def glow_mat(col, strength, name='glow'):
    """Translucent glowing membrane: bright through the middle, darker rim (layer weight)."""
    m = bpy.data.materials.new(name); nt, out = _nt(m)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.45
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = col
    ramp.color_ramp.elements[1].color = hexc('#5a3a14'); ramp.color_ramp.elements[1].position = 0.85
    nt.links.new(lw.outputs['Facing'], ramp.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = strength; em.name = 'pulse'
    nt.links.new(ramp.outputs[0], em.inputs[0])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.82
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def gait(legs, f0, f1, period, amp=22, lift=30, step=2, offset=0.0):
    """legs: list of (joints, phase, kind). kind 'fore' bends the 2nd joint backward-up when lifting,
    'hind' bends forward (reverse joint). Joint 0 swings fore/aft about body X."""
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / 30.0
        for joints, ph, kind in legs:
            p = 2 * math.pi * (t / period + ph) + offset
            s = math.sin(p)
            up = max(0.0, math.cos(p))  # swinging forward -> lifted
            rk(joints[0], f, -amp * s, 0, 0, 'LINEAR')
            if len(joints) > 2:
                rk(joints[1], f, (lift if kind == 'fore' else -lift) * up, 0, 0, 'LINEAR')
            if len(joints) > 3:
                rk(joints[2], f, (-lift * 0.7 if kind == 'fore' else lift * 0.9) * up, 0, 0, 'LINEAR')


# ---------------------------------------------------------------- THE GLASSBACK
def glassback(name='gb', seed=1):
    rnd = random.Random(seed)
    R = {}
    stone = mat_flat(hexc('#55565c')); stone_d = mat_flat(hexc('#3a3b40')); belly = mat_flat(hexc('#6b5646'))
    claw = mat_flat(hexc('#cfc6b2')); tongue = mat_flat(hexc('#a85a5c')); cry = crystal_mat()
    root = empty(name); R['root'] = root
    pel = empty(name + '_pelvis'); pel.parent = root; pel.location = (0, 0, 0.78); R['pelvis'] = pel
    body = chain(name + '_body', pel, [(0, 0, 0), (0, -1.25, 0.06), (0, -2.35, 0.12), (0, -2.95, 0.3)],
                 [0.66, 0.7, 0.5, 0.4], stone, sides=7, sx=1.3, sy=0.85, seed=seed)
    R['chest'], R['neck'] = body[1], body[2]
    head = empty(name + '_head'); head.parent = body[3]; R['head'] = head
    bone_mesh(name + '_skull', Vector((0, -1.15, -0.14)), 0.44, 0.12, stone, 5, 1.2, 0.62, 0.12, seed).parent = head
    blob(name + '_brow', head, (0, -0.25, 0.12), (0.3, 0.3, 0.12), stone_d, sub=1, seed=seed)
    jaw = empty(name + '_jaw'); jaw.parent = head; jaw.location = (0, 0, -0.14); R['jaw'] = jaw
    bone_mesh(name + '_jawb', Vector((0, -0.85, -0.08)), 0.3, 0.08, belly, 5, 1.05, 0.45, 0.1, seed + 3).parent = jaw
    for i in range(6):
        for sx in (-1, 1):
            spike(f'{name}_tooth{i}{sx}', head, (sx * (0.2 - i * 0.025), -0.3 - i * 0.11, -0.16), (0, 0, -0.08), 0.025, claw, 3)
    for sx in (-1, 1):
        eye(f'{name}_eye{sx}', head, (sx * 0.24, -0.32, 0.07), 0.045)
    tg = empty(name + '_tongue'); tg.parent = jaw; tg.location = (0, -0.8, 0.0); R['tongue'] = tg
    for sx in (-1, 1):
        spike(f'{name}_tg{sx}', tg, (0, 0, 0), (sx * 0.08, -0.55, -0.1), 0.022, tongue, 3)
    tg.scale = (1, 0.02, 1)
    tail = chain(name + '_tail', pel, [(0, 0.2, 0), (0, 1.0, -0.05), (0, 1.8, -0.15), (0, 2.6, -0.25), (0, 3.3, -0.3),
                                       (0, 3.9, -0.28), (0, 4.4, -0.1), (0, 4.75, 0.25)],
                 [0.6, 0.5, 0.4, 0.31, 0.22, 0.14, 0.07, 0.02], stone, sides=6, sx=1.1, sy=0.9, seed=seed + 10)
    R['tail'] = tail
    # crystal plates: irregular translucent rows along back and tail
    for ji, (j, n, hmax) in enumerate(((pel, 5, 1.0), (body[1], 6, 1.15), (body[2], 3, 0.55))):
        for k in range(n):
            y = -k * 0.22 - (0.0 if ji == 0 else 0.05)
            for sx in (-1, 1) if k % 2 == 0 else (0,):
                h = hmax * rnd.uniform(0.55, 1.0)
                spike(f'{name}_cr{ji}{k}{sx}', j, (sx * rnd.uniform(0.15, 0.35), y, 0.45),
                      (sx * 0.15 + rnd.uniform(-.1, .1), 0.35 * h, h), rnd.uniform(0.12, 0.22), cry, rnd.choice((4, 5)), seed=k)
    for i, j in enumerate(tail[:-2]):
        h = 0.7 * (1 - i / 7) + 0.15
        spike(f'{name}_tsp{i}', j, (0, 0.25, 0.25 - i * 0.02), (0, 0.35 * h, h), 0.1 * (1 - i / 9) + 0.03, cry, 4, seed=i)
    # legs: splayed lizard posture
    legs = []
    for side in (-1, 1):
        for (jt, y0, kind, ph) in ((body[1], -0.75, 'fore', 0.0 if side > 0 else 0.5), (pel, -0.1, 'hind', 0.5 if side > 0 else 0.0)):
            pts = [(side * 0.62, y0, -0.05), (side * 1.12, y0 - 0.1, -0.32), (side * 1.18, y0 - 0.25, -0.7), (side * 1.25, y0 - 0.45, -0.78)]
            lj = chain(f'{name}_leg{side}{kind}', jt, pts, [0.3, 0.24, 0.16, 0.1], stone_d, sides=5, seed=seed + 20)
            for c in range(3):
                spike(f'{name}_claw{side}{kind}{c}', lj[2], ((c - 1) * 0.08, -0.2, -0.05), ((c - 1) * 0.06, -0.22, -0.06), 0.035, claw, 3)
            legs.append((lj, ph, kind))
    R['legs'] = legs
    return R


# ---------------------------------------------------------------- THE WEEPING MOTHER
def mother(name='wm', seed=2):
    rnd = random.Random(seed)
    R = {}
    hide = [mat_flat(hexc(h)) for h in ('#4b3a34', '#3a2c28', '#5a4840')]
    bone = mat_flat(hexc('#cbbfa8')); fung = [mat_flat(hexc(h)) for h in ('#cdbca2', '#b7a68e', '#e0d2b8')]
    muzzle = mat_flat(hexc('#8a7364'))
    root = empty(name); R['root'] = root
    pel = empty(name + '_pelvis'); pel.parent = root; pel.location = (0, 1.0, 1.55); R['pelvis'] = pel
    sp = chain(name + '_spine', pel, [(0, 0, 0), (0, -0.85, 0.95), (0, -1.6, 0.8), (0, -2.0, 0.55)],
               [0.55, 0.9, 0.72, 0.45], hide[0], sides=7, sx=1.05, sy=1.15, seed=seed)
    R['hump'], R['shoulder'], R['neck'] = sp[0], sp[1], sp[2]
    head = empty(name + '_head'); head.parent = sp[3]; R['head'] = head
    bone_mesh(name + '_skull', Vector((0, -0.75, -0.18)), 0.36, 0.14, muzzle, 5, 1.0, 0.8, 0.12, seed).parent = head
    blob(name + '_crown', head, (0, -0.1, 0.12), (0.34, 0.3, 0.24), hide[1], sub=1, seed=seed)
    for sx in (-1, 1):
        spike(f'{name}_ear{sx}', head, (sx * 0.22, 0.0, 0.25), (sx * 0.08, 0.05, 0.22), 0.08, hide[1], 3)
        eye(f'{name}_eye{sx}', head, (sx * 0.17, -0.42, 0.06), 0.04, 10)
    # upper fangs
    for i in range(5):
        for sx in (-1, 1):
            spike(f'{name}_uf{i}{sx}', head, (sx * (0.15 - i * 0.025), -0.35 - i * 0.09, -0.2), (0, -0.02, -0.18 - (0.1 if i == 1 else 0)), 0.03, bone, 3)
    # segmented jaw: two mandible halves + a chin plate, each a jointed piece with its own fangs
    jaws = []
    for sx in (-1, 1):
        jj = empty(f'{name}_mand{sx}'); jj.parent = head; jj.location = (sx * 0.14, -0.05, -0.2)
        bone_mesh(f'{name}_mandb{sx}', Vector((sx * 0.02, -0.68, -0.18)), 0.12, 0.05, muzzle, 4, 1.0, 0.8, 0.1, seed).parent = jj
        for i in range(4):
            spike(f'{name}_lf{sx}{i}', jj, (sx * 0.02, -0.25 - i * 0.12, -0.04 - i * 0.04), (0, 0, 0.2 + (0.08 if i == 0 else 0)), 0.028, bone, 3)
        jaws.append((jj, sx))
    chin = empty(name + '_chin'); chin.parent = head; chin.location = (0, -0.1, -0.28)
    bone_mesh(name + '_chinb', Vector((0, -0.55, -0.2)), 0.1, 0.04, hide[2], 4, seed=seed).parent = chin
    R['jaws'] = jaws; R['chin'] = chin
    # long forelimbs, shorter hind legs
    legs = []
    for side in (-1, 1):
        fl = chain(f'{name}_arm{side}', sp[1], [(side * 0.62, 0.05, -0.15), (side * 0.78, -0.45, -1.25), (side * 0.72, -0.85, -2.25),
                                                (side * 0.72, -1.1, -2.42)], [0.33, 0.24, 0.16, 0.12], hide[2], sides=6, seed=seed + 5)
        for c in range(4):
            spike(f'{name}_claw{side}{c}', fl[2], ((c - 1.5) * 0.08, -0.2, -0.12), ((c - 1.5) * 0.05, -0.45, -0.12), 0.035, bone, 3)
        hl = chain(f'{name}_hleg{side}', pel, [(side * 0.45, 0.05, -0.1), (side * 0.5, -0.35, -0.85), (side * 0.5, 0.15, -1.3),
                                                (side * 0.5, -0.15, -1.52)], [0.36, 0.24, 0.16, 0.12], hide[0], sides=6, seed=seed + 7)
        legs.append((fl, 0.0 if side > 0 else 0.5, 'fore')); legs.append((hl, 0.5 if side > 0 else 0.0, 'hind'))
    R['legs'] = legs
    # matted hide: hanging shards on spine joints (sway with the body); a few on their own sway joints
    sways = []
    for ji, j in enumerate(sp[:3]):
        for k in range(22):
            a = rnd.uniform(0, 2 * math.pi)
            r = (0.6, 0.85, 0.7)[ji]
            loc = (math.cos(a) * r * 0.95, rnd.uniform(-0.75, 0.0), math.sin(a) * r * 0.9 - 0.05)
            if loc[2] > 0.55 * r and ji == 1: continue
            holder = j
            if k % 5 == 0:
                holder = empty(f'{name}_sw{ji}{k}'); holder.parent = j; holder.location = loc; loc = (0, 0, 0); sways.append(holder)
            shard(f'{name}_fur{ji}{k}', holder, loc, rnd.uniform(0.15, 0.3), rnd.uniform(0.35, 0.8), rnd.choice(hide),
                  (rnd.uniform(-15, 15), 0, math.degrees(a) + 90))
    R['sways'] = sways
    # shelf fungus on the chest and along the hump
    for k in range(16):
        on_hump = k < 9
        j = sp[0] if on_hump else sp[1]
        loc = ((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.8, -0.1), rnd.uniform(0.55, 0.85)) if on_hump else
               (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.6, -0.2), rnd.uniform(-0.75, -0.35)))
        s = rnd.uniform(0.12, 0.24)
        cone(f'{name}_fg{k}', s, s * 0.85, s * 0.3, 6, rnd.choice(fung), loc,
             (rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 0)).parent = j
    return R


# ---------------------------------------------------------------- THE LANTERN WIDOW
def widow(name='lw', seed=3):
    rnd = random.Random(seed)
    R = {}
    dark = mat_flat(hexc('#3a3330')); leg = mat_flat(hexc('#6a5a4c')); leg2 = mat_flat(hexc('#57493e'))
    root = empty(name); R['root'] = root
    ceph = blob(name + '_ceph', root, (0, 0, 0), (0.55, 0.72, 0.3), dark, sub=1, jit=0.1, seed=seed)
    R['ceph'] = ceph
    for i in range(8):  # eye cluster
        x = (i % 4 - 1.5) * 0.09; z = 0.17 + (0.06 if i < 4 else 0.0)
        eye(f'{name}_eye{i}', root, (x, -0.62 + (0.05 if i < 4 else 0), z), 0.032 if i in (1, 2) else 0.024, 10)
    for sx in (-1, 1):
        spike(f'{name}_fang{sx}', root, (sx * 0.1, -0.66, -0.05), (sx * 0.03, -0.12, -0.32), 0.06, dark, 4)
    ab = empty(name + '_abd'); ab.parent = root; ab.location = (0, 0.55, 0.25); R['abd'] = ab
    gm = glow_mat(hexc('#ffc040'), 2.0, name='abdomen'); R['abd_mat'] = gm
    shell = blob(name + '_shell', ab, (0, 0.85, 0.45), (0.95, 1.15, 1.0), gm, sub=2, jit=0.04, seed=seed)
    R['shell'] = shell
    orb_m = mat_emit(hexc('#ffd060'), 6.0, name='orb'); R['orb_mat'] = orb_m
    for k in range(7):
        blob(f'{name}_orb{k}', ab, (rnd.uniform(-0.45, 0.45), 0.85 + rnd.uniform(-0.55, 0.55), 0.45 + rnd.uniform(-0.45, 0.45)),
             (0.2, 0.2, 0.2), orb_m, sub=1, jit=0.1, seed=k)
    # dark branching veins over the membrane (chords along meridians)
    vein = mat_flat(hexc('#2a1d14'))
    c = Vector((0, 0.85, 0.45))
    for m_ in range(9):
        a = m_ / 9 * 2 * math.pi + rnd.uniform(-.2, .2)
        prev = None
        for k in range(7):
            th = (k / 6) * math.pi * 0.95 + 0.05
            p = c + Vector((math.sin(th) * math.cos(a) * 0.98, -math.cos(th) * 1.18, math.sin(th) * math.sin(a) * 1.03))
            if prev is not None:
                b = bone_mesh(f'{name}_vein{m_}{k}', p - prev, 0.025, 0.02, vein, 3); b.parent = ab; b.location = prev
            prev = p
    # eight branch-like legs: coxa, femur (knee high), tibia, tarsus
    legs = []
    for side in (-1, 1):
        for i, a in enumerate((58, 22, -14, -48)):
            ar = math.radians(a)
            d = Vector((side * math.cos(ar), -math.sin(ar), 0))
            pts = [d * 0.42 + Vector((0, 0, 0.02)), d * 1.35 + Vector((0, 0, 1.05)), d * 2.55 + Vector((0, 0, 0.45)),
                   d * 3.05 + Vector((0, 0, -1.05)), d * 3.15 + Vector((0, 0, -1.6))]
            lj = chain(f'{name}_leg{side}{i}', root, [tuple(p) for p in pts], [0.11, 0.09, 0.07, 0.045, 0.015],
                       leg if i % 2 else leg2, sides=5, jit=0.15, seed=seed + i)
            for k in range(3):  # thorns
                spike(f'{name}_th{side}{i}{k}', lj[1], tuple((pts[2] - pts[1]) * (0.3 + 0.25 * k)), (side * 0.05, 0, 0.16), 0.025, dark, 3)
            legs.append(lj)
    R['legs'] = legs
    return R


# ---------------------------------------------------------------- THE HOLLOW STAG
def antler(name, parent, base, d, length, depth, mat, rnd, r=0.06):
    tip = Vector(base) + Vector(d).normalized() * length
    b = bone_mesh(name, tip - Vector(base), r, r * 0.6, mat, 5, jit=0.1); b.parent = parent; b.location = base
    if depth > 0:
        for k in range(2 if depth > 1 else 3):
            t = 0.45 + 0.4 * k / 2
            p = Vector(base) + (tip - Vector(base)) * t
            nd = Vector(d).normalized() + Vector((rnd.uniform(-.6, .6), rnd.uniform(-.7, .3), rnd.uniform(0.2, 0.9)))
            antler(f'{name}_{k}', parent, tuple(p), tuple(nd), length * rnd.uniform(0.45, 0.6), depth - 1, mat, rnd, r * 0.65)
        antler(f'{name}_c', parent, tuple(tip), tuple(Vector(d).normalized() + Vector((0, 0.1, 0.4))), length * 0.5, depth - 1, mat, rnd, r * 0.6)


def stag(name='hs', seed=4):
    rnd = random.Random(seed)
    R = {}
    hide = [mat_flat(hexc(h)) for h in ('#3b2a24', '#4d3a32', '#6e655c', '#857a6e')]
    bone = mat_flat(hexc('#cfc4ae')); bone_d = mat_flat(hexc('#8f8676')); legm = mat_flat(hexc('#3a2c26'))
    ant = mat_flat(hexc('#6a5240')); socket = mat_flat(hexc('#0e0b0a'))
    root = empty(name); R['root'] = root
    pel = empty(name + '_pelvis'); pel.parent = root; pel.location = (0, 0.75, 1.85); R['pelvis'] = pel
    blob(name + '_haunch', pel, (0, 0.05, -0.05), (0.32, 0.42, 0.36), hide[0], sub=1, seed=seed)
    sp = chain(name + '_spine', pel, [(0, 0, 0.2), (0, -1.35, 0.32), (0, -1.5, 0.45), (0, -1.75, 0.95), (0, -1.9, 1.25)],
               [0.12, 0.12, 0.2, 0.15, 0.12], hide[1], sides=5, seed=seed)
    R['withers'], R['neck'], R['neck2'] = sp[1], sp[2], sp[3]
    blob(name + '_shoulder', sp[1], (0, 0.05, -0.25), (0.3, 0.35, 0.38), hide[0], sub=1, seed=seed + 1)
    head = empty(name + '_head'); head.parent = sp[4]; R['head'] = head
    bone_mesh(name + '_skull', Vector((0, -0.78, -0.35)), 0.17, 0.05, bone, 5, 1.0, 1.1, 0.1, seed).parent = head
    blob(name + '_cranium', head, (0, -0.08, 0.02), (0.16, 0.18, 0.15), bone, sub=1, seed=seed)
    bone_mesh(name + '_skullj', Vector((0, -0.6, -0.36)), 0.08, 0.03, bone_d, 4).parent = head
    for sx in (-1, 1):
        blob(f'{name}_sock{sx}', head, (sx * 0.12, -0.22, -0.02), (0.06, 0.06, 0.05), socket, sub=1, jit=0)
        eye(f'{name}_eye{sx}', head, (sx * 0.135, -0.24, -0.02), 0.03, 12)
        spike(f'{name}_ear{sx}', head, (sx * 0.15, 0.02, 0.08), (sx * 0.28, 0.05, 0.08), 0.06, hide[1], 3)
        antler(f'{name}_ant{sx}', head, (sx * 0.1, 0.0, 0.13), (sx * 0.6, 0.3, 1.0), 0.95, 3, ant, rnd, 0.07)
    # hollow ribcage: arched ribs left and right, open in the middle, amber core inside
    for k in range(7):
        y = -0.15 - k * 0.17
        for sx in (-1, 1):
            pts = [Vector((sx * 0.08, y, 0.28)), Vector((sx * 0.34, y, 0.05)), Vector((sx * 0.4, y - 0.02, -0.3)),
                   Vector((sx * 0.3, y - 0.05, -0.6)), Vector((sx * 0.08, y - 0.08, -0.75))]
            for i in range(4):
                b = bone_mesh(f'{name}_rib{k}{sx}{i}', pts[i + 1] - pts[i], 0.035, 0.03, bone, 4); b.parent = sp[0]; b.location = pts[i]
    bone_mesh(name + '_sternum', Vector((0, -1.15, 0.05)), 0.05, 0.04, bone_d, 4).parent = sp[0]
    core_m = mat_emit(hexc('#ffa82a'), 5.0, name='core'); R['core_mat'] = core_m
    for k in range(6):
        blob(f'{name}_core{k}', sp[0], (rnd.uniform(-0.12, 0.12), -0.35 - k * 0.12, rnd.uniform(-0.4, -0.05)),
             (0.12, 0.12, 0.12), core_m, sub=1, jit=0.2, seed=k)
    # torn, layered hide hanging in strips from the spine (leaves the ribs exposed mid-body)
    sways = []
    for k in range(26):
        y = rnd.uniform(-1.3, 0.3)
        mid = -1.0 < y < -0.3
        for sx in (-1, 1):
            if mid and rnd.random() < 0.6: continue
            h = rnd.uniform(0.4, 0.95)
            holder = empty(f'{name}_hs{k}{sx}'); holder.parent = sp[0] if y < 0 else pel
            holder.location = (sx * 0.22, y if y < 0 else y - 0.0, 0.3)
            shard(f'{name}_strip{k}{sx}', holder, (0, 0, 0), rnd.uniform(0.14, 0.26), h, rnd.choice(hide), (0, sx * rnd.uniform(15, 30), 0))
            sways.append(holder)
    R['sways'] = sways
    # fibrous tendrils along the back
    tendrils = []
    for k in range(6):
        y = -0.1 - k * 0.22; sx = 1 if k % 2 else -1
        base = Vector((sx * 0.08, y, 0.3))
        pts = [base, base + Vector((sx * 0.06, 0.15, 0.3)), base + Vector((sx * 0.12, 0.35, 0.55)), base + Vector((sx * 0.16, 0.62, 0.68))]
        tj = chain(f'{name}_ten{k}', sp[0], [tuple(p) for p in pts], [0.03, 0.025, 0.018, 0.005], hide[3], sides=4, seed=k)
        tendrils.append(tj)
    R['tendrils'] = tendrils
    # long legs; hind legs reverse-jointed at the hock
    legs = []
    for side in (-1, 1):
        fl = chain(f'{name}_fleg{side}', sp[1], [(side * 0.2, 0.0, -0.25), (side * 0.2, 0.1, -0.85), (side * 0.2, 0.0, -1.5),
                                                  (side * 0.2, 0.05, -2.0), (side * 0.2, -0.08, -2.15)], [0.1, 0.07, 0.05, 0.045, 0.05], legm, sides=5, seed=side)
        hl = chain(f'{name}_hleg{side}', pel, [(side * 0.22, 0.0, -0.1), (side * 0.22, -0.3, -0.75), (side * 0.22, 0.25, -1.2),
                                                (side * 0.22, 0.12, -1.75), (side * 0.22, 0.0, -1.85)], [0.13, 0.08, 0.055, 0.045, 0.05], legm, sides=5, seed=side + 3)
        legs.append((fl, 0.0 if side > 0 else 0.5, 'fore')); legs.append((hl, 0.25 if side > 0 else 0.75, 'hind'))
    R['legs'] = legs
    return R


def sway(obs, f0, f1, amp=8, period=1.6, step=3, axis='y', seed=0):
    rnd = random.Random(seed)
    for i, o in enumerate(obs):
        ph = rnd.uniform(0, 6.28)
        base = Euler(o.rotation_euler)
        for f in range(f0, f1 + 1, step):
            a = math.radians(amp) * math.sin(2 * math.pi * (f - f0) / 30 / period + ph)
            e = Euler(base)
            if axis == 'y': e.y += a
            else: e.x += a
            o.rotation_euler = e; key(o, 'rotation_euler', f, None, 'LINEAR')
