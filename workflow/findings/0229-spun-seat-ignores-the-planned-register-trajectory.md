---
id: 0229
slug: spun-seat-ignores-the-planned-register-trajectory
severity: high
disposition: implemented
scope: src/realizer/spun_bar.py, src/realizer/spun_seat.py, src/composition_model/device_schedule_model.py, workflow/tools/lawcheck
rules: [L025, L003, A007, A005]
blocked_by: []
---

# The spun seat never reads the planned register trajectory, so every bar is seated at ONE fixed target — and an illegal octave "repair" was added to paper over the joins

Supersedes [#0175](0175-spun-figure-seam-register-leap.md) and
[#0187](0187-spun-applied-dominant-register-leap.md), and **replaces this finding's own former
diagnosis** (drawn-cell reach vs the figure compass), which measurement on 2026-08-01 showed to
be a minority mechanism aimed at the wrong layer.

**Operator ruling 2026-08-01: the "repair" IS the root cause. Moving octaves after the fact to
close a join is the defect, not a mechanism that unfortunately fails to fire.**

## The law it breaks

`_thread_bar_octave` (`figuration_spun_bar.py:66-94`) shifts an already-rendered bar by a whole
octave toward the previous bar's last note. **L025**:

> Octave must be explicit. […] **No function may infer a MIDI octave from proximity, register
> bounds, prior pitch, or any contextual guess.** The caller owns the octave; the function
> returns one deterministic result or asserts. `place_near` and all semantic equivalents are
> forbidden. A pitch is either exactly correct or wrong; there is no such thing as the nearest
> correct pitch.

`_thread_bar_octave` violates **all four** clauses in nine lines:

| clause | the code |
|---|---|
| proximity | `k_ideal` = *nearest* whole octave to `diff` |
| prior pitch | `diff = prev_last_midi - first_midi` |
| register bounds | `k_min`/`k_max` from `inst_low`/`inst_high` |
| `place_near` equivalent | "shift the bar toward the previous bar's close" |

It is also an illegal fixer under CLAUDE.md ("Any function that 'fixes' things is illegal; fix
at source"). L025 dates from the **initial commit**; `_thread_bar_octave` landed 2026-07-20 at
`99ba01a8` as the fix FOR #0175. The law's own revocation note already recorded the cost:

> **L024** — revoked by **L025** (proximity-based octave selection was **the root cause of a
> class of silent pitch bugs**; replaced by explicit octave).

The same class of bug was re-introduced by hand, seven weeks after the law forbidding it.

## Why the register is wrong in the first place (the actual source)

Two independent gaps, either of which alone produces a fixed-height figure:

1. **The spun seat never asks for the planned trajectory.** `figuration_span_frame.fig_register_target`
   exists precisely to give a per-bar figure register, and **four** figuration families read it —
   `figuration_arpeggio:123`, `figuration_chromatic:158`, `figuration_bariolage:98`,
   `figuration_scalar:107`. The spun family does not: `figuration_spun_seat._bar_bases:82` takes
   `roles.fig_target` directly — the module constant `FIGURATION_UPPER_TARGET_MIDI = 64`. **One
   fixed height for the whole piece.** That is a straight A007 fork: five families, one of them
   with its own private answer.
2. **`device_schedule_model` never draws a trajectory at all.** `draw_figuration_variety` is
   called only by `composition_model/figuration.py:365` and `sectional.py:200`. The
   device_schedule model calls neither and stamps no `gait_variant`, so even after fixing (1)
   there would be nothing to read.

So every bar of a 30-bar `prelude_fortspinnung` is seated near MIDI 64 with no memory of where
the previous bar or span went. The notes then diverge from that target anyway — the rosalia
marches within the bar, and `_DEVELOP_SEAT_LIFT` (`±12`) shoves descend/ascend spans a whole
octave — which is a *second* hand-patch on the same missing mechanism. Consecutive spans land in
different octaves, and the joins leap.

## The measurement (2026-08-01, `prelude_fortspinnung` 1007/C, `--bars 30`)

Read off the emitted `.note` against the trace's real span boundaries. Faults per the checker's
own rule (`physical_leap`, harpsichord `max_leap = 24`):

> **2 faults, both 27 st: v0 bar 21->22 (54->81) and v1 bar 5->6 (33->60).**

* **One of the two is in voice 1**, the support voice, which `_thread_bar_octave` never touches.
  A perfect fix to the figure thread leaves half the faults standing. No cell-reach or
  figure-compass account can explain it.
* Of the 9 bar seams >= 13 st, **6 are at span OPENINGS**, where the thread is disabled by
  construction — `prev_last_midi is None` -> "leaves the bar unshifted". At those bars the
  compass is irrelevant; the repair never asks.
* Only 3 seams are span-interior, where `k_range == [0,0]` genuinely blocked a shift.
* At bars 13 and 19 a down-shift **was** legal (`k_min = -1`) and went unused, refuting "no
  shift is ever available" as a general claim.

### What the former diagnosis got right, and what it got wrong

RIGHT, and independently reproduced here: #0175's cross-span carry would make 1007/C **worse** —
b19-21 closes at 54, `k_min = -1` so the carry may drop it to 42, and b22 opens at 81, widening
that join from 27 st to 39 st. That refutation stands.

WRONG: the compass framing. The proposed reject fixture (*reach > compass - 12*, i.e. > 24 st)
**fires on nothing** — every cell drawn today is 17-22 st and passes it. A fixture that cannot
fail proves nothing (E007).

## Attempted 2026-08-01 and REVERTED -- what the three cuts measured

The fix below was built and measured over a 60-point sweep (10 seeds x 6 keys, `--bars 30`).
All three cuts deleted `_thread_bar_octave` and planned the register instead; they differ in
what the plan said.

| | master | 1: +-7/bar ramp | 2: anchor plan | 3: plan through the SEAT |
|---|---|---|---|---|
| pieces composing | 59/60 (1 crash) | 60/60 | 60/60 | **60/60** |
| total physical_leap | 21 | 19 | 19 | **18** |
| at a span opening | 17 | 8 | 8 | **7** |
| v0 at a bar seam | 2 | 9 | 9 | **9** |

**The span-opening mechanism is genuinely fixed** (17 -> 7) and the crash with it: the
1/60 `SpunSuspension` note at MIDI 97 was the rosalia exhausting `_MAX_OCTAVE_WRAPS`, and a
planned anchor removes it. But faults MIGRATE to bar seams inside spans (2 -> 9), so the net
is only 21 -> 18. Reverted rather than shipped: the aggregate is within noise of the operator's
own warning not to read fault counts as quality, and the distribution change is ear-gated.

Three things were learned that the next cut must start from:

1. **Within-span continuity was `_thread_bar_octave`'s doing, not the seat's.** The b19-21
   reading that looked like cooperation (closes 78/71/54 against opens 76/69, gaps of 2) was
   the repair's output. Remove it and the same discontinuity appears one level down. Any plan
   that only fixes span boundaries will show exactly this migration.
2. **A separately-computed planning band is silently overruled by the seat.** Cut 2 planned
   anchors in `melody_register_band` while the renderer seats in `_fig_seat_window`; 35 of 60
   pieces changed and not one fault moved. Cut 3 planned *through* `voice_base_pos` over
   `_fig_seat_window` -- the renderer's own function -- which is the only version where the
   plan is authoritative (A007).
3. **The ramp is a step, not the drift.** Cut 1 ramped by the figure's within-bar march
   (measured 15 st); a sequence RESTATES a step on, and the +-7/bar ramp pushed bars an octave
   out of the singing band (Dm/1006 openings 72 -> 84, 74 -> 86).

`check_figure_has_no_gross_register_leap` is **already red on master** (1007/C, 27 st) -- it
is a pre-existing failure, not something a cut introduced.

## Fix direction

1. **Delete `_thread_bar_octave`** and its `spec.elaborate` gate. It is illegal, it is disabled
   exactly where the faults are, and it manufactures leaps of its own (measured: on 1007/C and
   9/Am it octave-drops a span's last bar to close a 10-st interior seam and creates a 26-27 st
   exterior one).
2. **Make the octave explicit and planned.** `device_schedule_model` draws a per-bar register
   trajectory (as `figuration.py` and `sectional.py` already do), and the spun seat reads it
   through `fig_register_target` like its four siblings. The trajectory must be continuous
   ACROSS span boundaries — that continuity is the thing `_thread_bar_octave` was trying to
   fake, and it belongs in the planner (A005: decisions in the planner, determinism in the
   executor).
3. **Reconsider `_DEVELOP_SEAT_LIFT`** once (2) lands: an authored trajectory can express "this
   descend span opens high" directly, which is what the `±12` was approximating.
4. The realiser asserts when an explicit octave will not fit the compass, instead of searching
   for a nearby one that does.

## Collateral: L025 has no checker

`workflow/tools/lawcheck/` ships `check_a001`, `a009`, `a010`, `ascii_only`, `frozen_dataclass`,
`l018`, `m006`, `m008`, `no_print`, `no_try` — **there is no `check_l025`**. A foundational law
with no falsifiable checker is how a nine-line violation of all four of its clauses landed and
survived three findings' worth of investigation (E007: every law gets a checker where feasible).
Note the checker must distinguish octave-from-proximity (illegal) from choosing a chord TONE
near a reference within a fixed octave frame (legal, and pervasive — `arioso_fill.py:15`
explicitly documents itself as L025-clean while calling `_nearest_chord_tone`).

## Reject fixture (E007)

No spun bar's octave may depend on any previously rendered pitch: rendering a span with a
different preceding span must not change that span's own notes. That is falsifiable, it fails
today, and it is the property `_thread_bar_octave` destroys. Plus a `check_l025` with fixtures
it must reject — `_thread_bar_octave` itself being the first.

## Provenance

Filed 2026-08-01 from the coupled #0175/#0177/#0187 work; re-diagnosed the same day after the
1007/C measurement and the operator's ruling that the repair is the root cause. The former
compass diagnosis is kept above only where it was measured and survived.

## 2026-08-01 -- the L025 COLLATERAL is closed; the finding itself is not

This finding's last section says "`workflow/tools/lawcheck/` ships ... **there is no
`check_l025`**". There is. `check_l025.py` exists, is written against `_thread_bar_octave` by
name, and rejects it correctly on the first run. It was never added to
`lawcheck_run._CHECKERS`, nor imported by `lawcheck_test` -- so every lawcheck run since it was
written reported CLEAN on the nine-line violation, and the module read as coverage while
proving nothing.

That is worse than the checker being absent, because an absent checker is visible in the
directory listing. Wired now, with the guard that makes it unrepeatable:
`check_every_per_file_checker_is_wired` derives the expected set from the directory rather than
listing it. It earned its keep immediately by catching `check_m006`, which is cross-file and
wired through `lint_paths` instead.

The checker keeps the tight scope its docstring argues for -- it catches measure-the-gap-in-
octaves-then-move, not `_skeleton._find_octave`'s search-a-range-and-keep-the-nearest. That
second shape is the wider question this finding raises and it is still open here, deliberately:
a checker that reddens the whole tree on the day it lands gets switched off instead of obeyed.

`check_l025_is_live_against_the_real_module` ties the checker to `figuration_spun_bar`, so it
must keep reporting that module until `_thread_bar_octave` is deleted. If it goes quiet without
the function going away, the checker was narrowed rather than the code fixed.

**The finding stays OPEN.** `_thread_bar_octave` is still there, the spun seat still reads the
module constant instead of a planned trajectory, and the three measured cuts still migrated
faults rather than removing them. What has changed is that the law is now enforced rather than
merely written, so the illegal function is reported the moment anyone touches that file.

### It is now coupled to #0244, and they should be decided together

[#0244](0244-figuration-emits-pitches-below-any-keyboard-compass.md) was re-diagnosed the same
day and lands on the same mechanism from below: `_fig_seat_window` reserves the cell's reach
from `sounding_low` (the physical bottom key) where six other planners budget against
`Instrument.planning_low()` (the tessitura floor the operator ruled at the fifth listening).
So the spun seat ignores BOTH the planned trajectory and the planning floor -- it does not plan
its register at all, it clamps it.

One operator decision covers both: **should the spun seat budget against a planned trajectory
and the planning floor, at the cost of moving every spun bass span?** Fixing either alone
re-runs the migration this finding already measured and reverted.

## 2026-08-01 -- the A007 fork is CLOSED; the floor is measured and refused


The A007 fork closes. figuration_spun_seat._bar_bases read roles.fig_target
directly -- a module constant -- so every bar of every piece was seated at ONE
fixed height with no memory of where the previous bar went. Its four sibling
families (arpeggio, chromatic, bariolage, scalar) all read
figuration_span_frame.fig_register_target; the spun family alone kept a private
answer.

It reads the shared accessor now, and does so where the renderer actually seats
(through voice_base_pos over _fig_seat_window) -- which #0229 measured as the only
one of three arrangements where the plan is authoritative rather than silently
overruled. Continuity ACROSS span boundaries comes free: register_targets is
indexed by ABSOLUTE bar over the whole piece, which is the thing _thread_bar_octave
was trying to fake.

Byte-identical today. With no trajectory stamped, fig_register_target returns
roles.fig_target, so this is the wiring and not the behaviour change. 341
figuration/spun/prelude checks green.

--- #0244's floor: BUILT, MEASURED, REVERTED

Substituting planning_low() for sounding_low in the seat's reservation is the
other half of the re-diagnosis, and it does not survive contact.

The harpsichord's left hand is [29, 65] with tessitura_low 41. Reserving from 41
raises the seat floor to 59 against a bass figure whose target is 52, pushes every
spun bass span up about an octave, and immediately spawns an unprepared
strong-beat dissonance -- way_of_working's FIRST HARD STOP, the coupled-space
signal. Predicted in the #0244 re-diagnosis ("it is not a one-token substitution")
and confirmed on the first run.

Reverted, and the reason is recorded in the code rather than in a commit nobody
will read: the reservation is not where the tessitura belongs. That budget exists
so the cell cannot fall off the KEYBOARD, which is a physical bound. Where the
line LIVES is the target's business.

And the target is the real question. Traced: the seat places the chord root at its
floor (~47) rather than near its 52 target, because voice_base_pos picks the
octave NEAREST the target and 47 is nearer than the next one up; the cell then
reaches ~15 semitones below the root, which lands at 32. Every step is correct by
its own contract. What is wrong is that the target names a height for the ROOT
while the thing that has to sit in the singing band is the cell's whole SPAN.

That is #0229's open question stated precisely, and it is now the only thing
standing between both findings and a fix: what should a spun bass figure's target
mean, and what should it be? It needs the ear, because every answer moves every
spun bass span.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>

## OPERATOR RULING 2026-08-01 -- the target names the cell's SPAN, not its root

**Build the span-centred target.** The register target says where the cell's whole SPAN sits;
the root is seated roughly half the cell's reach above it, rather than being placed nearest the
target itself.

This is the answer to the root cause traced on 2026-08-01: `voice_base_pos` seats the chord
ROOT nearest the target (52), the cell then reaches about 15 semitones below it, and the bottom
lands at 32. Every step is correct by its own contract -- what is wrong is that the target
governs the root while the thing that must sit in the singing band is the span.

Explicitly NOT the two alternatives, and the reasons are measured:

* raising `FIGURATION_LOWER_TARGET_MIDI` moves every bass figure equally regardless of its
  cell's reach, which is the blunt version of the same idea;
* substituting `planning_low()` in `_fig_seat_window` was BUILT and REVERTED -- it lifts the
  seat floor to 59 against a target of 52 and spawns an unprepared strong-beat dissonance.
  The reservation is a physical bound and is not where the tessitura belongs.

Already landed and available to build on: the spun seat now reads the shared per-bar
`fig_register_target` (the A007 fork with its four sibling families is closed), so a trajectory
is read the moment a planner stamps one, continuous across span boundaries by construction.

Ear-gated: it moves every spun bass span. Land it, then audition.

## 2026-08-01 -- the span-centred target is REFUSED BY THE EAR; the trajectory is the only route left

Built exactly as ruled and measured over 36 pieces plus #0244's repro; the numbers improved
across the board and the blind ear rejected it anyway. The full measurement, the A/B quotes
and the revert are recorded once, in
[#0244](0244-figuration-emits-pitches-below-any-keyboard-compass.md) -- both findings turn on
the same two cuts and the account should not be told twice.

The short of it: seating the root half the cell's reach above the target lifts the bass-led
carrier swap out of the bass. Bob, blind, called it in both directions -- "the section has no
foundation", "the exchange barely reads as an exchange" -- and diagnosed it as invertible
counterpoint inverting at the seventh instead of the double octave, so the section has a bass
and a tenor and no treble. Reverted.

**What that leaves is this finding's own fix-direction item 2, and now nothing else.** Every
other route has been built and refused:

| route | outcome |
|---|---|
| `_thread_bar_octave` (proximity octave repair) | ILLEGAL (L025), `check_l025` live against it |
| a ±7/bar ramp, an anchor plan, planning through the seat | built, measured, faults MIGRATED (17 -> 7 at span openings, 2 -> 9 at bar seams) |
| `planning_low()` in the seat reservation | built, spawns an unprepared strong-beat dissonance |
| the span-centred target | built, measured clean, REFUSED BY THE EAR |
| raising `FIGURATION_LOWER_TARGET_MIDI` | the blunt version of the span-centred target; same objection, less precision |

The A007 fork closed in the previous session: `_bar_bases` reads `fig_register_target` where
the renderer actually seats. **It has never once returned anything but the module constant,
because no planner stamps a trajectory.** `device_schedule_model` calls neither
`draw_figuration_variety` nor anything else that would, so the accessor is a wire with nothing
on the other end.

That is the whole remaining mechanism, and #0244's trace says why it is the right one: the
four low semiquavers are a **drift** (E♭2/C2 at bar 15, B♭1/D2 at bar 17, A♭1/C2 at bar 19 --
the seat following the chord root down the falling-fifths circle without re-octaving), not a
height. A single target cannot answer a drift; a per-bar trajectory can say "this span opens
in the bass and re-octaves at bar 17", which is exactly what `_thread_bar_octave` was faking
and exactly what belongs in the planner (A005).

### The operator decision this now needs

**Should `device_schedule_model` (and `prelude_arch`) draw a per-bar figure register
trajectory?** It is a planner build, not a renderer tweak, and it is the last route: the
target's MEANING is settled and refused, the reservation's floor is settled and refused, and
the repair is illegal. If the answer is no, this finding should be closed `wontfix` with the
five refusals above as its record, and `_thread_bar_octave` deleted on its own account (L025)
with the seam leaps accepted as the honest cost.

## 2026-08-02 -- BUILT. Fix-direction items 1, 2 and 3 are done; the route is measured and it is the SIXTH refusal

The per-bar register trajectory this finding is down to its last route on is built, wired,
tested and composed. It works exactly as specified and it does not cure the symptom, and the
measurement says no version of it could.

### What landed

* **`_thread_bar_octave` is DELETED** (item 1). It broke all four L025 clauses in nine lines and
  the operator ruled it the root cause. `check_l025` was written against it by name; its
  exemption in `tests/lawcheck_l025_test.py::_REFERRED_TO_OPERATOR` is gone, so
  `figuration_spun_bar.py` is now scanned like any other file, and `_REFERRED_TO_OPERATOR`
  shrank from two names to one.
* **`planner/figure_register_trajectory.py`** (item 2). The planner walks every spun bar and
  states an EXACT root MIDI -- the octave it chose -- so `voice_base_pos`'s argmin has a
  zero-distance winner and no decision left. Absolute-bar indexed over the whole piece, so
  continuity across span boundaries is structural rather than repaired. `device_schedule_model`
  and `prelude_arch` each call `stamp_figure_register` once (A007: one stamp, not two).
* **`_DEVELOP_SEAT_LIFT` moved to the planner** as `_DEVELOP_HOME_LIFT` (item 3). With an exact
  target a lift inside the seat would double-count; "this descend span opens high" is a plan
  decision, so it is planned. The seat asserts that a develop span carries a trajectory, which
  is the reject fixture for the move.
* `_skeleton.octave_seats` -- the seat's COMPLETE choice set, which `_find_octave` argmins over
  and the planner walks. One enumeration, so plan and seat can never disagree about what was
  available.
* 13 falsifiable checks in `tests/figure_register_trajectory_test.py`. One of them caught a real
  error in its own first draft: it asserted "no bar seam leaps more than an octave" and reported
  the CARRIER SWAP as a defect, which is the one place the register must leap.

### The rule, and why it is that rule

Among the octaves that seat the figure in compass AND sit within +-7 semitones of its role's
register target, take the one nearest the PREVIOUS bar's. The leash is one semitone looser than
the argmin's own implicit +-6, chosen so the register's HOME cannot move -- the ear's standing
ruling from #0244. One rule gives both behaviours: within a phase the home holds, so the figure
keeps its octave; at a carrier swap the ROLE changes, the home jumps 64 <-> 52, and the leash
forces a deliberate octave event exactly there.

**Amended 2026-08-03 — the rule above holds only where the bar rotates IN PLACE.** It was derived
against a `state` seat, where a bar's head and its close sit in the same register and "the previous
bar's register" therefore has one value. A `develop` bar does not rotate, it MARCHES: its close is
up to `2 * (down_reach + cushion)` semitones from its head, so a chain threaded through HEADS is
threading a staircase, and it optimises a quantity neither the ear nor `physical_leap` reads.
Measured on `invention_schedule` C/1003 bar 22, where seats 69 and 81 both sat inside the leash of
a descend home of 76: prev-proximity took 69 by two semitones, the bar marched down its reserved
window to 53, bar 23's root admitted the single seat 79, and voice 0 leapt 26 semitones against a
physical ceiling of 24. 69 is the exact octave `_DEVELOP_HOME_LIFT` exists to keep a descend span
out of, so the greedy tie-break was defeating the register statement made one line earlier. In a
MARCHING bar the two ranking terms therefore reverse: the lift is the statement and continuity is
its tie-break. Over Am+C seeds 1000-1005 that moves 3 planned bars of 356, all `descend`, closes
the one hard error and adds no fault line anywhere; the whole prelude family is byte-identical
because not one of its develop bars has two seats inside the leash. Comparing against the previous
bar's CLOSE instead of its head was the other candidate and is refuted: bar 21 closes at 65, and
|69-65| = 4 beats |81-65| = 16, so it takes the low octave harder.

### The measurement, which is the point

874 spun bars over 36 pieces, on the SEAT's own chosen root, using the engine's own seat window:

| rule | median\|d\| | mean\|d\| | P(octave event) | home spread |
|---|---|---|---|---|
| argmin to a constant (what this replaced) | 5.00 | 5.14 | 0.329 | 4.85 |
| planned, leash +-7 (shipped) | 5.00 | 5.02 | 0.314 | 4.95 |
| planned, leash +-12 | 5.00 | 4.68 | 0.286 | 5.75 |
| **OPTIMAL, global lookahead, NO leash** | **5.00** | 5.27 | **0.176** | **7.93** |
| Bach WTC preludes | 2.46 | 3.26 | 0.148 | - |

The median is 5.00 at every band AND under the global optimum. A register target owns only the
seat's octave; 5 semitones is the falling-fifths root motion, and re-octaving can turn a
5-semitone step into a 7-semitone one but never into a 2-semitone one. The one thing the lever
CAN buy -- an octave-event rate near Bach's -- costs a home spread of 7.93 against 4.85, which is
the span-centred seat Bob refused twice, arrived at from the other direction.

Two further facts from the same sweep, both load-bearing:

* **The seat has no freedom to use.** Two seats fall inside the +-7 leash on 15.2% of spun bars;
  on 66.7% exactly one does, and on 18.1% none does and the compass decides outright. At +-6 --
  the argmin's own window -- a choice exists on 1.6% of bars.
* **The seat is the JAGGEDEST layer.** Its own root moves a median 5.00 where the emitted bar
  mean moves 4.62: the cell rotation and the rosalia DAMP the seat. So the trajectory is aimed at
  the right layer, and that layer has nothing left to give.

### What the compose confirmed (36 pieces, predicted before it was run)

| | master | branch |
|---|---|---|
| pieces composing | 35/36 | **36/36** |
| hard errors | 1 (`physical_leap`) | **0** |
| median \|delta register\| (emitted) | 4.06 | 4.00 |
| P(octave event) (emitted) | 0.279 | 0.262 |
| running notes below MIDI 41 | 84 | **63** |
| lowest running note | 31 | **33** |
| warnings | 22 | 29 |

The crash is gone: the `SpunSuspension` note at MIDI 97 on C/1000 was the rosalia exhausting
`_MAX_OCTAVE_WRAPS`, and this finding predicted a planned anchor would remove it. So did the one
`physical_leap` error. 32 of 35 comparable pieces moved notes.

**Against that: a follow-on fault, which is way_of_working's first hard stop.** 4 new
`exposed_second` warnings, a kind master does not produce on this slice, every one of them on a
DEVELOP span -- so the `_DEVELOP_HOME_LIFT` move is what spawned them; plus `unprepared_dissonance`
22 -> 25. Reported, not chased.

### What this leaves

The residue is filed as [#0265](0265-register-gap-is-the-harmonic-plans-root-motion-not-the-figures-anchor.md):
the register gap is the HARMONIC PLAN's root motion. (Filed first as an ANCHOR defect and
rewritten the same day: `vHarmony` says our roots move by a fifth on 66% of bars against Bach's
19%, and the root-motion mix predicts the register statistic on both sides with no free
parameters -- Bach's figure is root-anchored too.) That is where the 2.46-vs-5.00 lives, and it
is not reachable from any register target OR from the figuration layer at all, which is why all
six routes above failed.

**Disposition: this finding's own fix direction is implemented in full.** Whether the branch is
kept is the ear's call and the operator's -- the metrics do not make the case for it, and the
honest summary is a crash and a hard error removed, a follow-on warning class introduced, and the
register statistic unmoved.

### The EAR, blind: the branch wins 2 of 3, and Bob states the thesis himself

Bob was given three unlabelled A/B pairs (`prelude_fortspinnung` G/1000 and Dm/1000,
`wtc_prelude` F/1001), orientation shuffled, told only that the readings differ in where the lines
sit, and given nothing else -- no goal, no diff, no context.

| pair | he kept | that is |
|---|---|---|
| G/1000 | X | **master** |
| Dm/1000 | X | **the branch** ("and it is the close one") |
| F/1001 | Y | **the branch** ("and it isn't close at all") |

His overall reading, arrived at independently:

> The reading I kept, every time, is the one where register moves in SPANS and the one I threw
> away is the one where it moves PER BAR. [...] pair 2 Y lifting bars 26 and 28 while leaving 27
> alone is the clearest specimen, an octave up and down and up in three consecutive bars, which is
> a mechanism showing through the music.

That specimen is master's per-bar argmin, described from the notes alone by someone who did not
know it existed. It is the thesis of this cut, confirmed by the oracle rather than by a metric --
which matters, because the metrics do NOT make the case (the seat's median per-bar move is
unchanged at 5.00).

On `wtc_prelude` F/1001 the win is large and it is not where the change was aimed. Bars 14-22 are
the bass-led SPIN, where the upper voice holds a sustained line. Master's held line
"wanders in a fifth-wide band with no direction at all" and takes an unprepared minor-ninth leap;
the branch's climbs an octave across the span to the piece's apex. The trajectory moved the
FIGURE; the support seats against it, so the exposed slow line inherited the shape. The audible
gain is in the voice the change does not name.

**And he confirmed the follow-on fault, blind, without being told there was one.** He rejected
G/1000's branch reading partly on its bar 15 -- "the right hand plays F-sharp 4 against a held
E4. Two semitones. Sustained." That is exactly one of the four new `exposed_second` warnings this
cut introduced, and it is exactly the bar the checker names. The metric and the ear agree on the
cost.

He also finds the same defect in MASTER's reading of Dm/1000 (bar 13, three semitones), so it is
not a regression this cut owns -- it is a standing defect of the seat that this cut makes visible
in a new place. Filed as
[#0264](0264-the-figure-seat-picks-its-octave-without-looking-at-the-other-hand.md): the figure's
octave and the support's octave are chosen independently, three lines apart in the same function.

His third observation -- an apex placed in the first two thirds leaves the ending grey -- is
[#0207](0207-dramaturgic-arc-planned-but-inaudible.md) phase 2, named from the notes.

**Where that leaves the branch:** 2 of 3 to the ear, a crash and a hard error removed, the
register statistic unmoved, and one new warning class whose cause is #0264 rather than this
mechanism. Keeping it is the operator's call and it is not a landslide either way.

## Resolution

Implemented and merged to master 2026-08-02 (integration log
`workflow/archive/completed/20260802-173602857017_integration-figreg-trajectory-merged-to-master-a.md`;
blind ear 2/3 to the branch). Fix-direction items 1–3 all landed:

* `_thread_bar_octave` **deleted** (L025); only a tombstone comment remains at
  `src/realizer/spun_bar.py:115-125`, and `check_l025` scans that module clean.
* The per-bar register trajectory is `src/planner/figure_register_trajectory.py`
  (`plan_figure_register`/`stamp_figure_register`); the seat reads it through
  `src/register/span_frame.py:77 fig_register_target` and seats via
  `src/realizer/spun_seat.py:144 _bar_bases`. The A007 fork with the four sibling
  families is closed.
* `_DEVELOP_SEAT_LIFT` moved to the planner as `_DEVELOP_HOME_LIFT`.

The VM migration since (`2bf281de`) relocated the code (`figuration/figuration_spun_*.py`
→ `realizer/spun_*.py`) and consolidated stampers: `src/composition_model/device_schedule_model.py`
is now the SOLE stamper (the former `prelude_arch` site is deleted), which strengthens the
A007 "one stamp" invariant this finding demanded.

The residual jaggedness (seat median 5.00 vs Bach 2.46) is NOT this finding — it is the
harmonic plan's root motion, filed and itself resolved as
[#0265](0265-register-gap-is-the-harmonic-plans-root-motion-not-the-figures-anchor.md). No
code work remains here.
