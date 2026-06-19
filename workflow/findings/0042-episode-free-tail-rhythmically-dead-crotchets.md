---
id: 42
slug: episode-free-tail-rhythmically-dead-crotchets
severity: medium
scope: episode/figuration
rules: [D005]
blocked_by: []
disposition: implemented
---

# An episode's free tail over static harmony is rhythmically dead — a bare crotchet skeleton

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

Read `output/x/invention_C_42.note`, bars 11–14 (onsets 10.0–13.75 in
whole-note units, 4/4):

- Bars 12, 13, and 14 are **every-beat crotchets in both voices**
  simultaneously — homorhythmic block motion, no rhythmic
  differentiation between the hands and no sub-beat motion. Bar 11 has a
  single pair of quavers; the rest is `duration=0.25` throughout.
- The same piece's bars 7–10 are alive (quaver diminutions: arpeggios,
  filled thirds, neighbour figures — see the `Phase F` trace lines).

The dead span is the tail of `Episode bars 7-13 C -> C`; bar 14 is the
bare opening beat of `Episode bars 14-18 Am -> Am`.

## Root cause (corrected 2026-06-18 — the opposite of too-dense)

The dead span is the episode's **directed free tail** (`episode_renderer.py`
§13, the `target_pitch_level` passage, ~line 2216), not a dense skeleton.
The free tail is built with **only two knots — the two endpoints** —
"everything else free" (its own comment). So the figuration engine sees
a *single* span between those two knots covering ~3 bars (~12+ grid
positions).

`figure_targets_for_voice` (`figure_select.py`) places a figure in a gap
only when **one figure's length exactly equals the gap length**
(`len(fig.degrees) != gap_len → continue`, ~line 268). The diminution
table tops out at length 8 and is densest at 3–5; no figure spans ~12
positions, so the tail's single huge gap matches nothing and stays empty.
The solver then free-fills the empty positions with chord tones at the
grid (crotchet) rhythm → the bare skeleton. (Bars 7–10 are alive because
each *repetition* knots every skeleton note, so its gaps are figure-sized.)
The hardcoded `phrase_start=0.8, phrase_end=1.0` puts the whole tail in
the cadence zone, which would gate non-cadential figures too.

## Why the obvious fixes don't work (investigated, reverted)

- **Adding intermediate knots to the tail** (chord-tone waypoints so gaps
  shrink) is a *dead end*: knots are HARD solver constraints. Spacing
  them tightly enough to hit figure-fittable gap lengths (3–5) over-
  constrains `solve_episode_voice`, which returns None and trips
  `assert ft_leader is not None` (observed: STEP=4 crashes seed 42).
  Spacing them loosely enough to stay feasible (STEP 6–12) lands gaps at
  lengths 6–12, which the table barely covers, so the tail stays
  crotchets anyway. Feasible spacing and fittable gaps do not overlap.
  Denser waypoints also raise voice-crossing/spacing warnings.

## Direction (viable)

Figure targets are a **soft cost** to the solver
(`episode_solver.py:1149`, `cfg_figure_target * d_fig`), not a hard
constraint — unlike knots. So the fix is to enrich the *figure targets*
for a long gap without adding knots: **tile** a gap longer than the
longest fitting figure with a sequence of figures, choosing intermediate
chord tones (from the harmonic grid) as the internal figure boundaries,
and emit figure targets across the whole span. The two endpoint knots
stay, so the solve remains as feasible as today; the solver follows the
tiled figure targets where they sit well and relaxes elsewhere. This
lives in `figure_select.py` (the figuration engine) and generalises to
any over-long gap, not just free tails. Keep the cadence-zone gate, but
reconsider the hardcoded 0.8–1.0 phrase window for tails that lead to a
*demoted* cadence / passing modulation rather than a real close.

D005: rhythmic patterns should be computed to fill the span, not left as
the raw skeleton when a single figure cannot span it.

## Resolution (2026-06-19)

The "Direction (viable)" above (tile figure TARGETS over the long gap) was
**necessary but not sufficient** — and the root cause had a second layer the
finding missed. Figure targets only bias the solver's pitch CHOICE at the
grid positions that already exist; they do not subdivide rhythm. The tail's
deadness is primarily a **grid-density** defect, not a missing-figure defect:

- Confirmed by comparing durations: the alive bars 7–10 carry
  semiquavers/quavers (a diminished grid); the dead bars 12–13 are *uniformly*
  `0.25` (crotchets).
- The free tail built its grid with a hardcoded `"original"` transform
  (`episode_renderer.py` §13), and even after switching to the last
  repetition's diminish transform, the bulk of the multi-bar tail was filled
  by `_extend_grid`, which pads the remainder with **beat-aligned crotchets**.
  So the sub-beat surface only ever covered the first ~3/4 of the span.

Two coupled fixes, both at source:

1. **`figure_select.py` — gap tiling.** Factored the per-gap fill into
   `_fill_gap` and added `_tile_gap`: a gap wider than the longest figure
   (`FIGURE_MAX_LEN`) is split into ~`FIGURE_TILE_SEG_POSITIONS`-position
   segments whose interior boundaries are placed on chord tones (the nearest
   to the straight-line pitch interpolation, `_snap_to_chord_tone`), emitted
   as SOFT figure targets — never hard solver knots, so feasibility is
   unchanged (the dead-end the finding already ruled out). Each segment is
   shaped by the ordinary selection. Below `FIGURE_TILE_MIN_GAP` nothing
   tiles (falsifiable floor, fixture `check_short_unfillable_gap_is_not_tiled`).

2. **`episode_renderer.py` §13 — tiled sub-beat tail.** The tail now inherits
   the last repetition's leader/follower rhythm transform (the diminish-class
   surface of the approach) and `_tiled_tail_grid` REPEATS that transform's
   sub-beat duration pattern across the whole `[tail_onset, episode_end)` span
   instead of crotchet-padding the remainder. The tail-figure cadence window
   moved from the hardcoded `0.8–1.0` (whole tail in the cadence zone, every
   non-cadential figure gated out) to `0.0–1.0` (`TAIL_FIGURE_PHRASE_*`): the
   directed tail is a passing transition, not a cadential close, so its body
   carries ordinary figuration while the gate still protects the final
   approach into the seam.

Constants in `common/constants.py` (`FIGURE_MAX_LEN`,
`FIGURE_TILE_SEG_POSITIONS`, `FIGURE_TILE_MIN_GAP`, `FIGURE_TILE_SNAP_MAX`,
`TAIL_FIGURE_PHRASE_START/END`).

**Verified.** `invention_C_42` bars 12–13 went from 16 uniform crotchets to a
quaver/semiquaver surface in both voices (neighbour/passing motion), 0 errors,
byte-identical re-run (A005). 5-seed batch (13/42/100/3331/7) feasible with no
new errors — the seed-100 bar-9.2 parallel-fifths error is pre-existing
(identical in baseline, a separate defect). Full suite 560 passing; new
fixtures: `CheckLongGapTiling` (figure_select), `CheckTiledTailGrid`
(episode_renderer).
