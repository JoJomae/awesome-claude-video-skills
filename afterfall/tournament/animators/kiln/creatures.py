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


def stride_speed(leg_len, amp, period, duty=0.6):
    """Body speed (m/s) that keeps a stance foot planted: the foot sweeps 2*L*sin(amp) during the stance."""
    return 2 * leg_len * math.sin(math.radians(amp)) / (duty * period)


def gait(legs, f0, f1, period, amp=22, lift=30, step=2, duty=0.6, settle=8):
    """legs: list of (joints, phase, kind). Swing (1-duty of the cycle): the leg eases back-to-front with the
    knee lifted. Stance (duty): the hip angle sweeps front-to-back at a constant rate, so with the body moving at
    stride_speed() the foot stays planted. 'fore' bends the 2nd joint back, 'hind' forward (reverse joint).
    After f1 the legs settle to rest over `settle` frames."""
    sw = 1 - duty
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / 30.0
        for joints, ph, kind in legs:
            u = (t / period + ph) % 1.0
            if u < sw:
                k = u / sw; s = -1 + 2 * (k * k * (3 - 2 * k)); up = math.sin(math.pi * k)
            else:
                s = 1 - 2 * (u - sw) / duty; up = 0.0
            rk(joints[0], f, -amp * s, 0, 0, 'LINEAR')
            if len(joints) > 2:
                rk(joints[1], f, (lift if kind == 'fore' else -lift) * up, 0, 0, 'LINEAR')
            if len(joints) > 3:
                rk(joints[2], f, (-lift * 0.7 if kind == 'fore' else lift * 0.9) * up, 0, 0, 'LINEAR')
    if settle:
        for joints, ph, kind in legs:
            for j in joints[:-1]:
                rk(j, f1 + settle, 0, 0, 0)


# ---------------------------------------------------------------- THE GLASSBACK
def glassback(name='gb', seed=1):
    """Thick, low-slung armoured monitor lizard: charcoal/slate scaled body, graded fractured crystal plates,
    heavy spiked tail, powerful clawed limbs, forked tongue, small amber eyes."""
    rnd = random.Random(seed)
    R = {}
    stone = mat_flat(hexc('#565b62')); stone_d = mat_flat(hexc('#33363c')); slate = mat_flat(hexc('#454a52'))
    belly = mat_flat(hexc('#6a625a')); claw = mat_flat(hexc('#d4ccb8')); tongue = mat_flat(hexc('#a85a5c'))
    cry = crystal_mat()
    root = empty(name); R['root'] = root
    pel = empty(name + '_pelvis'); pel.parent = root; pel.location = (0, 0, 0.98); R['pelvis'] = pel
    body = chain(name + '_body', pel, [(0, 0, 0), (0, -1.3, 0.08), (0, -2.35, 0.12), (0, -2.9, 0.3)],
                 [0.92, 0.98, 0.64, 0.46], stone, sides=8, sx=1.0, sy=1.2, jit=0.1, seed=seed)
    R['chest'], R['neck'] = body[1], body[2]
    # belly band and armour scales along the flanks (2-3 tones)
    for j, L in ((pel, 1.3), (body[1], 1.1)):
        bb = bone_mesh(name + '_belly', Vector((0, -L, 0)), 0.75, 0.7, belly, 6, 1.0, 0.5)
        bb.parent = j; bb.location = (0, 0, -0.55)
        for k in range(10):
            sx = rnd.choice((-1, 1))
            blob(f'{name}_sc{k}', j, (sx * rnd.uniform(0.82, 0.95), -rnd.uniform(0.1, L), rnd.uniform(-0.45, 0.5)),
                 (0.08, 0.22, 0.16), rnd.choice((stone, slate)), sub=0, jit=0.2, seed=k)
    head = empty(name + '_head'); head.parent = body[3]; R['head'] = head
    bone_mesh(name + '_skull', Vector((0, -1.2, -0.16)), 0.46, 0.13, stone, 6, 1.2, 0.6, 0.12, seed).parent = head
    blob(name + '_brow', head, (0, -0.28, 0.16), (0.34, 0.3, 0.12), stone_d, sub=1, seed=seed)
    for sx in (-1, 1):
        blob(f'{name}_ridge{sx}', head, (sx * 0.2, -0.45, 0.13), (0.1, 0.25, 0.08), slate, sub=0, seed=sx)
    jaw = empty(name + '_jaw'); jaw.parent = head; jaw.location = (0, 0, -0.16); R['jaw'] = jaw
    bone_mesh(name + '_jawb', Vector((0, -1.05, -0.08)), 0.34, 0.09, belly, 5, 1.1, 0.42, 0.1, seed + 3).parent = jaw
    for i in range(7):
        for sx in (-1, 1):
            spike(f'{name}_tooth{i}{sx}', head, (sx * (0.24 - i * 0.025), -0.32 - i * 0.12, -0.18), (0, 0, -0.1), 0.028, claw, 3)
    for sx in (-1, 1):
        eye(f'{name}_eye{sx}', head, (sx * 0.27, -0.36, 0.09), 0.05, 14)
    tg = empty(name + '_tongue'); tg.parent = jaw; tg.location = (0, -0.95, 0.0); R['tongue'] = tg
    for sx in (-1, 1):
        spike(f'{name}_tg{sx}', tg, (0, 0, 0), (sx * 0.1, -0.65, -0.12), 0.026, tongue, 3)
    tg.scale = (1, 0.02, 1)
    tail = chain(name + '_tail', pel, [(0, 0.2, -0.05), (0, 0.85, -0.15), (0, 1.5, -0.3), (0, 2.1, -0.42), (0, 2.65, -0.5),
                                       (0, 3.1, -0.48), (0, 3.5, -0.3), (0, 3.75, 0.05)],
                 [0.8, 0.62, 0.48, 0.36, 0.26, 0.17, 0.09, 0.02], stone, sides=7, sx=1.1, sy=0.85, seed=seed + 10)
    R['tail'] = tail
    # graded, irregular, fractured crystal plates: tallest over the shoulders/hips, shrinking to neck and tail
    for ji, (j, n, hmax, L) in enumerate(((pel, 7, 1.25, 1.3), (body[1], 7, 1.4, 1.1), (body[2], 4, 0.6, 0.6))):
        for k in range(n):
            y = -k * L / n
            grade = 1 - abs(k - n * 0.45) / n
            for c in range(rnd.choice((1, 2))):
                sx = rnd.uniform(-1, 1)
                h = hmax * (0.45 + 0.55 * grade) * rnd.uniform(0.7, 1.0)
                spike(f'{name}_cr{ji}{k}{c}', j, (sx * 0.35, y + rnd.uniform(-0.08, 0.08), 0.85 - abs(sx) * 0.15),
                      (sx * 0.3 + rnd.uniform(-.1, .1), 0.5 * h, h), rnd.uniform(0.34, 0.55) * (0.6 + 0.4 * grade), cry, 4, seed=k * 7 + c)
    for i, j in enumerate(tail[:-2]):
        for c in (-1, 1) if i < 3 else (0,):
            h = 0.85 * (1 - i / 7) + 0.18
            spike(f'{name}_tsp{i}{c}', j, (c * 0.18, 0.2, 0.45 - i * 0.05), (c * 0.15, 0.5 * h, h), 0.16 * (1 - i / 9) + 0.05, cry, 4, seed=i)
    legs = []
    for side in (-1, 1):
        for (jt, y0, kind, ph) in ((body[1], -0.8, 'fore', 0.0 if side > 0 else 0.5), (pel, -0.15, 'hind', 0.5 if side > 0 else 0.0)):
            pts = [(side * 0.75, y0, -0.15), (side * 1.05, y0 - 0.1, -0.55), (side * 1.05, y0 - 0.25, -0.92), (side * 1.12, y0 - 0.5, -0.98)]
            lj = chain(f'{name}_leg{side}{kind}', jt, pts, [0.38, 0.3, 0.2, 0.13], slate, sides=6, seed=seed + 20)
            for c in range(4):
                spike(f'{name}_claw{side}{kind}{c}', lj[2], ((c - 1.5) * 0.08, -0.22, -0.04), ((c - 1.5) * 0.05, -0.3, -0.1), 0.04, claw, 3)
            legs.append((lj, ph, kind))
    R['legs'] = legs
    return R


# ---------------------------------------------------------------- THE WEEPING MOTHER
def mother(name='wm', seed=2):
    """Emaciated, hunched black bear: shoulder hump highest, thin waist with ribs showing, dark matted brown hide
    in jagged strips, shelf fungus on hump and chest, forelimbs ~1.5x hind with long hooked claws, segmented jaw."""
    rnd = random.Random(seed)
    R = {}
    hide = [mat_flat(hexc(h)) for h in ('#3b2e2a', '#2f2522', '#4a3a34')]
    light_ = [mat_flat(hexc(h)) for h in ('#6b5a50', '#5a4840')]
    bone = mat_flat(hexc('#cbbfa8')); rib = mat_flat(hexc('#7d6c60'))
    fung = [mat_flat(hexc(h)) for h in ('#d2c2a6', '#bcab92', '#e3d6bc')]
    muzzle = mat_flat(hexc('#6e5d52'))
    root = empty(name); R['root'] = root
    pel = empty(name + '_pelvis'); pel.parent = root; pel.location = (0, 1.15, 1.25); R['pelvis'] = pel
    sp = chain(name + '_spine', pel, [(0, 0, 0), (0, -0.65, 0.42), (0, -1.15, 1.42), (0, -1.6, 1.12), (0, -2.0, 0.72)],
               [0.55, 0.44, 0.92, 0.62, 0.38], hide[0], sides=7, sx=0.95, sy=1.1, jit=0.12, seed=seed)
    R['waist'], R['hump'], R['shoulder'], R['neck'] = sp[0], sp[1], sp[2], sp[3]
    # emaciated flank: ribs over the thin waist
    for k in range(5):
        for sx in (-1, 1):
            spike(f'{name}_rib{k}{sx}', sp[0], (sx * 0.3, -0.15 - k * 0.11, 0.25 + k * 0.08), (sx * 0.05, -0.04, -0.5), 0.035, rib, 4)
    head = empty(name + '_head'); head.parent = sp[4]; R['head'] = head
    bone_mesh(name + '_skull', Vector((0, -0.78, -0.2)), 0.36, 0.14, muzzle, 5, 1.0, 0.8, 0.12, seed).parent = head
    blob(name + '_crown', head, (0, -0.1, 0.12), (0.36, 0.32, 0.26), hide[1], sub=1, seed=seed)
    for sx in (-1, 1):
        spike(f'{name}_ear{sx}', head, (sx * 0.24, 0.0, 0.26), (sx * 0.08, 0.05, 0.24), 0.09, hide[1], 3)
        eye(f'{name}_eye{sx}', head, (sx * 0.17, -0.44, 0.06), 0.042, 12)
    for i in range(5):
        for sx in (-1, 1):
            spike(f'{name}_uf{i}{sx}', head, (sx * (0.15 - i * 0.025), -0.36 - i * 0.09, -0.22), (0, -0.02, -0.2 - (0.12 if i == 1 else 0)), 0.03, bone, 3)
    jaws = []
    for sx in (-1, 1):
        jj = empty(f'{name}_mand{sx}'); jj.parent = head; jj.location = (sx * 0.14, -0.05, -0.22)
        bone_mesh(f'{name}_mandb{sx}', Vector((sx * 0.02, -0.7, -0.18)), 0.12, 0.05, muzzle, 4, 1.0, 0.8, 0.1, seed).parent = jj
        for i in range(4):
            spike(f'{name}_lf{sx}{i}', jj, (sx * 0.02, -0.25 - i * 0.12, -0.04 - i * 0.04), (0, 0, 0.22 + (0.08 if i == 0 else 0)), 0.028, bone, 3)
        jaws.append((jj, sx))
    chin = empty(name + '_chin'); chin.parent = head; chin.location = (0, -0.1, -0.3)
    bone_mesh(name + '_chinb', Vector((0, -0.55, -0.2)), 0.1, 0.04, hide[2], 4, seed=seed).parent = chin
    R['jaws'] = jaws; R['chin'] = chin
    legs = []
    for side in (-1, 1):
        fl = chain(f'{name}_arm{side}', sp[2], [(side * 0.55, -0.25, -0.4), (side * 1.0, -0.3, -1.4), (side * 0.78, -0.95, -2.55),
                                                (side * 0.72, -1.2, -2.68)], [0.38, 0.27, 0.17, 0.13], hide[2], sides=6, seed=seed + 5)
        for c in range(4):  # long hooked claws: forward, then curling down
            base = Vector(((c - 1.5) * 0.08, -0.22, -0.1))
            a1 = spike(f'{name}_claw{side}{c}', fl[2], tuple(base), ((c - 1.5) * 0.04, -0.42, -0.02), 0.04, bone, 3)
            spike(f'{name}_hook{side}{c}', fl[2], tuple(base + Vector(((c - 1.5) * 0.04, -0.38, -0.02))), (0, -0.06, -0.2), 0.025, bone, 3)
        hl = chain(f'{name}_hleg{side}', pel, [(side * 0.42, 0.0, -0.1), (side * 0.48, -0.4, -0.72), (side * 0.48, 0.12, -1.08),
                                                (side * 0.48, -0.18, -1.23)], [0.34, 0.22, 0.14, 0.11], hide[0], sides=6, seed=seed + 7)
        legs.append((fl, 0.0 if side > 0 else 0.5, 'fore')); legs.append((hl, 0.5 if side > 0 else 0.0, 'hind'))
    R['legs'] = legs
    # jagged, matted hide strips (dark with lighter shards); every 4th on its own sway pivot
    sways = []
    for ji, (j, rr, L, n) in enumerate(((sp[0], 0.48, 0.65, 16), (sp[1], 0.9, 0.95, 36), (sp[2], 0.66, 0.5, 22))):
        for k in range(n):
            a = rnd.uniform(-0.2, math.pi + 0.2)  # upper half and sides
            loc = (math.cos(a) * rr, -rnd.uniform(0.0, L), math.sin(a) * rr * 0.9)
            holder = j
            if k % 4 == 0:
                holder = empty(f'{name}_sw{ji}{k}'); holder.parent = j; holder.location = loc; loc = (0, 0, 0); sways.append(holder)
            shard(f'{name}_fur{ji}{k}', holder, loc, rnd.uniform(0.16, 0.34), rnd.uniform(0.5, 1.2),
                  rnd.choice(hide + light_), (rnd.uniform(-12, 12), 0, math.degrees(a) + 90))
    for side_legs in (legs[0][0], legs[2][0]):  # shaggy upper arms
        for k in range(10):
            shard(f'{name}_armfur{k}{id(side_legs) % 97}', side_legs[0], (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.3, 0.1), rnd.uniform(-0.9, -0.1)),
                  0.18, rnd.uniform(0.4, 0.7), rnd.choice(hide + light_), (rnd.uniform(-10, 10), 0, rnd.uniform(0, 180)))
    R['sways'] = sways
    # shelf fungus: tiers on the hump and a cluster on the chest
    for k in range(18):
        on_hump = k < 13
        j = sp[1] if on_hump else sp[2]
        u = rnd.uniform(0.25, 0.95)
        loc = ((rnd.uniform(-0.55, 0.55), -u, 2.0 * u + rnd.uniform(0.0, 0.25)) if on_hump else
               (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.55, -0.25), rnd.uniform(-0.85, -0.65)))
        s_ = rnd.uniform(0.2, 0.36)
        rot = (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0) if on_hump else (math.radians(-70) + rnd.uniform(-.2, .2), 0, rnd.uniform(-.3, .3))
        cone(f'{name}_fg{k}', s_, s_ * 0.8, s_ * 0.28, 6, rnd.choice(fung), loc, rot).parent = j
    root.scale = (1.15, 1.15, 1.15)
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
    ab = empty(name + '_abd'); ab.parent = root; ab.location = (0, 0.4, 0.6); R['abd'] = ab
    gm = glow_mat(hexc('#ffc040'), 2.0, name='abdomen'); R['abd_mat'] = gm
    shell = blob(name + '_shell', ab, (0, 0.85, 0.45), (1.08, 1.25, 1.12), gm, sub=2, jit=0.04, seed=seed)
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
            nd = Vector(d).normalized() + Vector((rnd.uniform(-.5, .9) * (1 if d[0] >= 0 else -1), rnd.uniform(-.8, .5), rnd.uniform(0.1, 0.6)))
            antler(f'{name}_{k}', parent, tuple(p), tuple(nd), length * rnd.uniform(0.55, 0.7), depth - 1, mat, rnd, r * 0.7)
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
        antler(f'{name}_ant{sx}', head, (sx * 0.1, 0.0, 0.13), (sx * 1.0, 0.6, 0.55), 1.45, 3, ant, rnd, 0.085)
    # hollow ribcage: arched ribs left and right, open in the middle, amber core inside
    for k in range(7):
        y = -0.15 - k * 0.17
        for sx in (-1, 1):
            pts = [Vector((sx * 0.08, y, 0.28)), Vector((sx * 0.34, y, 0.05)), Vector((sx * 0.4, y - 0.02, -0.3)),
                   Vector((sx * 0.34, y - 0.05, -0.68)), Vector((sx * 0.08, y - 0.08, -0.95))]
            for i in range(4):
                b = bone_mesh(f'{name}_rib{k}{sx}{i}', pts[i + 1] - pts[i], 0.035, 0.03, bone, 4); b.parent = sp[0]; b.location = pts[i]
    bone_mesh(name + '_sternum', Vector((0, -1.15, 0.05)), 0.05, 0.04, bone_d, 4).parent = sp[0]
    core_m = mat_emit(hexc('#ffa82a'), 5.0, name='core'); R['core_mat'] = core_m
    for k in range(6):
        blob(f'{name}_core{k}', sp[0], (rnd.uniform(-0.12, 0.12), -0.35 - k * 0.12, rnd.uniform(-0.4, -0.05)),
             (0.12, 0.12, 0.12), core_m, sub=1, jit=0.2, seed=k)
    # torn, layered hide hanging in strips from the spine (leaves the ribs exposed mid-body)
    sways = []
    for k in range(40):
        y = rnd.uniform(-1.35, 0.35)
        mid = -1.0 < y < -0.3
        for sx in (-1, 1):
            if mid and rnd.random() < 0.6: continue
            h = rnd.uniform(0.4, 0.95)
            holder = empty(f'{name}_hs{k}{sx}'); holder.parent = sp[0] if y < 0 else pel
            holder.location = (sx * 0.22, y if y < 0 else y - 0.0, 0.3)
            shard(f'{name}_strip{k}{sx}', holder, (0, 0, 0), rnd.uniform(0.16, 0.3), h, rnd.choice(hide), (0, sx * rnd.uniform(10, 25), 90 + rnd.uniform(-20, 20)))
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
