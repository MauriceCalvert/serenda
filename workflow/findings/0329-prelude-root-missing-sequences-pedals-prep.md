---
id: 0329
slug: prelude-root-missing-sequences-pedals-prep
severity: medium
disposition: implemented
scope: src/realizer/spun_cell.py, src/realizer/spun_bar.py, src/realizer/spun_gesture.py, src/realizer/spun_parallel.py, src/realizer/spun_peer.py, src/realizer/spun_support.py, src/realizer/spun_suspension.py, src/checker/piece_checker_harmony.py
rules: [D010, E010, L030]
blocked_by: []
---

# The prelude body leaves the moving chord's ROOT unsounded in three thin-2-voice textures

**⚠️ DESIGN-FIRST, ear-gated — this is the #0314 core on the PRELUDE (device-schedule) path.**
Finding #0314 is IMPLEMENTED for the INVENTION episode renderer only; the prelude/device-schedule
figuration path is a separate renderer and its version of "a thin 2-voice texture does not state the
moving chord's root" is untouched. History (the #0314 UPDATEs) shows this class is a graveyard of
disproven quick fixes — design the register reconciliation on paper FIRST (see § *sound-the-root*).

## The fact (repro: `compose --genre prelude --seed N`, on master @7bc6e488)

After the 2026-08-24 prelude error-drive (`s/prelude-seeds-clean`: 7th-gate → 3/4, retrieved-masked
exemption, forbid non-tonic-pedal openers, spun_parallel crash, #0316 seam), seeds 1/2/4/5/6/10 are
error-clean and the residual **13 errors are all `chord_not_stated`, the ROOT (or a quality-naming
dim-5th) unsounded** — three distinct sub-cases:

1. **Sequence (locked parallel-6ths)** — seed 7 b20-22, b28-30. `spun_parallel` shadows the figure a
   diatonic 6th BELOW, and the upper figure opens on the THIRD (`_UPPER_FIGURE_OPENING`), so the pair
   spells {3rd, 5th} and the root never sounds. **Corpus (finding 0328 measurement, 23,470 windows):
   inside a locked parallel-3rds/6ths span Bach sounds the root in 100% of named windows** (via
   FIRST-INVERSION — the root is the upper voice of the 6th). So the surface is un-Bachian and the
   fault is real; a checker exemption is REFUSED (it would mask genuinely thin harmony — seed 3 b2's
   old vi7 literally sounded a Bb triad, not the planned Gm7).

2. **Pedal / subtonic** — seed 8 b15 (VII of Gm, root F absent). A held pedal (or a bass nailed off
   the root) under a moving chord whose root neither voice reaches. Related to the D.pedal degree-5
   conflation (the OPENING case was fixed by forbidding non-tonic-pedal openers; INTERIOR pedals
   remain).

3. **Dominant-prep / whole-chord-absent** — seed 9 b19 (V/V of C: D F# A ALL absent), b20 (V: root+5th
   absent); seed 3 b19 (vii° of Bb: the dim-5th D#, a quality-naming tone, absent — a root+3rd pair
   structurally cannot state it). This is the #0327 dominant-prep-unstated family on the prelude path.

## sound-the-root — DIRECTIONALLY PROVEN, but hit a register hard-stop (2026-08-24, REVERTED)

Operator chose "sound the root (generation)". Implemented: `spun_parallel` opens its figure on the
ROOT (`figure_on_root=True` threaded through `figure_opening_offset` / `rotation_anchors` /
`_bar_fig_notes` / `render_spun_span`), so the locked-6th pair spells a FIRST-INVERSION chord (root on
top, 3rd below) — Bach's idiom. The bare-octave the third-opening guards against is IMPOSSIBLE under a
locked 6th shadow (a 6th below the root is the 3rd, never a doubled root), so the guard does not apply
to this family.

Measured: **seed 7 6 → 0** (the sequence sub-case cleared), seed 9 5 → 2. **But it spawned a
follow-on `physical_leap` on the previously-clean seed 1** (bar 24, E6 → D4 = 26 st): opening on the
root re-seats the figure's OCTAVE (the compass/`rotation_anchors` octave fit keys off the opening
tone), and the per-bar `figure_register_trajectory` was laid for the THIRD-opening, so a parallel
span's SEAM no longer joins continuously. Per way_of_working (first follow-on fault = coupled-space
signal), REVERTED rather than knob the register.

## The design question to settle on paper FIRST

The figure register trajectory (`planner.figure_register_trajectory`, read by the seat) must account
for the per-span figure-opening OFFSET, so that opening a parallel span on the root keeps the figure's
sounding register continuous across the seam (no octave jolt). This is a PLANNER change, not a render
knob — the seam-leap #0316-class discontinuity moved into the body. Get the trajectory to target the
figure's SOUNDING register (opening tone), not the seated root, so the opening offset does not shift
it. Then re-apply `figure_on_root` for the parallel family and audition.

Sub-cases 2 (pedal) and 3 (prep/dim-5th) are NOT parallel spans and need their own fixes: the pedal
case wants the moving harmony over the pedal to be root-compatible or the arpeggio to state the root
(couples to the F.arpeggio leap-run invariant, #0294/D4); the prep case is #0327 on the prelude path;
the vii° dim-5th cannot be stated by any 2-voice root+3rd pair, so its slot must not plan a diminished
chord in a locked-6th texture (a planner constraint).

## Sub-case 1 — LANDED (2026-08-25, `s/prelude-0329-sound-root`)

`figure_on_root` re-applied and **bounded by playability** (operator ruling 2026-08-25, option 1):

- **Root-opening (Piece A).** A `spun_parallel` span opens its lead figure on the ROOT
  (`opens_on_root` threaded `render_spun_span -> _bar_fig_notes -> figure_opening_offset /
  rotation_anchors`), so the 6th-below shadow spells a first-inversion 6th and the root sounds.
- **Playability bound.** `spun_gesture._bar_opens_on_root` keeps the ordinary third-opening for any
  bar where the compass-forced root is farther than the instrument's `physical_max_leap` from the
  previous figure close -- the fix for the reverted attempt's regression.

**The register-retarget the design proposed (Piece B) was BUILT AND REFUTED.** The seed-1 b24 seam
is not a register-choice problem: `octave_seats` admits a SINGLE octave there (D4), so no trajectory
target can move it (measured inert on all ten seeds). The jolt was the root-opening dropping the
first note a third below a compass-forced-low seat, after the *previous* span (a `spun_gesture`)
closed at E6 -- the cell-reach seam jaggedness the trajectory docstring already flags as "a
different finding". The playability bound is the correct fix: it states the root wherever it is
physically reachable and keeps the third where it is not (there the root cannot sound anyway).

Measured, `compose --genre prelude --seed {1..10}`, baseline = master @19cae5a6:

| | errors | change |
|---|---|---|
| baseline | 13 (s3:1, s7:6, s8:1, s9:5) | -- |
| sub-case 1 landed | **4** (s3:1, s8:1, s9:2) | **s7 6->0, s9 5->2, zero regression** |

Seed 1 stays 0 (b24 falls back to the third, byte-identical to baseline). `prelude_arch` and
`violin_rondo_perpetuo` (the other device_schedule genres) are error-count identical across seeds
1-5. Tests: `spun_parallel_root_opening_playable_test` (5 cases inc. the regression reject fixture);
36 pass across the spun suite. Residual 4 errors are **sub-cases 2 (pedal, s8) and 3 (dim-5th /
prep, s3, s9)** -- always scoped separate, still OPEN.

## Sub-case 2 (dialogue root) + the D.solo — LANDED (2026-08-25)

**Seed 8 (dialogue, VII root unsounded).** NOT the #0314 redesign it looked like: the moving peer
ALREADY has a downbeat-bass "state the root" rule, but the near-a-6th step TIER was ranked above
it, so where the clean root octave sat a wide leap from the previous bass note (the near octave
figure-blocked), the bass took a nearer non-root and the root went unstated. Fix: rank the root
ABOVE the step tier in the downbeat-bass key (`spun_peer._ranked_peer_positions`), cons/clear
safety still first; a wide leap to the root is bounded by `_playable` and vetoed by
`_first_parallel_free`, both after the ranking. Seed 8 **1->0**, zero regression, new falsifiable
`check_the_downbeat_bass_leaps_to_a_clean_root_over_a_near_non_root`. **Ear-gated** (it changes the
downbeat bass to leap to roots); operator ear 2026-08-25.

**Seed 9 (D.solo, dominant prep) -- option B.** A slot where only ONE voice sounds (a `D.solo`
with its bass tacet) cannot sound a triad, only arpeggiate one over time, so its harmony is IMPLIED
and `chord_not_stated` is scoped out (`piece_checker_harmony._monophonic`) -- the same exemption
`check_rooted_arrivals` already makes for a monophonic arrival. **Implemented as a per-slot
monophonic check, NOT the declared-solo-span plumbing** (operator was offered both; the span route
needed a cross-layer `FormalPlan` field, and the per-slot check is generic and precedent-consistent).
A genuine two-voice slot that omits the root still faults -- the five negative unit fixtures were
made two-voice to keep testing that path, plus a new `check_a_monophonic_solo_slot_is_exempt`.
Seed 9 **2->0**, no seed spuriously changed.

Cumulative: `--seed {1..10}` **13 -> 1** (baseline 13; sub-case 1 -> 4; seed 8 -> 3; seed 9 -> 1).

## Sub-case 3 (dim quality tone) — LANDED (2026-08-25)

**Seed 3 (spun_suspension, vii-dim).** The two moving voices sound only root + third (A + C) of a
vii-dim, so the dim-FIFTH (E-flat), the tone that names the quality, never sounds. Operator ruling
2026-08-25 option (a) -- state it, do not avoid the chord: the held support now prefers a mandatory
QUALITY tone the figure missed (a dim/aug 5th or 7th) over doubling the root, a `want` term added to
`spun_support._ranked_support_positions` and threaded from `spin_bar_suspension` off the request's
`quality_pcs` -- exactly mirroring the dialogue peer's `states_want`. Ranked under the metric safety
(a consonant support, clear of the figure) and over seat/root/line; empty on a triad, so byte-
identical there. Seed 3 b19 support now sounds E-flat + A (was A + A). **Ear-gated**; operator ear
2026-08-25. New falsifiable `check_the_support_states_the_missed_dim_fifth_over_the_root`.

## Resolution

All four residual families resolved; `compose --genre prelude --seed {1..10}` is **0 errors**
(baseline 13), zero regression, `prelude_arch` / `violin_rondo_perpetuo` unchanged, lawcheck clean:

- **Sub-case 1 (parallel-6th sequence, root):** open the figure on the root so the 6th-below shadow
  spells a first-inversion 6th, bounded by playability (`spun_parallel` / `_bar_opens_on_root`).
- **Sub-case 2 (dialogue, root):** rank the downbeat-bass root above the near-6th step tier
  (`spun_peer`).
- **D.solo (dominant prep):** a monophonic slot's harmony is implied, scoped out of the chord check
  (`piece_checker_harmony._monophonic`).
- **Sub-case 3 (dim quality tone):** the held support states the missed dim/aug-5th
  (`spun_support` / `spun_suspension`).

The `figure_on_root` register-retarget the design first proposed (Piece B) was built and REFUTED
(the seam has a single compass seat); the playability bound is the correct fix and is recorded above.

## Acceptance

`compose --genre prelude --seed {1..10}` all 0 errors, judged by the operator's EAR (the
parallel-6th chains sound as first-inversion sequences, the register is continuous, the pedal/prep
bars state their harmony), no follow-on faults, no other genre's device-schedule output regresses.
The `figure_on_root` mechanism (reverted) is recorded here as a proven building block for the
sequence sub-case.
