---
id: 0331
slug: prelude-pool-enrichment-register-trajectory-regression
severity: medium
disposition: implemented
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

## Resolution (2026-08-26, worktree `s/span-seam-register`)

The `physical_leap` span seam is fixed at its root, exactly as "Not a fix target" demanded: no pool
narrowing, no compass floor, no clamp. `figure_register_trajectory._seated_root`'s STATE branch no
longer filters to a hard +-7 home-leash and then breaks ties by prev; it takes the seat that
minimises `|m - home| + |m - prev|` -- jointly nearest the register home and the previous line. The
home term still anchors the register (a far-from-home seat wins only while prev is itself far from
home, i.e. the bar or two a line takes to come down from a `descend` span's +12 height), and the
prev term spreads what the leash left as a single octave-plus snap.

- **Bb/15 b12** (the pinned repro): F6 -> E4 (25 st, unplayable) becomes F6 -> E5 (+13), the descent
  finishing over b12->b13 (+15) -- both legal. Seed 15 composes **0 error / 0 warning**.
- **Seeds 1-24 (4/4):** errors 3 -> 2; the two survivors are the mechanical siblings the handoff
  scoped OUT of #0331 (Bb/22 `voice_crossing`, C/17 `parallel_perfect`). Warning table unchanged
  (6 `bar_shape_repeat` + 4 `exposed_second`). No follow-on fault.
- Corpus bound (data/mined/preludes/decorated, 96 movements): a running voice's bar-seam register
  move is median 2, p95 11, p99 19 st -- the fix keeps the seam inside that; a two-octave snap was
  in the 0.2% tail AND over the physical ceiling.
- Bob (isolated, seed 15): "fit to hear"; did NOT flag the b11-12 seam. The tears he named are the
  carrier-swap seams (b6->7, b9->10), a SEPARATE class now filed as **#0333**.

An earlier attempt ranked state bars by prev FIRST over a widened pool; it locked a rosalia's
register into a `literal_repeat` (seed 23) and was reverted -- the joint cost does not lock because
home is co-equal. Test: `tests/figure_register_seam_test.py` (must-reject: the stranded home seat).

The `chord_not_stated` half of this finding's title was resolved separately by the root-pin
(landed @e6b2b157); it is empirically 0 across seeds 1-24 on the baseline. The metre-variant
re-drive (6/8 seeds 15/18; 3/8 seeds 7/23) is clean on the default compose.
