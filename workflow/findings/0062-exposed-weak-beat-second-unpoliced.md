---
id: 62
slug: exposed-weak-beat-second-unpoliced
severity: medium
scope: episode/episode_solver, checker/piece_checker
rules: [R015, D012, D013]
blocked_by: []
disposition: open
---

# An exposed vertical 2nd on a weak final beat, sustained to the bar seam and resolved by leap, is unpoliced — the ear catches it, the checker does not

## Origin (M0 sixth listening, 2026-06-19)

Operator audition of the v1.6 M0 batch (`output/v1_6_m0`, Full/C). Seeds
13 and 3331 passed ("close to faultless" / "nice"). Seed 42 drew two
specific complaints: *"last note in bar 17 is dissonant, idem bar 24."*
Neither offset appears in the piece's warning set (the checker flagged
`23.1` and `28.1`, not 17 or 24) — so these are dissonances the checker
**misses by design**, not warnings the operator merely noticed.

## Repro

`python tools/compose_cli.py briefs/full.yaml --seed 42 --out output/x`

`output/x/full_C_42.note`, the final weak beat (beat 4) of two bars:

- **Bar 17** (end of `Episode bars 14-17 G`), offset 16.75: voice 0 `C4`
  (60) over voice 1 `B3` (59) — a **minor 2nd**, both dur 1/4, both
  sustained to the barline 17.0, then the music jumps to the Am episode.
- **Bar 24** (inside `Entry bar 22 Dm stretto`), offset 23.75: voice 0
  `E4` (64) over voice 1 `D4` (62) — a **major 2nd**, both dur 1/4 to the
  barline 24.0, left by leap (voice 0 jumps to `G5` on the next downbeat).

Both: a vertical 2nd between the two voices, on the **weak final beat**,
**sustained to the bar/phrase seam**, and **resolved by leap or seam — not
by step**. That last-note exposure is exactly why the ear lands on it.

## Root cause

R015 / the episode joint solve (#0057) police unprepared dissonance only
on **strong beats**, and even there cadence-scoped (D012). A 2nd on beat 4
is a weak-beat vertical, below the strong-beat gate, so neither the
in-solve dissonance term nor `check_piece` ever sees it. The merged-grid
joint solve *does* visit this offset (both voices attack at 16.75 / 23.75),
but its dissonance constraint is keyed to strong indices, so the weak-beat
2nd is admitted with no cost.

This is the correct default for *passing* weak-beat 2nds (a neighbour or
passing tone a 2nd away on an off-beat is idiomatic and must stay free —
the figuration engine emits these constantly). The defect is the narrow
**exposed** sub-class: a weak-beat 2nd that (a) sustains into a bar/phrase
seam and (b) is not left by step. Those two conditions are what turn a
legal passing 2nd into an audible clang.

## Direction

Extend the episode joint solve's dissonance term (NOT the strong-beat gate,
and NOT a blanket weak-beat ban) to price a vertical 2nd that is **exposed**:
the later of the two notes sustains to the next strong beat / section seam
*and* neither voice steps into its following attack. Prevention at source
(D008/D010); the joint solve already owns the merged-grid vertical, so the
term lives there, soft, escalating like the existing knot windows so the
solve stays feasible. The checker gains a matching falsifiable guard so the
authority and the generator agree (the #0056/#0057 shared-gate pattern).

**What the goal requires that "flag all weak-beat 2nds" does not address:**
it would over-fire on the legitimate passing/neighbour 2nds the figuration
engine produces on nearly every off-beat — regressing the very surface
liveliness #0042/#0057 bought. The discriminator is *exposure* (duration to
the seam + absence of step resolution), and the threshold for "exposed
enough to clang" is an ear-sized number, calibrated against the M0 audition,
not a hard rule. Sizing it without the audition risks trading two audible
clangs for a dozen stiff episodes.

## Notes

Seed-42-specific in this batch (13/3331 clean), so not piece-wide; but it is
the dominant high-confidence fault the operator's ear flagged now that the
strong-beat entry clangs (#0056) and episode parallels (#0057) are gone —
the next layer down. Same scoping lesson as [[0054]] (fix at the layer that
can satisfy the requirement); same shared-gate construction as
[[0056-cs-knot-pinning-entry-strongbeat-clang]].

## Update (2026-06-19) — detection landed; root cause is TWO sub-classes

Implementing the fix corrected the root cause. The class splits by where the
exposed second is GENERATED, and the two halves need different prevention:

1. **Entry-side (the bar-24 repro).** The clang is between the two stretto
   voices inside the entry render. **PREVENTED** for free: the new checker
   warning is counted by the #0050 entry-planner realised-fault grid
   (`_best_candidate_for_treatment` keys on `(errors, warning_count)` of the
   faults a candidate ADDS), so it now selects a stretto delay/register that
   does not add the exposed second. On re-compose, seed-42's bar-24 second is
   gone (the stretto re-rendered, 298→299 notes, no new strong-beat fault).

2. **Episode-side (the bar-17 repro + bars 14/18 on the swept seeds).** The
   finding's stated direction — "extend the episode joint solve's dissonance
   term" — is **wrong**. These seconds are between FIGURATION sub-beat notes
   (seed-42 bar-14 `A3` is a diminution note), not skeleton knots. The joint
   solve (#0057) controls skeleton ATTACK verticals; the figuration engine
   fills sub-beats per voice with no cross-voice realised-pitch coupling. So
   this is the **#0023/#0028 realised-pitch-leak class at the sub-beat
   level**, entangled with the figuration leaps of
   [[0063-episode-upper-voice-clumsy-leaps-melodic-tritone]]. A prototype
   pricing the leap-isolated second in `solve_episode_pair` (interior term +
   terminal surcharge) was **corpus-inert** — it changed no swept output,
   because the offending notes are not in the skeleton solve — and was
   **reverted** ("a validator that has never failed proves nothing"; the
   [[0058-joint-solve-misses-parallel-across-a-rest]] precedent).

**Landed this commit (detection, D010 "guards detect"):** a falsifiable
checker guard `_check_exposed_seconds` — a literal vertical 2nd on a weak
beat where a voice is leap-isolated (leapt in and out), via the exposure test
`_voice_leap_isolated`. R015's either-voice lenience wrongly forgives bar 17
(the lower voice is a clean neighbour while the upper is plonked in by leap).
New `exposed_second` warning kind (never gates). Four fixtures (reject the
isolated 2nd; accept a neighbour 2nd; no double-flag on strong beats;
sub-eighth figuration gate). Full suite 569 green.

**Remaining (prevention of the episode sub-class):** the sub-beat figuration
realised-pitch coupling — the systemic #0023/#0028 follow-up, to be ordered
with the figuration calibration ([[0063-episode-upper-voice-clumsy-leaps-melodic-tritone]],
v1.6 Phase B2): a figuration-engine change, not a checker or joint-solve one.
Disposition stays `open` until the episode side is prevented.
