"""Rig-vs-sheet comparison sheets (reference check only; nothing here goes into the film).
Renders each rig from the sheet's turnaround angle on a flat backdrop and places it beside the matching
turnaround crop of the sheet. Output: $WORK/compare/<creature>.png and $WORK/compare/all.png."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from PIL import Image
from kiln_lib import *
import creatures as CR

REF = os.path.join(HERE, '../../../creature-refs/')
OUT = os.path.join(WORK, 'compare'); os.makedirs(OUT, exist_ok=True)
# creature: (builder, sheet, turnaround crop box, camera yaw in degrees (0 = front), target, distance, lens)
VIEWS = {
    'glassback': (CR.glassback, 'glassback', (755, 55, 1245, 250), -90, (0, 0.6, 0.9), 13, 35),
    'mother':    (CR.mother, 'weeping-mother', (497, 42, 762, 300), -35, (0, -0.2, 1.7), 9, 35),
    'widow':     (CR.widow, 'lantern-widow', (318, 42, 538, 288), 0, (0, 0.4, 0.2), 10, 35),
    'stag':      (CR.stag, 'hollow-stag', (810, 30, 1080, 375), -90, (0, -0.2, 1.9), 9, 35),
}


def render_rig(name, build, yaw, tgt, dist, lens):
    new_scene(1, res=(640, 480), samples=4)
    set_ambient([0.3, 0.3, 0.33]); set_world(hexc('#2a2e35'), 1.0)
    R = build()
    if name == 'widow':
        R['root'].location = (0, 0, 1.7)
    sun = light('SUN', 'key', (0, 0, 0), 2.6, hexc('#f0ece4'), 0.0)
    sun.rotation_euler = Vector((0.4, 0.8, -0.7)).to_track_quat('-Z', 'Y').to_euler()
    cam, t = camera(lens=lens)
    a = math.radians(yaw)
    # yaw 0 = looking at the creature's face (creature faces -Y); 90 = its left profile (head to screen left)
    cam.location = Vector(tgt) + Vector((-math.sin(a) * dist, -math.cos(a) * dist, 0.6))
    t.location = tgt
    for m in bpy.data.materials:
        try: m.cycles.emission_sampling = 'NONE'
        except Exception: pass
    p = os.path.join(OUT, f'_{name}_rig.png')
    bpy.context.scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    return p


def main():
    rows = []
    for name, (build, sheet, box, yaw, tgt, dist, lens) in VIEWS.items():
        rp = render_rig(name, build, yaw, tgt, dist, lens)
        ref = Image.open(REF + sheet + '.png').convert('RGB').crop(box)
        ref = ref.resize((int(ref.width * 480 / ref.height), 480), Image.LANCZOS)
        rig = Image.open(rp).convert('RGB')
        c = Image.new('RGB', (ref.width + rig.width + 10, 480), (10, 10, 10))
        c.paste(ref, (0, 0)); c.paste(rig, (ref.width + 10, 0))
        c.save(os.path.join(OUT, f'{name}.png')); rows.append(c)
    W = max(r.width for r in rows)
    allc = Image.new('RGB', (W, 480 * len(rows)), (10, 10, 10))
    for i, r in enumerate(rows): allc.paste(r, (0, 480 * i))
    allc.save(os.path.join(OUT, 'all.png'))
    print('compare sheets in', OUT)


if __name__ == '__main__':
    main()
