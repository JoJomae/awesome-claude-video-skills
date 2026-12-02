"""Shared edit decision list. (name, kind, start_s, dur_s). kind: 'card', 'blender', 'black'."""
FPS = 30
EDL = [
    ('c1_saw',     'card',    0.0, 5.0),
    ('s02_space',  'blender', 5.0, 6.5),
    ('s03_crt',    'blender', 11.5, 4.0),
    ('c2_stop',    'card',    15.5, 2.0),
    ('s05a_street','blender', 17.5, 3.5),
    ('s05b_roof',  'blender', 21.0, 3.0),
    ('s05c_smash', 'blender', 24.0, 2.2),
    ('s05d_run',   'blender', 26.2, 1.5),
    ('s05e_tins',  'blender', 27.7, 1.3),
    ('s05f_face',  'blender', 29.0, 1.2),
    ('s05g_sky',   'blender', 30.2, 1.1),
    ('c3_spend',   'card',    31.3, 2.4),
    ('s07a_watch', 'blender', 33.7, 2.4),
    ('s07b_child', 'blender', 36.1, 2.9),
    ('s08_impact', 'blender', 39.0, 3.0),
    ('black',      'black',   42.0, 0.5),
    ('c4_didnt',   'card',    42.5, 2.0),
    ('c5_changed', 'card',    44.5, 1.6),
    ('s10a_crater','blender', 46.1, 2.4),
    ('s10b_crystal','blender',48.5, 1.4),
    ('s10c_abdomen','blender',49.9, 1.2),
    ('s11a_glass', 'blender', 51.1, 3.0),
    ('s11b_mother','blender', 54.1, 3.0),
    ('s11c_widow', 'blender', 57.1, 3.0),
    ('s11d_stag',  'blender', 60.1, 4.2),
    ('c6_title',   'card',    64.3, 4.7),
]
TOTAL = 69.0

def frames(name):
    for n, k, s, d in EDL:
        if n == name:
            return int(round(d * FPS))
    raise KeyError(name)
