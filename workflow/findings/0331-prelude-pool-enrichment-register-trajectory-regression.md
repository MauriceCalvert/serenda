---
id: 0331
slug: prelude-pool-enrichment-register-trajectory-regression
severity: medium
disposition: open
scope: src/planner/figure_register_trajectory.py, src/realizer/spun_seat.py, src/composition_model/device_schedule_seat.py
rules: []
blocked_by: []
---

# Corpus-wide figure pool exposes an open register-trajectory + chord-statement class on a minority of preludes

Finding 0330 Stage 2 (per-piece governing currency) rebuilt the prelude figure pool corpus-wide (81
cells) so seeds can inhabit different rhythmic worlds. A side effect: the richer pool hands some seeds
a **different cell** than the old 26-cell pool, and the new cell trips the **open #0329
register-trajectory** and **#0314 chord-statement** problems that the old pool happened never to
exercise. All of Bach's preludes still compose 0 errors on the majority of seeds; this is the residual
minority.

## Repro (`compose --genre prelude --seed N`, 2026-08-25, worktree `s/stage2-per-phase-currency`)

| seed | key / currency | errors |
|---|---|---|
| 5 | Eb, 16th | `physical_leap` b24 (soprano D6 -> C4, 26 semitones); `chord_not_stated` b15 (VII of g: B never sounds) |
| 15 | Bb, 8th | `chord_not_stated` b7 (VI of g: A never sounds); `voice_crossing` b23-24 |
| 28 | F, 16th | `chord_not_stated` |

Sampled error map over seeds 1-40: 16th seeds ~9/10 clean; 8th seeds ~3/5 clean. Realized 8th-world
rate 12% (5/40).

**Also exposed on 6/8 (finding 0330 Stage 3, 2026-08-25).** Enabling 6/8 for the prelude draws seeds
15 and 18 in 6/8; both trip THIS class (seed 15 `voice_crossing` b23-24 — the same seam already listed
above, now in a 6/8 realization; seed 18 `chord_not_stated` b10, VII-of-local-minor F# unsounded). 6/8
is a 3/4-width bar so it introduces no new mechanism — it is the same register-trajectory + chord
class on more seeds, carried here unpatched (the 6/8 audition used the error-clean seeds 1,3,4,11,24).

**Also exposed on 3/8 (finding 0330 Stage 3, 2026-08-25).** Same story: enabling 3/8 draws seeds 7 and
23 in 3/8, both `chord_not_stated` (this class), 5/7 otherwise clean — no new mechanism from the narrow
bar. The 3/8 audition used the error-clean seeds 2,9,10,13,21.

## Root cause (traced)

**`physical_leap` is a register-trajectory SEAM, not a wild cell.** Seed 5 bar 23 ends on D6, bar 24's
figure opens on C4 -- a 26-semitone drop. The bar-24 figure itself (C-G-F-D#-G...) is tame; the leap is
the octave the **register trajectory** (`figure_register_trajectory.stamp_figure_register`) chose for
each span. The seat gate (`spun_seat.cell_seats_spans`) reserves the cell's reach WITHIN a bar but is
blind to the inter-span seam: the draw picks a cell, and the trajectory is stamped downstream, so the
seam leap is invisible at draw time. This is exactly the "reconcile the register trajectory with the
root-anchor ON PAPER FIRST" work #0329 flagged and reverted (see memory `arc-chromatic-apex` /
`prize-cm-errors`), not a defect introduced by the currency mechanism.

**`chord_not_stated` is the #0314/#0329 class**, worsened on 8th-currency seeds because a sparser
surface has fewer onsets per slot to sound the moving chord's quality tone -- the coupling finding 0330
predicted. On 16th seeds it is the plain #0314 residual (a fixed cell against a moving harmony).

## Why it is its own finding (not folded into 0330)

The fix is in the register-trajectory / chord-statement machinery, which is an OPEN, ear-gated,
operator-flagged area with a history of reverted attempts. It must be designed on paper against the
corpus first (the #0329 register-trajectory reconciliation), not patched under the currency change.
Operator ruling 2026-08-25: defer E010-clean; land finding 0330 Stage 2 with this regression carried
here.

## Not a fix target

Do NOT "fix" this by narrowing the pool back or adding a compass floor to the cell -- the cell is not
wild; the trajectory is. Do NOT add an ad-hoc seam clamp. The canonical fix reconciles the register
trajectory with the root-anchor so a span's octave choice never strands the next span's opening.
