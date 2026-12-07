===== report
VERDICT. The generator's model before G3d, M0 (one note at a time per staff), represents 61.0% of upper-staff bars and 67.2% of lower-staff bars across 66 Scarlatti sonatas. Adding lockstep chord tones (M1) raises this to 76.6% / 92.0%. Adding a SINGLE-note layer with its own rhythm (M2, K=1) raises it to 97.3% / 99.2%. Everything beyond that is small: K=2 adds 1.7 / 0.4 points, K=3 adds 0.2 / 0.1, and letting the layer notes move independently (M3) adds at most 0.6. Only 4 staff-bars out of 9,924 fit no model, and all 4 are crossings between line and layer. The layer is not mainly a held layer. By count, two thirds of layer events are faster than the line; by time the split is about even (held 53%, moving 42%). A layer that may only hold reaches 86.5% of upper bars, against 99.1% for M2(2). In the upper staff the layer is tied to the left hand resting: 63% of layer attacks fall while the lower staff is silent, against 19% of upper-staff time at baseline.

DATA AND HYGIENE
- Database: corpus/scarlatti.db, opened read-only.
- Of 69 movements, 66 are used. K 31, K 33 and K 51 are skipped because their metre changes.
- Movements per metre: 3/8 has 22, 3/4 has 9, 2/4 has 9, 4/4 has 16, 2/2 has 4, 12/8 has 5, 6/8 has 1.
- tNoteJunk is empty.
- 210 zero-length notes are excluded: 159 upper, 51 lower. They are same-pitch unison duplicates of two notated voices, not grace notes (the DB holds none).
- Upper staff = the actuator with the higher mean pitch (the same rule as tools/research/mine_keyboard_texture.py _staff_bars). The same split gives 38,192 upper notes and 22,056 lower notes.
- Gate check: every release_tick - onset_tick is a notated value. As fractions of a whole note (5,760 ticks) the denominators are 16, 8, 4, 24, 32, 2, 12, 64 and so on, all straight, triplet or quintuplet values. 92.6% of top-note releases land exactly on the next top onset, and every gap is a notated rest (720, 1440, 360 ticks and so on). There is no systematic gate shortening, so nothing was normalised. 317 notes carry the release doubt 'overlap_truncated' (same-pitch overlaps cut short).
- Bar windows: a notional bar line is computed from each note as onset - (beat-1) x beat-unit. Each bar number gives exactly one start; this is asserted, and it holds for all 66 movements. The window runs to the start of the next bar.
- tScoreMeasure was NOT used for bar windows because it has gaps. In K 62, mc 108 is followed by mc 109 at tick 239760, which skips bars 109-111.
- A staff-bar is a window that contains at least one onset of that staff. Notes held over from the previous bar are checked inside every window they sound in.

LINE RULE (upper staff; the lower staff mirrors it with "below"). Onsets are processed in order. Let A be the notes attacked at tick t, and a* the highest of them.
(1) If no line note is sounding (none yet, or the current one has released by t), a* becomes the next line note.
(2) If line note L is still sounding and a* lies strictly above it, a* becomes the next line note and L is OVERTAKEN. L's tail from t to its release then counts as a layer occupant.
(3) Otherwise no line note is taken at t, and every note of A is a layer note.
When a line note is taken, each other note of A becomes:
- a CHORD TONE if it has the same release as the line note;
- a LAYER note if its release differs.
Edge cases:
- A same-pitch note cannot sound twice at once, because the database truncates the overlap. So "strictly above" versus "at or above" makes no difference.
- Overtaken notes are 123 upper (0.3%) and 24 lower (0.1%), so the choice of tail treatment is immaterial.
- During a line rest the layer may sound alone; it is never promoted to the line.
- After a line note ends, the next attacked top note becomes the line even if it lies below a still-held layer note. That is a CROSSING, and it is the only residue.
Validation on the K 5 example:
- Bar 44 is M2(2) but not M2(1). A4 and F4 are chord tones of F5; then A#4 and G4 form a lockstep layer under E5.
- Bars 45-47 are M2(1).
Roles that result: upper 79.7% line, 9.5% chord, 10.8% layer; lower 80.1% line, 16.1% chord, 3.8% layer.

MODEL CHECK. Time is cut into segments at every onset, release and bar line. In each segment:
- c = the latest line note, if it is still sounding.
- c's own chord tones are exempt.
- The occupants O are every other sounding note: layer notes, overtaken line notes and their chord tones.
The models:
- M0: at most 1 sounding note.
- M1: O is empty.
- M2(K): |O| <= K, every member of O shares one (onset, release), and no member of O lies above c (below c for the lower staff).
- M3(K): |O| <= K, and no member of O lies beyond c.
A staff-bar is representable when every segment inside it passes. Notes are counted two ways:
- notes-in-ok-bars: notes attacked in representable bars.
- notes-kept: notes the model can produce. For M0 that is the line notes that are not overtaken. M1 adds the chord tones. M2 and M3 add layer notes in passing segments.

COVERAGE: STAFF-BARS (numerator/denominator, %)
UPPER staff
- 3/8 (22 sonatas): M0 1722/2551 67.5 | M1 2145 84.1 | M2(1) 2516 98.6 | M2(2) 2539 99.5 | M2(3) 2549 99.9 | M3(2) 2539 99.5 | M3(3) 2551 100.0
- 3/4 (9): M0 217/484 44.8 | M1 260 53.7 | M2(1) 471 97.3 | M2(2) 478 98.8 | M2(3) 479 99.0 | M3(2) 483 99.8 | M3(3) 484 100
- 2/4 (9): M0 399/766 52.1 | M1 542 70.8 | M2(1) 727 94.9 | M2(2) 759 99.1 | M2(3) 759 99.1 | M3(2) 764 99.7 | M3(3) 764 99.7
- 4/4 (16): M0 384/694 55.3 | M1 469 67.6 | M2(1) 667 96.1 | M2(2) 684 98.6 | M2(3) 684 98.6 | M3(2) 694 100 | M3(3) 694 100
- Pooled (66): M0 3195/5242 61.0 | M1 4016 76.6 | M2(1) 5103 97.3 | M2(2) 5194 99.1 | M2(3) 5207 99.3 | M3(2) 5225 99.7 | M3(3) 5240 100.0
- Notes-in-ok-bars, pooled: M0 51.5% | M1 67.7 | M2(1) 95.3 | M2(2) 98.3 | M3(3) 99.9 (denominator 38,192)
- Notes-kept, pooled: M0 79.4% | M1 88.9 | M2(1) 98.3 | M2(2) 99.5 | M3(3) 100.0
- Notes-kept, 3/8: M0 80.6 | M1 89.7 | M2(1) 98.6 | M2(2) 99.3

LOWER staff
- 3/8: M0 1627/2252 72.2 | M1 2137 94.9 | M2(1) 2234 99.2 | M2(2) 2241 99.5 | M2(3) 2242 99.6 | M3(2) 2249 99.9 | M3(3) 2250 99.9
- 3/4: M0 164/478 34.3 | M1 332 69.5 | M2(1) 463 96.9 | M2(2) 474 99.2 | M2(3) 475 99.4 | M3(2) 477 99.8 | M3(3) 478 100
- 2/4: M0 373/584 63.9 | M1 550 94.2 | M2(1) 580 99.3 | M2(2) 581 99.5 | M2(3) 584 100 | M3(2) 581 99.5 | M3(3) 584 100
- 4/4: M0 506/663 76.3 | M1 608 91.7 | M2(1) 662 99.8 | M2(2) 663 100 | M2(3) 663 100 | M3(2) 663 100 | M3(3) 663 100
- Pooled: M0 3148/4682 67.2 | M1 4307 92.0 | M2(1) 4644 99.2 | M2(2) 4664 99.6 | M2(3) 4669 99.7 | M3(2) 4675 99.9 | M3(3) 4680 100.0
- Notes-in-ok-bars, pooled: M0 60.0 | M1 89.8 | M2(1) 99.0 | M2(2) 99.6 (denominator 22,056)
- Notes-kept, pooled: M0 80.0 | M1 96.1 | M2(1) 99.6 | M2(2) 99.8

The other metres (2/2, 12/8, 6/8) behave alike and are in the full report file.

PER-SONATA SPREAD (bar coverage per sonata: min / q1 / median / q3 / max)
- Upper 3/8: M0 28/51/74/93/100; M1 56/76/90/99/100; M2(1) 79/100/100/100/100; M2(2) 87/100/...
- Upper 3/4: M1 12/22/45/100/100. This is bimodal: some 3/4 sonatas are entirely M1, others almost never.
- Upper pooled: M0 0/35/62/90/100; M1 12/57/82/98/100; M2(1) 71/97/100/100/100; M2(2) 87/100/...
- Lower pooled: M0 2/49/72/91/100; M1 33/90/96/100/100; M2(1) 90/100/...; M2(2) 92/100/...

RESIDUE: no model up to M3(3) fits 4 of 9,924 staff-bars (2 upper, 2 lower). All 4 are crossings, and no bar ever needs more than 3 layer notes.
- K 22 (2/4), bar 17, upper staff. A 16th-note line (A#5 D#5 A5 D5 G5 C5 F5 A#4) runs against an 8th-note voice (G5 F5 D#5 D5). Every off-beat 16th dips below the held 8th, so the two voices cross.
- K 22, bar 18, upper staff: the same figure one step lower.
- K 44 (3/8), bar 94, lower staff. C4 is held for the whole bar over G3 and F3 eighths. Then F4 leaps above the held C4, so the bass jumps over its own inner pedal. Bar 99 is identical.
The bars that need a free layer (M3(2) but not M2(2)) number 31 upper and 11 lower. Examples are K 8 bars 14, 30 and 32 upper, and bars 19 and 21 lower: two layer notes with different releases, such as G4 held for a beat with D#4 under it, and C4 entering later.

HOW MUCH M2 ADDS OVER M1, AND WHERE
Upper staff:
- M2(1) - M1 = +1,087 bars (+20.7 points). M2(2) - M1 = +1,178 bars (+22.5 points).
- 52 of 66 sonatas gain, and 42 gain at least 5% of their own bars.
- The top 5 (K 21, K 19, K 7, K 92, K 27) hold 22% of the gain on 10% of the bars; the top 10 hold 41%.
- Per-sonata gain: median 18 points, q3 42, max 84.
- So the gain is BROAD, not a few sonatas.
- By metre: 3/8 +15.4 points (17 of 22 sonatas gain; the top 3, K 21, K 7 and K 97, hold 41% of it on 22% of the bars; median 10.4 points). 3/4 +45.1 (6 of 9 gain). 2/4 +28.3. 4/4 +31.0.
Lower staff:
- M2(1) - M1 = +337 bars (+7.2 points). M2(2) - M1 = +357 bars (+7.6 points).
- 45 of 66 sonatas gain.
- The top 5 (K 87, K 92, K 52, K 57, K 8) hold 43% of the gain on 9% of the bars. Per-sonata median is 4 points.
- So the lower-staff gain is CONCENTRATED, mostly in 3/4 (+29.7 points there, against +4.6 in 3/8).
What kind of layer produces the gain:
- A layer whose notes must start together with a line note (attacked with it, with any release, K=1) explains 40% of the upper gain and 39% of the lower gain. The rest needs layer onsets independent of the line.
- K=2 over K=1 adds +91 upper bars and +20 lower bars. The lockstep requirement costs 31 and 11 bars (M3(2) - M2(2)).
- Chord tones per line note: upper 89.1% none, 10.0% one, 0.9% two or more. Lower 84.0% / 12.4% / 3.5%.

LAYER FACTS, under M2(K=2); pooled unless a metre is named
Thickness (share of the staff's sounding time):
- Upper layer: 0 notes 83.3%, 1 note 15.1%, 2 notes 1.4%, 3+ 0.2%.
- Everything under the upper line (chord tones plus layer), in M2(2) bars: 0 = 69.7%, 1 = 27.1%, 2 = 2.8%, 3+ = 0.3%.
- Lower layer: 0 = 94.1%, 1 = 5.4%, 2 = 0.4%. Everything above the bass: 0 = 72.0%, 1 = 22.1%, 2 = 5.0%, 3+ = 0.9%.
- Layer events: 3,704 upper, of which 93.9% are single notes; 772 lower, 96.8% single.
Speed relative to the line (each event's duration divided by the mean duration of the line notes it overlaps):
- Upper: faster 65.7%, equal 3.2%, slower 31.0% ((1,2] 23.5, (2,4] 7.3, >4 0.2). Median ratio 0.50.
- Upper, weighted by layer time: slower 53.1%, faster 41.6%.
- Lower: faster 76.2%, slower 21.2%, median 0.50. By time: slower 42%, faster 54%.
- The faster events are broken figures under a held top note. Examples: K 21 bar 35 (triplet-16th C5 A4 E4 under a repeated E5 eighth), K 25 bar 65, K 7 bar 9, K 27 bar 62.
- K 21 alone supplies 441 of the 2,435 faster upper events, and 460 of the 1,203 upper layer events in 3/8.
- Coverage if the layer may only hold: 86.5% of upper bars. If it may only move: 84.1%. M2(2) reaches 99.1%.
Two-note layer intervals:
- Upper (n=226): thirds 87.6% (127 minor, 71 major), octaves 5.8%, fourths 2.7%, seconds 2.2%, sixths only 0.4%.
- Upper 3/8 (n=47): thirds 72%, octaves 26%.
- Lower (n=25): thirds 48%, fourths 44%.
From the line to the nearest layer note (time-weighted):
- Upper: 3rd 22.3%, 6th 22.0%, 5th 15.0%, 4th 12.0%, octave 9.3%, 7th 8.1%, tritone 7.0%, 2nd 4.4%.
- By size: up to 4 semitones 20.4%, 5-9 semitones 53.1%, 10-12 16.6%, 13-19 8.2%, 20+ 1.7%.
- Lower: 6th 21.6%, 5th 20.9%, 3rd 16.6%, octave 15.2%, 7th 12.1%.
Membership in the expert chord (from tScoreChord: the last label at or before the attack, its chord_type decoded to pitch classes; for It the root is the raised 4th and the tones are {0,2,6}):
- Upper layer events wholly in the chord: 84.8% (86.3% counting only labels without bracketed changes); 85.1% per note.
- Upper baselines: line notes 74.2%, chord tones 77.3%.
- Upper held layer 95.7%, moving layer 79.2%.
- Lower layer 70.5% (80.1% on labels without bracketed changes), against a bass line at 89.0%. Lower held 97.0%, moving 62.1%.
Metric position (downbeat / other notated beat / off-beat):
- Upper layer attacks: 18.3 / 32.7 / 49.0. Upper line attacks: 15.1 / 32.7 / 52.1.
- Held layer: 34.4 / 41.1 / 24.4, and 85.4% of held attacks coincide with a line attack.
- Moving layer: 10.8 / 27.6 / 61.6, with 37.9% coinciding.
- Overall, 51.5% of upper layer attacks coincide with a line attack.
- Lower layer: 24.2 / 35.8 / 40.0, with 42.5% coinciding.
The other staff silent (when the staff is not the hand):
- Upper: 62.8% of upper layer attacks, and 46.0% of upper layer time, fall while the lower staff is silent. The baseline is 18.8% of upper-staff sounding time; chord tones fall there 33.2% of the time.
- Per sonata this is bimodal (sonatas with at least 10 events): q1 4%, median 41%, q3 96%. K 21, K 19, K 13, K 14, K 20 and K 10 are at 100%.
- In 3/8: 79.4% of attacks and 66% of layer time.
- Lower: 17.4% of attacks and 6.6% of time fall while the upper staff is silent, against a 4.6% baseline.

CAVEATS
- Roles follow the top-greedy line. Where the moving figure lies under a held top note, it is called the layer. A reader who calls the busier voice the line swaps the roles but not the coverage.
- Chord membership ignores the label's bracketed changes, such as (64), (+9) and (4). The rate on labels without them is given alongside.
- The 2/2, 12/8 and 6/8 sonatas (10 in all) enter only the pooled figures.

FILES (scratchpad; the repo was not touched): C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\layer\
- layer_models.py: line rule, segments, model checks.
- analyse.py: tables, residue, layer facts.
- probe6.py to probe10.py: speed split, residue listing, co-attack model, gain concentration, held-only and moving-only coverage.
- gatecheck.py: the gate-length check.
- out\report.txt: the full tables.

===== headline_claims
[
 {
  "claim": "M0 (one note at a time per staff, what the generator did before G3d) represents only about 3 in 5 upper-staff bars",
  "value": "upper 3195/5242 = 61.0% pooled (3/8: 1722/2551 = 67.5%); lower 3148/4682 = 67.2% (3/8: 1627/2252 = 72.2%); M0 keeps 79.4% of upper notes",
  "how_measured": "Staff-bar = notional bar window (onset - (beat-1) x beat-unit) holding at least 1 onset of that staff. The bar is M0 iff no segment between consecutive onset/release/bar-line ticks has 2 or more sounding notes. 66 sonatas; K31, K33 and K51 excluded for metre changes; 210 zero-length unison duplicates excluded."
 },
 {
  "claim": "Lockstep chord tones (M1) lift coverage to 77% upper and 92% lower; the upper-staff gap is not chords",
  "value": "M1 upper 4016/5242 = 76.6% (3/8 84.1%, 3/4 53.7%); lower 4307/4682 = 92.0%",
  "how_measured": "Greedy top (or bass) line. A chord tone has exactly the line note's onset and release. M1 passes iff no segment has a sounding note that is neither the current line note nor one of its chord tones."
 },
 {
  "claim": "A single-note layer with its own rhythm (M2, K=1) reaches about 97-99%; K=2 adds under 2 points and K=3 almost nothing",
  "value": "M2(1) upper 5103/5242 = 97.3%, lower 4644/4682 = 99.2%; M2(2) 99.1% / 99.6%; M2(3) 99.3% / 99.7%",
  "how_measured": "In each segment the occupants (sounding notes other than the current line note and its chord tones) must number at most K, share one (onset, release), and lie below the line (above it for the lower staff). A bar passes iff all its segments pass."
 },
 {
  "claim": "Letting layer notes move independently (M3) gains at most 0.6 points over lockstep M2; the residue at M3(3) is 4 staff-bars, all line/layer crossings",
  "value": "M3(2) - M2(2) = +31 upper and +11 lower bars. Failing M3(3): 4 of 9,924 staff-bars, namely K22 bars 17 and 18 (upper, a 16th line crossing below a held 8th voice) and K44 bars 94 and 99 (lower, F4 leaping over a held C4). No bar ever needs more than 3 layer notes.",
  "how_measured": "Same segment check without the shared-(onset, release) condition, then listing every bar that fails at K=3 together with its cause (crossing vs more than 3 occupants)."
 },
 {
  "claim": "The M2-over-M1 gain is broad in the upper staff and concentrated in the lower staff",
  "value": "Upper +1178 bars (+22.5 points); 52/66 sonatas gain; top-5 sonatas hold 22% of the gain on 10% of the bars; per-sonata median +18 points. Lower +357 (+7.6 points); top 5 (K87, K92, K52, K57, K8) hold 43% of the gain on 9% of the bars; mostly 3/4 (+29.7 points)",
  "how_measured": "Per sonata: count of M2(2) bars minus M1 bars, sorted by gain; share of the total gain held by the top 5, set against their share of all bars."
 },
 {
  "claim": "The layer is mostly a single voice and is not mainly a held layer: by count, two thirds of layer events are faster than the line",
  "value": "Upper layer events: 93.9% single notes. Duration divided by the mean overlapping line-note duration: faster 65.7%, slower 31.0%, median 0.50. By layer time: slower 53.1%, faster 41.6%. A held-only layer covers 86.5% of upper bars vs 99.1% for M2(2)",
  "how_measured": "Layer events are notes classed layer that pass M2(2), grouped by (onset, release). The ratio is the event's duration over the mean notated duration of the line notes it overlaps. Held-only coverage is M2(2) with every occupant at least as long as its overlapping line notes."
 },
 {
  "claim": "Two-note layer events are thirds, not sixths",
  "value": "Upper n=226: thirds 87.6% (127 minor + 71 major), octaves 5.8%, sixths 0.4%; in 3/8 (n=47): thirds 72%, octaves 26%",
  "how_measured": "Semitone distance between the two notes of every 2-note M2(2) layer event, reduced to an interval class."
 },
 {
  "claim": "Layer notes are more chordal than the line itself",
  "value": "Upper layer events wholly in the expert chord 84.8% (labels without bracketed changes 86.3%), vs line notes 74.2% and chord tones 77.3%; held layer 95.7%, moving layer 79.2%. Lower layer 70.5% vs bass line 89.0%",
  "how_measured": "Last tScoreChord label at or before the attack tick; chord_type decoded to pitch classes above root_pc (M, m, o, +, Mm7, mm7, MM7, mM7, o7, %7; It = {0,2,6} above the raised-4th root); an event counts if every note's pitch class is in the set."
 },
 {
  "claim": "The upper-staff layer appears mainly where the left hand is silent (the staff is not the hand)",
  "value": "62.8% of upper layer attacks and 46.0% of upper layer time fall while the lower staff is silent, vs 18.8% of upper-staff sounding time at baseline; 3/8: 79.4% of attacks; per sonata bimodal (q1 4%, median 41%, q3 96%; K13, K14, K19, K20, K21 at 100%)",
  "how_measured": "Union of the other staff's sounding intervals. An attack counts as silent if no other-staff note sounds at that tick; time is the ticks of M2(2)-passing segments with at least 1 occupant that the other staff does not cover."
 },
 {
  "claim": "The MIDI gates are notated lengths, so nothing needed normalising",
  "value": "92.6% of top-note releases equal the next top onset exactly; every gate length is a straight, triplet or quintuplet note value; every gap is a notated rest (720, 1440, 360 ticks and so on)",
  "how_measured": "Denominator of (release - onset)/5760 for every non-junk note; per actuator, the top note per onset with its release compared to the next onset."
 }
]

===== design_implications
1. Build M2 with K=1 first. Give each staff a line, M1 chord tones (one tone in 10% of upper line notes, two or more in under 1%), and ONE subordinate layer voice with its own onsets and releases. That moves upper coverage from 61% (today's M0) to 97.3%, and lower from 67% to 99.2%. Add a K=2 lockstep doubling, almost always a third, as an option (+1.7 / +0.4 points). Skip K=3 and the free layer (M3): together they are worth at most 0.6 points, which is under the E011 2% bar.

2. The layer must have its own rhythm, not just its own releases. A layer tied to line onsets explains only 40% of the gain over M1.

3. The layer must support two behaviours, not just the "held layer" a peer would read.
- HELD: slower than the line, 85% attacked together with a line note, 96% chord tones, 34% on the downbeat.
- MOVING: a broken figure under a held top note, faster than the line, 62% off-beat, 79% chord tones. The models are K 21, K 25, K 7 and K 27.
Either behaviour alone covers only 84-87% of upper bars. Model the behaviour as a per-passage parameter of the layer.

4. Forbid crossings between line and layer outright. That costs 4 of 9,924 staff-bars.

5. Condition the upper-staff layer on the left hand. 63% of upper layer attacks fall while the lower staff is silent, against a 19% baseline, and per sonata the split is bimodal. The layer is often the left hand's part written in the treble staff. A per-hand planner should decide either "LH rests, so RH takes line plus layer" or "LH plays, so RH stays M0/M1". It should not add a layer on top of an active left hand by default.

6. The lower staff barely needs a layer except in 3/4. M1 already covers 92% pooled and 95% in 3/8; the M2 gain sits in K 87, K 92, K 52, K 8 and K 57, as a held bass under moving upper notes.

7. For the 3/8 priority: M1 plus a 1-note layer covers 98.6% of upper bars. The 3/8 layer statistics are dominated by K 21 (38% of 3/8 layer events, triplet-16th arpeggios). Leave K 21 out, or weight by sonata, before mining durations from the 3/8 layer.
