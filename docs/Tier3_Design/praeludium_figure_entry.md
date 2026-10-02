# The praeludium figure's barline entry -- design (2026-09-29)

Status: **BUILT 2026-09-29, released by the operator's ear** (§7): Bob refused the prototype (§6), the operator heard
the five pieces Bob read and ruled *"toccatas are all approved"*, and the build reproduces them note for note. Owner:
session `leapbass-gesture` (operator 2026-09-29: "work it here", the lever the leaping bass's third attempt found
upstream of the bass, `prelude_break_plan.md` §5.3 "The third attempt"). §6 stays the record of what Bob heard and
the root it points at.

**LIVE, and since the parts core's M1 (M1-S, 2026-10-01) planned inside fill 1 of the line plan
(`figure_memory.md` S3.5, S6).** The key, the rows and the programme are unchanged: `figure_entry: voice_led` on
`leaping_bass_2v`, the programme `planner.figure_entry_plan`, its rows and candidates `planner.spun_runner_entry` (the
rows/candidates half of `composition_model.device_schedule_entry`, which is deleted), on the `BarSeat` that
`stamp_figure_register` hands fill 1. What moved is where the choice lives: it is recorded on the bar's runner window
(`RunnerPlan`: the opening member and the shift) instead of `GaitVariant.figure_entries` (deleted), the window's
notes are built at plan time by today's builder (`realizer.spun_bar`, its one caller now the runner plan), and the
render emits them. `admitted_shifts` moved beside `REGISTER_LEASH` (`planner.figure_register_trajectory`), its
shifts `common.domain_figure_entry.FIGURE_ENTRY_SHIFTS`. **M1c (2026-10-02): the programme IS LINE's layer b0**
(`planner.spun_runner_line.approved_line`): b0 equalled it on all 201 voice-led rows and `planner.figure_entry_plan`
was deleted; LINE generalises it to every statement seam of the part (`figure_memory.md` S3.0, S3.2), run by
the carry (`planner.spun_runner_carry`).

**Across a PHRASE BREATH (stage BR.1, 2026-10-01; the BR design's S4.4, critique 2 build m1)** the programme prices
no barline the breath frees: every bar whose downbeat lies in the breath's (P, barline] -- the barline into a landing
bar (its approach and landing no longer sound the raw figures the price reads) and the barline after the release --
is a FREE entry (`planner.spun_runner_entry.free_bars`, read by LINE's `line_step`). A free bar's barline is an unpriced
transition: no barline move, no fifth-after-fifth, no loop window across it, so its tie-breaks alone choose (the
third, at the trajectory's octave). It is the register authority's entry-after-breath licence, "a resting hand
repositions free" (`planner_authority_rejected.md` S8; `register_authority.md`). The next bar's own transition is
priced as before, its loop window reaching back across the breath.

## 1 · What Bob hears, and the one mechanism under it

Bob read ten praeludia blind on 2026-09-29 (five of master, five with a simulated bass) and named, first in every one,
the running figure "transposed as a block, not voice-led": register cliffs at the barline, "the tune is the bass a
tenth higher", planed seventh chords. The figure is built per bar from the chord ROOT: the planner names the root's
octave (`planner.figure_register_trajectory`), the realizer opens the bar on the chord's THIRD
(`realizer.spun_cell.figure_opening_offset`), rotates up to three chord tones rising from it
(`rotation_anchors`) or marches from it (`spun_rosalia`), and tiles the cell. Nothing in that chain reads where the
previous bar ENDED. The trajectory module already named this, before this session: *"the register's real jaggedness
is the figure's ANCHOR, not its octave, and that is a different finding."*

## 2 · The corpus fact

The running figure, bar by bar (`corpus/canonical.db`, the 20-movement motion-prelude slice, 467 bar pairs), against
`praeludium` seeds 1-90 on master (1,753 soprano-led bar pairs):

| | slice | ours |
|---|---|---|
| travel inside the bar, median \|last - first\| | 5 st (+44% / -48%) | 5 st (+39% / -42%) |
| opening-to-opening, median \|next first - first\| | 4 st | 5 st |
| barline, \|next first - last\| <= 2 st | **51%** | **21%** |
| barline >= a minor sixth | **16%** | **40%** (an octave or more 21%) |
| the bar opens a third over the bass / a sixth / fifth or octave | 38% / 21% / 18% | 86% / 11% / 2% |

The bars travel alike and the openings move alike; the barline alone differs. Since *barline = opening move -
travel*, Bach's next bar opens where the figure ENDED -- the opening follows the figure's own travel -- while ours opens
wherever the root and its seat put it, independent of the travel, so two five-semitone quantities subtract at random.
The member is not the fault: BWV 850 opens on the third in 68% of its bars and still steps across 88% of its
barlines. (Tools: the session's `barshape.py`, `barline.py`, `opening.py`; each reads the running actuator of every
slice movement, one pitch per onset, the highest.)

## 3 · The design

**The planner plans each bar's figure ENTRY -- its opening member and its octave -- as an explicit choice**, for a
texture that declares it. As built (§7):

- **(a) Where.** The texture preset's `figure_entry` key (`data/grammars/device_schedule/textures/`, definitions.md §
  *Figure Entry*): `voice_led` on `leaping_bass_2v`, the praeludium's texture, and `rotation` -- today's entry, the
  third at the trajectory's octave -- on every other. A texture fact, not a genre name (M010). The plan is stamped by
  `composition_model.device_schedule_entry`, the sixth and LAST of `device_schedule_stamps.stamp_spans`' passes, and
  carried per ABSOLUTE bar on the register carrier (`GaitVariant.figure_entries`, `common.domain_figure_entry.
  FigureEntry(member, shift)`), beside `register_targets`. The rows are the whole bars (a bar the harmony splits is
  not one) of every spun span whose runner sounds ABOVE its second voice; a figure below keeps the root, which is the
  bass's (a figure above opening on it doubles the downbeat root at the octave, `_UPPER_FIGURE_OPENING`'s reason).
  *(Since M2, 2026-10-01, a praeludium has no figure below: its migration is forbidden, and a foundation D.solo has no
  second voice. So every whole bar of a praeludium's accompanied spun spans is a row, the former run bars included.)*
  *(Since the parts core's M1 the rows are built and planned inside fill 1, `planner.spun_runner_entry`, and the
  choice is recorded on the bar's runner window, `RunnerPlan`; `device_schedule_entry` and `figure_entries` are
  deleted -- the banner above.)*
- **(b) What it chooses** (`planner.figure_entry_plan`). Per row, the member -- the third or the fifth over the seated
  root -- and a whole-octave shift of the figure's seat among those the trajectory's own `REGISTER_LEASH` admits around
  the bar's home (`admitted_shifts`, off the bar's decision `planner.figure_register_trajectory.plan_bar_seats` /
  `BarSeat`, the one statement both plans read). A dynamic programme over the piece, its state the last two entries:
  the cost is the barline move from the previous bar's last raw note to this bar's first, ties to the third, then to
  the trajectory's octave (1 : 0.01 : 0.001, in integers); a fifth never follows a fifth across a barline; no entry
  closes a hard literal loop over the last three bars (the checker's own scanner).
- **(c) One statement of the figure's geometry.** Each candidate is the bar's RAW figure built by the realizer's own
  builder (`realizer.spun_bar.bar_raw_figure`: the rotation or the rosalia, the relief rhythm, no strong-beat snap, no
  weave) on the seat the render reads (`register.support_seat.figure_seat`), opened by the rule the render reads
  (`realizer.spun_bar.entry_opening`); a candidate with a note outside the runner's compass is not one. The design had
  the geometry MOVE to `register/`; the build reads it where it lives, as `composition_model` already reads the realizer
  (`device_schedule_model`, `device_schedule_seat`), so no module moved and the plan cannot name an opening the render
  does not build.
- **(d) The realizer reads the plan** (`realizer.spun_gesture._spin_window`). A named bar's FIGURE seat moves by the
  entry's octaves and opens on its member (`rotation_anchors` and the rosalia take an explicit `opening_offset`); the
  second voice's seat stays the trajectory's. An unnamed bar opens on today's rule. *(Since the parts core's M1 the
  render builds no figure: fill 1 builds each window at plan time with the same builders and records the bar's seat,
  shift included, on its `RunnerPlan`; the second voice's support is seated against that planned root
  (`register.support_seat.planned_runner_root`, `figure_memory.md` S3.4), and `_spin_window` is deleted.)*

What it does not touch: the harmony (the walk), the leaping bass (it re-reads the new figure through its existing
authority), the strong-beat snap, the quality-tone weave (both still act on the built bar; the weave may move the
close by a step, which the plan's estimate ignores), the develop LIFT, any genre but the praeludium.

**Refined in simulation, before any build (2026-09-29).** Each soprano-led figure bar of real composes was recorded
and re-rendered by the real builder with its opening member and octave changed (re-rendering the third reproduces
637 of 637 bars). Measured over `praeludium` 1-30, the barline within two semitones / a sixth or more:

| entry | <= 2 st | >= 8 st |
|---|---|---|
| master (the third, the trajectory's octave) | 25% | 33% |
| member only (third or fifth) | 38% | 25% |
| member x an octave either side, weighted | 43-63% | 20-7% |
| **member x the octaves `REGISTER_LEASH` admits around the bar's home** | **43%** | **22%** |
| the same, a fifth never after a fifth | 41% | 24% |
| the same, greedy bar by bar instead of the programme | 36% | 27% |
| Bach's slice | 51% | 16% |

The weighted octave rows reach Bach but only through a tuned weight -- refused (the method's knob stop); the octaves
are the trajectory's OWN leash, no new number. Two rules bind the choice: **a fifth never follows a fifth** (a fifth
over the bass's root at two downbeats running is parallel fifths between the outer voices), and -- found as the
prototype's first follow-on fault, G/8 bars 2-4 and D/23 bars 17-19, a whole bar's figure repeated three times --
**no entry may close a hard literal loop** over the last three bars (the checker's own scanner, `find_loops_in_notes`,
read on the raw figure), which makes the programme's state the last two choices. Choosing on the RAW geometry
(rotation or march, the relief rhythm; no strong-beat snap, no weave) gives the same result as choosing on the full
builder, whose first and last notes it matches in 1,406 of 1,428 bar variants: the planner needs the geometry alone.

**The prototype, composed** (the programme's choices applied inside the real builder in a second compose pass;
master's leaping bass re-rendering against the new figure; seeds 1-30): 30 of 30 compose, **0 errors** (F/10's bass
loop gone with the figure it looped under); barline <= 2 st 24% -> 39%, >= a sixth 33% -> 25%; opening-to-opening
<= 2 st 31% -> 38% (Bach 37%); the same opening as the previous bar 34% -> 22% (Bach 18%); openings a third 71%, a fifth
16%; the bar's own travel unchanged; the hands leaping together (>= a fourth, one onset) 107 -> 89 in two-strike bars,
72 -> 41 in three, 93 -> 93 in four.

## 4 · Predictions (praeludium seeds 1-30, organ, against master)

- P1. Every other genre byte-identical (the Q1 sets; prelude 1-60).
- P2. The figure's barline moves: within two semitones in at least 45% of soprano-led bar pairs (21%), a sixth or more
  in at most 20% (40%); the per-bar travel's median stays 5 st (it is the cell's).
- P3. Openings: the third 50-70%, the fifth the rest; never the root above a bass.
- P4. The register home unchanged: the per-bar root octave inside `REGISTER_LEASH` of home in every bar (hard).
- P5. 0 checker errors beyond master's two (F/10, C/46, the leaping bass), no refusal.
- P6. The leaping bass's pair measure (the hands leaping >= a fourth the same way at one onset) does not rise: fewer
  figure leaps into the downbeat leave the bass more room.
[refuted by: a piece of another genre moving; P2's bands missed; a root opening above a bass; a leash breach; a new error]

## 5 · The gate

Bob reads the moved pieces and master's same pieces blind under one prompt (the runbook's inherited-fault protocol);
the change is judged on the faults it removes and adds. Chaz attributes. The operator's ear rules on anything Bob
cannot read.

## 6 · The prototype, read -- and the stop (2026-09-29)

Bob read the prototype's G/1, G/15, F/10, D/23 and A/12 blind, under the prompt his master reads of the same five had
(the inherited-fault protocol). All five NOT FIT, as master's were; the harmony that circles, the literal bar repeats
and the unresolved dominants are inherited in every one. What the entry plan changed:

- **Removed or reduced:** F/10's "the figure shunted as a rigid block, jumping up to a ninth at the barline" is gone
  (its bars 1-6 now "rise, and arrive"); A/12's block slides shrink to bars 2-4; G/1's register resets are fewer.
- **Introduced, every one by the FIFTH opening:** the cell outlines a triad FROM its opening note, so a fifth opening
  sounds the dominant triad over the tonic ("A over D", D/23); on a diminished chord the fifth is a TRITONE over the
  bass's root (A/12 bar 9's downbeat, D#4 under A5); a fifth on the last beat runs into a fifth opening, parallel
  fifths across the barline (G/1 bars 7-8, 27-28); and master's leaping bass, re-reading the new figure, left the root
  (D/23 bar 2 has no D).

Without the fifth -- the third always, the octave chosen among those the trajectory's leash admits -- the barline
moves within two semitones 25% -> 28% and by a sixth or more 33% -> 29% (seeds 1-30): marginal, because the member
is where the freedom was. The first follow-on fault ends the attempt (way_of_working.md).

**What it points at.** Bob's reads of master and of the prototype name one root, in G/15's words: *"the figure is
stamped onto each chord in the same way rather than voice-led from the bar before"*, so the chorale implied behind it
moves in parallel blocks (the planed sevenths, the parallel tenths over the bass, the block slides). The barline entry
is one symptom of it. The figure is a CELL TRANSPOSED per chord (`spun_cell._cell_positions`: the drawn intervals
applied literally from a rotation anchor); a pattern prelude such as BWV 846 arpeggiates a VOICE-LED chorale, whose
voices hold common tones and step to the next chord's, the arpeggio's rhythm and order being the fixed part. Moving
the figure from the first model to the second is a change of the figure's generative model, not a knob on it.

## 7 · His ear, and the build (2026-09-29)

The five prototype pieces Bob read (§6) were delivered for the operator's ear
(`d:\downloads\serenda\toccata_figure_entry\`: G/1, F/10, A/12, G/15, D/23, organ). He ruled
*"toccatas are all approved"*, overruling Bob's NOT FIT: Bob holds the operator's ear by delegation (CLAUDE.md,
Pipeline step 4), and the operator's own hearing supersedes it. The same day, asking what was toccata in it, he
renamed the genre `praeludium` ("rename it Praeludium").

The build (§3, as built) reproduces the prototype rather than re-deriving it:

- **Note for note.** `praeludium` seeds 1-90 (organ) against the prototype's composes: **89 of 90 `.note` files
  identical, the five he approved among them.** Seed 25 differs in its last two bars (35-36): two paths cost exactly
  the same (a fifth then a third, or a third then a fifth), and the prototype's floating-point costs broke the tie by
  rounding; the build's integer costs break it by the programme's order. Not an audition piece.
- **Every other genre byte-identical** (P1): Q1 sets A, I, X, CN, CS, C, V, S, P13, R, AA and B (the published
  bundles), 838 files identical between master and the build; the five that differ are refusal messages naming the
  checkout's own path.
- **Errors** (P5): one in 90, C/46's leaping-bass loop, master's own; F/10's is gone, as in the prototype.
