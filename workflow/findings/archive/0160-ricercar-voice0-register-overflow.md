---
id: 0160
slug: ricercar-voice0-register-overflow
severity: medium
scope: composition_model/imitative / episode
rules: [L003]
disposition: implemented
blocked_by: []
---

> **Reopened & fixed 2026-07-17: the imitative 6/8 GIGUE (#0136) revived this.**
> The physical_leap seam was the dominant fault blocking a clean gigue (3/8 seeds),
> so the register-continuity gap below is now closed at source. See `## Resolution`.
> (The original 2026-07-12 shelving stands as the reason it lay dormant: ricercar was
> off the publish path.)

# ricercar voice 0 wanders out of the instrument range (pre-existing register bug)

Surfaced while completing #0159. The ricercar `physical_leap` residuals that the
episode rep-seam reseat (#0159) does NOT close are not more of that seam class --
they sit inside a **pre-existing voice-0 register bug**: on some seeds the imitative
model places voice 0 (the top voice) above the harpsichord's playable range, which
produces both `range` faults AND the over-ceiling seam leaps. A post-hoc leap reseat
cannot honestly clear them (it would leave the out-of-range notes), so the fix is
at the source -- the entry / episode arc-register planning that seats voice 0.

**Pre-existing, not caused by #0150/#0159.** Measured on the master baseline (a
worktree with untouched episode code), before any seam fix:

```
ricercar --home-key Dm --seed 42    -> 2 physical_leap, 2 range
ricercar --home-key Dm --seed 1000  -> 2 physical_leap, 10 range
ricercar --home-key Dm --seed 13    -> 1 physical_leap, 344 range, 119 parallel_perfect
```

The #0159 reseat improves the leap count (42: 2->0, 1000: 2->1) but leaves the
`range` faults untouched, because they are a different, deeper defect.

## Repro (the residual leaps, co-located with the range overflow)

```
python tools/compose.py --genre ricercar --home-key Dm --seed 1000
```

```
[warn]  range         at 2  voices=(0,): pitch 91 outside [53, 89]   (x10)
[error] physical_leap at 25 voices=(0,): leap 81->53 = 28 semitones exceeds ceiling 24 on voice 0
```

Voice 0 reaches pitch 91 (G6), above the harpsichord's 89 ceiling, and the same
voice 0 makes the 28-semitone plunge. `--seed 13` is a wholly broken render (344
`range` + 119 `parallel_perfect`), its leap at an episode->episode boundary.

## Cause

The imitative model's register planning for voice 0 (entry octaves + the episode
voice-exchange arc register + uncross shift) can seat voice 0 outside `[53, 89]` on
particular seed/key draws. The voice exchange swings a voice between a high leader
role and a low follower role; where the arc register is chosen too high (or the
follower pushed too low), the same placement both breaches the compass (`range`) and
strands the actuator across a seam (`physical_leap`).

## Fix direction

Source-level (D010, prevent at source; no post-hoc clamp, D008): the entry / episode
arc-register chooser must keep every voice's realised line within the actuator
compass (`scoring.voice_compass()`) -- the same bound the checker's `range` fault
reads -- when seating entries and voice-exchange reps, so voice 0 never leaves
`[53, 89]`. Clearing the register overflow should also remove the co-located seam
leaps on seeds 1000/13. Must stay breach-only (clean renders byte-identical) and not
regress the other imitative genres. A sibling, on the episode->development-entry
side: `fugue --seed 1000` (`43->74 = 31`) -- the entry gate does not see the
preceding episode nor pass `voice_max_leap` to `check_piece`.

## Scope

`ricercar` is not on a clean footing regardless (its `range`/`parallel_perfect`
baseline is heavy), and it is not on the operator publish path. Filed so the boundary
of #0159 is explicit: #0159 closes the rep-seam class on valid renders; this register
bug is the remaining, larger, pre-existing work.

## Resolution (2026-07-17)

Root cause was narrower than the finding first read: the live residual is not the range
OVERFLOW (union-compass / #0079 / #0111 seat work has effectively closed that) but the
physical-leap at the **episode's OPENING seam**. `reseat_rep_seams`
(`src/episode/render_rep_reseat.py`) — the one pass that both sees a voice's realised
preceding pitch and can shift a whole line by whole octaves within compass — closed the
within-episode rep seams (#0159) but by design LEFT THE FIRST REP ALONE
(`prev_last=None`), so the between-section opening seam (against the preceding
cadence/entry/episode) was never reseated.

**Fix:** seed the continuity walk from the section boundary — `prev_last =
ctx.prev_seam.get(voice)` (the #0008 seam authority already carrying that vertical,
`_EpisodeContext.prev_seam`) instead of `None`. The existing whole-octave
`_continuity_shift` then closes the opening seam too, clamped to compass. Breach-only by
construction (`_continuity_shift` returns 0 unless `abs(first - prev_last) > max_leap`),
so a clean render is byte-identical; re-crossing is a soft cost (#0059), not a new hard
error.

**Verified:** `ricercar --home-key Dm --seed 1000` 1 physical_leap error → **0**; the
imitative 6/8 gigue `physical_leap` cleared on all its seeds (2/8 → 0, G major 42-49);
previously-clean seeds unchanged (breach-only). Shipped on `s/metre-relative-heads`
alongside the #0136 gigue landing. Doc: `reseat_rep_seams` docstring updated to state
the opening seam is now in scope.
