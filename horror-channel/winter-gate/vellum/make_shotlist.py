"""Write shotlist.md from the real cut times (node shotlist.js) + the narration timing."""
import json, sys
d = json.load(open(sys.argv[1])); vo = json.load(open('vo/timing.json')); out = sys.argv[2]
desc = [
 ("Black, fade up on the brass counter in his hand (four tapered fingers, index through the ring, jointed thumb on the plunger); anticipation lift, fast press, eased release; click rolls 35 -> 36 (red digits).", "Push-in 1.00-1.14. Sodium glow from above.", "Counter click"),
 ("Calder Pass establishing: three switchbacks in snowy pines, gatehouse window glowing at the bottom, gate across the road.", "Push-in 1.04-1.18 + drift down to the gatehouse. 3-depth snow.", "Wind"),
 ("Gatehouse interior, medium: Wesley at the desk, lamp, logbook, counter; looks up, clicks on 'I click it.' Big flat cast shadow on the back wall.", "Push-in 1.85-2.08.", "Room tone, counter click"),
 ("CLUSTER 1/4: an elk crosses the road IN FRONT of the gate (drawn over the arm, hooves below the post base), four-legged foot-locked walk.", "Push 1.05-1.08.", "Wind"),
 ("CLUSTER 2/4: a snowmobile coming down the road beyond the gate: wedge cowl with the headlamp, windscreen, hunched rider, skis, lamp cone on the snow.", "Push 1.30-1.34.", "Wind"),
 ("CLUSTER 3/4: a lone cross-country skier beyond the gate.", "Push 1.20-1.24.", "Wind"),
 ("CLUSTER 4/4: counter close-up: thumb anticipation lift, 2.5-frame press bottoming on the click, the units wheel kicks toward 37 and springs back: still 36.", "Push 1.12-1.20.", "Counter click"),
 ("THE GATE (anchor): steel swing arm, padlocked chain; snow builds on the arm through the winter.", "Push 2.0-2.3 + drift.", "Wind"),
 ("Cold-open flash-forward: over Wesley's shoulder in the dark, gripping the counter; headlights far up the switchbacks.", "Push 1.0-1.1, heavy vignette.", "Low drone enters"),
 ("Headlights crest the top switchback; white beams sweep the snow-loaded pines.", "Push 2.4-2.6 + slide.", "Wind"),
 ("TITLE CARD: THE WINTER GATE, bone hand-lettering on charcoal, red slash.", "Push 1.00-1.05, dip to the next shot.", "Sub hit"),
 ("Gatehouse exterior from the road above the gate: the lit window, Wesley reading inside.", "Push 1.00-1.16, fade in from the dip.", "Wind"),
 ("Interior: Wesley reading; looks up on 'I looked up'; the snow in the window turns bluer.", "Push 2.10-2.35.", "Room tone"),
 ("POV through the window: 'bluer, brighter'; two headlights come around the bend on the third switchback.", "Push 1.35-1.90 travelling up to the top bend.", "Wind (muffled)"),
 ("Insert: laminated rules card, RULE 3 in the hand-lettered GL caps, under lamp light.", "Push 1.02-1.10.", "Room tone"),
 ("Wide interior: he reaches to the switch plate (torso leans first, anticipation pull-back, arced reach, fingertip lands on each toggle and flicks it down); lamp, stove light, sink light go out one by one on the words; sits in the dark with the counter.", "Push 1.12-1.30 + slide.", "Three switch clicks; room tone cuts"),
 ("Around the second switchback, slow as if lowered on a rope; beams sweep across the trees.", "Push 2.20-2.45.", "Drone, wind"),
 ("'I couldn't hear an engine.' Close-up in the dark, fear, headlight rim on his face, the counter in his palm, fingers wrapped, 6 Hz tremble.", "Push 3.3-3.6.", "Near-silence (dread beat)"),
 ("The car: long, boxy 1980s sedan, square front, old yellowish headlights; it keeps creeping (wheels turning) - it stops only in the next shot. Snow in the beams.", "Push 1.00-1.12 + slide.", "No engine (none)"),
 ("Ground level behind the gate: the car rolls to a stop ~100 yards above it. Lights on.", "Push 1.08-1.20.", "Subliminal 31 Hz pressure tone only"),
 ("HERO: snow falling through the beams, front view of the stopped car.", "Push 1.00-1.16.", "Wind"),
 ("Over the shoulder: the headlights die, white -> yellow -> orange -> nothing, synced to the words; his rim light dies with them.", "Push 1.05-1.20.", "Low swell, cut on 'nothing'"),
 ("'Then there was just the dark, and the snow.' Near-black, three depths of snow, faint gate.", "Push 1.30-1.40.", "Wind only"),
 ("Counter close-up in the dark: thumb hovers over the plunger and does not press. Dip to black (time jump).", "Push 1.10-1.24.", "Silence in the dip"),
 ("Morning, pale blue-white: Wesley walks up the long switchback leg with a shovel on his near shoulder (near hand gripping the shaft, far arm swinging): contact/down/passing/up at 15 frames per step, feet locked to the road, boot prints stamped at each contact behind him, none above. Reveal pan up the road into the trees.", "Crane/pull 3.2 -> 1.55 up the road.", "Light wind"),
 ("Morning interior, window key light across the desk and a lit sliver on him: he writes in the green logbook, forearm low, elbow ~80-100 deg, written from the wrist with eased carriage returns.", "Push 2.00-2.25.", "Quiet room"),
 ("The logbook: 'JAN 9 - HEADLIGHTS. DID NOT REACH GATE.' repeated down the page in older inks (Ostby's slanted hand); tilt down the years, pull back to the full page, hold, cut to black.", "Tilt down, then pull 1.24 -> 1.02, hold.", "Sting on 'the same entry'"),
]
paras = vo['paras']
def narr(a, b):
    ps = [p for p in paras if p['start'] < b - 0.05 and p['end'] > a + 0.05]
    return ' / '.join('"' + (p['text'][:70] + ('...' if len(p['text']) > 70 else '')) + '"' for p in ps) or '(no narration)'
fm = lambda t: f"{int(t // 60)}:{t % 60:05.2f}"
L = ["# THE WINTER GATE: 3-minute test, shot list (v2)", "",
     f"Runtime {fm(vo['total'])} ({vo['total']:.1f} s), 30 fps. Cuts are computed from the narration timing (scene/cues.js), landing ~0.18 s before a new sentence.", "",
     "| # | In | Out | Len (s) | Picture | Camera | Sound | Narration under it |", "|---|---|---|---|---|---|---|---|"]
for i, ((a, b), (pic, camx, snd)) in enumerate(zip(d['shots'], desc)):
    b = min(b, vo['total'])
    L.append(f"| {i+1} | {fm(a)} | {fm(b)} | {b-a:.1f} | {pic} | {camx} | {snd} | {narr(a, b)} |")
lens = [min(b, vo['total']) - a for a, b in d['shots']]
import statistics
L += ["", f"{len(lens)} shots; median {statistics.median(lens):.1f} s. Shots 4-7 are the single quick-cut cluster. Excluding the cluster, title and the two dread beats, shots run 5.5-14.8 s."]
open(out, 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[-1:]))
