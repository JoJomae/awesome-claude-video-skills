# Motion research: Wesley rig v2

**Method.** Research used WebSearch, which worked. WebFetch was blocked by the network allowlist; www.pluralsight.com was refused. Where no source was found, a rule is marked **[craft]**: it comes from standard animation practice (Williams, *The Animator's Survival Kit*; Thomas & Johnston, *The Illusion of Life*), not from a fetched source. Each rule below is phrased the way the rig applies it.

## 1. The v1 bug

In the v1 walk, the shin angle was `thigh - flex`. With `limb()` (direction `(-sin a, cos a)`), a smaller angle swings the shin toward +x, which is forward. So the knee folded backwards, like a reverse-jointed stag.

## 2. Joint direction (all views)

- **Knee.**
  - The knee always points the way he faces. The shin hangs back from the knee: `shin = thigh + flex`, with `flex` clamped to the range [0.04, 2.3] rad.
  - The knee never locks fully straight, not even at contact.
  - In IK, the knee sits on the facing side of the hip→ankle line: `bend = -facing`.
- **Elbow.**
  - The elbow points back and down. The forearm only folds forward and up: `forearm = upper - flex`, with `flex` clamped to the range [0.05, 2.5] rad.
  - In IK, the elbow sits below and behind the shoulder→wrist line: `bend = +facing`.
- **Mirrored shots.** The rig is built facing +x. A shot that mirrors him (`scale(-1 1)`) mirrors the knees with the body, so facing and knee direction can never disagree.
- **3/4 view.** Foreshorten the stride in x only (`cos yaw`). Knee and elbow sides are unchanged.

## 3. Walk mechanics

**Sources:**
- [Wikipedia, Walk cycle](https://en.wikipedia.org/wiki/Walk_cycle)
- [Adobe walk cycle guide](https://www.adobe.com/in/creativecloud/roc/blog/video/animation-walk-cycle)
- [Lynda: contact/down/passing/high point](https://origin-www.lynda.com/Animation-tutorials/poses-Contact-down-passing-high-point/434462/475153-4.html)
- [Pluralsight Blender walk cycle](https://www.pluralsight.com/blog/tutorials/walk-cycle-animation-in-blender)
- [Autodesk freeform walk](https://download.autodesk.com/us/3dsmax/2011/help/files/WS1a9193826455f5ff-e569a012180ce589112eb.htm)
- [SIGGRAPH walking exercise](https://education.siggraph.hosting.acm.org/static/HyperGraph/animation/character_animation/walking/walking_excercise.htm)

**Rules:**

1. **Four keys per step.**
   - **Contact:** the front leg is nearly straight, the heel is down and the toe is up.
   - **Down:** the lowest hip point, just after contact. The front knee bends as it takes the weight.
   - **Passing:** the stance leg is under the hip. The swing knee is bent and lifted, and the swing foot is clear of the ground.
   - **Up:** the highest hip point. The back heel is up and the body is pushing off the toe.
2. **Stance and swing.** Each foot spends about 60% of the cycle in stance and 40% in swing.
3. **Foot lock.** A planted foot is fixed in world space.
   - The rig drives the walk by distance travelled, not time.
   - The planted ankle's hip-relative x falls exactly as the hip advances.
   - On a slope, its y follows the ground line.
4. **Heel-toe roll.**
   - **Heel strike:** the foot pivots on the heel from toe-up to flat, taking about 8% of the cycle.
   - **Flat:** the ankle is locked.
   - **Toe-off:** the foot pivots on the locked toe and the heel rises to about 30–35°, over the last 20% of stance.
5. **Swing.**
   - The ankle travels forward on an eased arc.
   - Lift peaks near passing.
   - The foot dorsiflexes back to toe-up before the next contact.
6. **Hip rise and fall.** The hip bobs twice per cycle: lowest at down, highest at up. The amplitude is about 2% of figure height. Pelvic rotation barely changes this ([major determinants of gait](https://www.doi.org/10.1016/j.jbiomech.2014.02.002)).
7. **Counter-rotation.** The pelvis rotates with the forward leg, and the shoulders rotate the other way. In 2D side view this shows as the hip joints shifting slightly toward the forward leg, and the shoulder joints shifting the opposite way.
8. **Arm swing.**
   - Each arm swings with the opposite leg.
   - The arm swing acts as a counterweight that cuts the body's vertical-axis twisting (yaw). Without it, the vertical ground moment rises 63%. Sources: [Collins et al. 2009](https://www.andrew.cmu.edu/user/shc17/Arm_Swinging/Collins_2009_PRSB.pdf); [Pontzer 2009](https://pubmed.ncbi.nlm.nih.gov/19181900/); [Herr & Popovic 2008](https://aspirin.media.mit.edu/biomechatronics/wp-content/uploads/sites/8/2013/07/Herr-2008_Angular-momentum-in-human-walking.pdf).
   - The swing is driven passively from the lower body, so the arm trails the leg by a few frames.
   - The elbow is slightly bent, and bends more on the forward swing. **[craft]**
9. **Timing.** About 12 frames per step at 24 fps, which is 0.5 s per step and 15 frames at 30 fps.
10. **Tired uphill snow walk.**
   - Snowshoe and packed-snow data show more hip and knee flexion in stance, and more hip flexion in swing ([snowshoe kinematics](https://mountainscholar.org/items/9b254b95-d5d0-4007-a281-c6de8bf8f668)).
   - Soft ground sinking predicts lower speed and stride and larger joint excursions, and energy cost rises with footprint depth ([sand study](https://researchonline.ljmu.ac.uk/24141/1/jeb246787.pdf)). This is a prediction, not a measurement.
   - In winter conditions, shorter and wider steps are hypothesised ([winter walking](https://link.springer.com/10.1038/s41598-023-34831-3)).
   - No source was found on uphill trunk lean. The rig uses a forward trunk lean of about 0.2 rad **[craft]**.
   - What the rig applies:

     | Parameter | Value |
     |---|---|
     | Frames per step | 19 (0.63 s) |
     | Step length | about 0.27 × height |
     | Swing knee lift | higher than a normal walk |
     | Stance knee | stays more bent |
     | Head | slightly down |

## 4. Shovel carry

General principles: [Follow-through and overlapping action](https://Www.wikipedia.org/wiki/Follow_through_and_overlapping_action) and [UIC: heavier objects drag further](https://www.evl.uic.edu/ralph/508S99/follow.html). Applying them to a carried shovel is my own extrapolation **[craft]**.

- The shaft rests on the shoulder joint, and the hand grips the shaft. The grip point is computed on the shaft, and the arm IK targets it, so the hand never floats off the shaft.
- The shovel's angle follows the body bob with a lag of about 3 frames, plus a small extra swing, so the blade drags behind the motion.
- The other arm swings freely, opposite to its leg.

## 5. Seated reach and writing

**Sources:**
- [Proko average figure](https://www.proko.com/course-lesson/human-proportions-average-figure/notes)
- [Wikipedia body proportions](https://wikipedia.com/wiki/Body_proportion)
- [makingcomics proportions](https://makingcomics.com/2014/01/19/standard-proportions-human-body/)
- [scienceinsights proportions](https://scienceinsights.org/how-to-proportion-a-body-for-figure-drawing/)
- [Adobe principles of animation](https://www.adobe.com/creativecloud/animation/discover/principles-of-animation.html?mv2=cch) (anticipation, ease, arcs)

**Proportions:**
- With the arm hanging, the elbow is at the waist, the wrist at the crotch and the fingertips at mid-thigh.
- The hand is about one face long.
- Shoulder to fingertip is about 3 heads. Published figures range from 2.5 to 3.5 depending on where the arm is measured from.
- **Rig values from research** (head = 100). These were superseded in v2 by the channel rulebook (140 / 115 / 1.65 hand); see section 7:

  | Segment | Length |
  |---|---|
  | Upper arm | 118 |
  | Forearm | 104 |
  | Wrist | 12 |
  | Hand | 1.25 scale, about 58 long |
  | Shoulder to fingertip | about 2.9 heads |
  | v1, shoulder to fingertip | about 3.7 heads (150 + 140 + hand) |

**Reach:**
- **Anticipation:** a small pull-back and shoulder drop, about 0.2 s.
- **Path:** the hand travels on an arc, not a straight line, lifting through the middle.
- **Timing:** slow in and slow out.
- **Lean:** the shoulder leads by leaning the torso into the reach. The hand arrives last and settles. **[craft]**
- **Switch flick:** a quick 3–4 frame push of the fingertip, then a slower settle.

**Writing:**
- The wrist makes small loops for letter strokes.
- The hand advances along the line in steps, not a smooth slide.
- The pen lifts between words.
- At the end of the line the hand returns on an arc.
- The elbow stays down and back. **[craft]**

**Look-up:**
- Gaze research says that in an ordinary visually guided gaze shift, the eyes start first and the head follows. The head lags because of its inertia, then keeps moving for about 100 ms while the eyes counter-rotate to hold the target. With predictable targets the order can reverse. Sources: [Freedman 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2605952); [PMC3191847](https://pmc.ncbi.nlm.nih.gov/articles/PMC3191847); [eye-head mover spectrum](https://arxiv.org/pdf/2602.06164).
- **Rule:**
  1. Eyes and lids go up first, over about 3 frames.
  2. The head follows with ease-in/out over about 0.7 s, and overshoots by about 2° before settling.
  3. The eyes counter-rotate down slightly while the head finishes.
- So on this beat the head moves first as a visible mass, but the eyes are what read first. This differs from the brief's "head leads the eyes". The source data say eyes first, so I followed them. It is a one-line swap if Warden prefers head-first.

## 6. Thumb press on the tally counter

**[craft]**, following the anticipation and follow-through principles above.

| Phase | Duration | What happens |
|---|---|---|
| Anticipation | about 5 frames | The thumb lifts slightly off the cap, ease-out. |
| Press | 2–3 frames | The thumb drives down fast, with ease-in into a hard stop. The counter body dips, and the number rolls on contact. |
| Hold | 2 frames | The thumb stays down. |
| Release | about 6 frames | Ease-out back to rest. The thumb stays on the cap. |

The thumb is a two-bone chain, and its knuckle can only flex toward the palm.

## 7. Channel rulebook overrides (Warden RULES.md section J, applied in v2)

Where the channel rulebook gives numbers, they override my research defaults above:

| Item | Research default | v2 (RULES 37–44) |
|---|---|---|
| Frames per step | 19 (tired snow) | 15 (0.5 s) |
| Step length | 0.27 × height (200) | 330 units ≈ 0.8 × leg length |
| Hip excursion | ±2% | down +12 / up −10 units from contact height (2.7% peak-to-peak), lowest at down, highest at up |
| Far-arm swing | ±0.24 rad | ±0.35 rad (±20°), elbow 10° plus more on the forward swing |
| Upper arm / forearm | 118 / 104 | 140 / 115 |
| Hand | 1.25 scale (~56) | 1.65 scale (heel to fingertip ~74 ≈ 0.75 head) |
| Shoulder to fingertip | ~2.9 heads | ~3.3 heads |
| Shovel | far shoulder | near shoulder, gripped by the near hand; far arm swings |

- **Projected 3/4 walk.** The walk is solved in his own plane of motion on flat ground, then the legs are mapped into the shot with `x' = LA·x, y' = y + LC·x`. LA foreshortens the stride, and LC lifts ground that recedes uphill on screen. This keeps IK geometry true, so knees are never over-bent by a fake slope, and planted feet stay locked, because the root travels along the same map.
- **Measured knee flex** (side test, every frame):

  | Phase | Measured | Warden target |
  |---|---|---|
  | Contact | 13–19° | ~5° |
  | Down | 40–41° | 20–25° |
  | Passing | 61–65° | 40–60° |
  | Up (rear leg) | 19–24° | ~10° |

  With a 0.8-leg step, a fully straight contact leg and a low down cannot both be reached in a planar two-bone rig: the rear foot runs out of reach. I chose zero reach clamps and zero foot slide over the exact angles.
