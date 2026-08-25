---
id: 0329
slug: prelude-root-missing-sequences-pedals-prep
severity: medium
disposition: wontfix
scope: src/realizer/spun_cell.py, src/realizer/spun_bar.py, src/realizer/spun_gesture.py, src/realizer/spun_parallel.py, src/planner/figure_register_trajectory.py, src/realizer/realize_broken_chord.py, src/register/chord_ladder_pos.py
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

## Acceptance

`compose --genre prelude --seed {1..10}` all 0 errors, judged by the operator's EAR (the
parallel-6th chains sound as first-inversion sequences, the register is continuous, the pedal/prep
bars state their harmony), no follow-on faults, no other genre's device-schedule output regresses.
The `figure_on_root` mechanism (reverted) is recorded here as a proven building block for the
sequence sub-case.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: deferred ear/design work the operator chose not to pursue now.
