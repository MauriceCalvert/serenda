---
id: 144
slug: invention-episode-figures-cross-tight-seconds
severity: medium
scope: src/episode (figure-based episode rendering: figure_select, render_knots_build uncross, render_grids_register); the two keyboard hands
rules: [D004, L004, R014]
blocked_by: []
disposition: implemented
---

# Invention episodes let the two hands cross mid-figure, producing tight "legal" seconds that the ear hears as ugly dissonance

## Thesis

Auditioning fresh C-major inventions (harpsichord, Werckmeister III / A4=415),
the operator flagged seed 11 as "full of ugly dissonances." It is not a bad
seed: ~20-23% of ALL simultaneities across seeds 37/42/11 are harsh close
intervals, and the checker passes every one with **0 hard faults**. The cause is
a real generator defect, and it is the **same root as finding 0143's cross-staff
mess**: the two keyboard hands run too close and **cross**, so the lower voice
climbs into (and above) the upper voice's register.

## Repro (concrete, deterministic)

```
SERENDA_NOTATION=1 python tools/compose.py --genre invention --home-key C --seed 11 --out out/dbg11
```

Seed 11 bar 7 beat 3 (a strong beat, offset 6.5): lower voice/LH (track 1) = C4
(midi 60), upper voice/RH (track 0) = B3 (midi 59). An **accented minor second,
with the bass CROSSED above the soprano**. Verify vertical density with a
`.note` interval scan (track 0 vs track 1): 42 harsh close simultaneities in
seed 11 (14 on strong beats), 34 in seed 42, 28 in seed 37 (seed 37 is the
least-affected, which is why it topped the harm_q ranking).

## Root cause (layered)

1. **Bar 7 is an EPISODE (bars 7-11), rendered from per-voice FIGURES** (trace:
   `v1 figures ['bass_filled_third_down']`, `v0 figures ['arpeggiated_fifth_down']`).
   The two figures are selected per voice; the vertical relationship EMERGES from
   the figure pair + register placement (D004 melodic-vs-harmonic separation is
   the design, but nothing keeps the emergent verticals uncrossed mid-figure).

2. **The uncross mechanism is opening-only.** `render_knots_build._uncrossed_opening_knots`
   (R014/#0060) shifts the follower by whole octaves so its OPENING/downbeat
   vertical sits on the correct side of the leader. The trace shows it firing at
   bars 8, 9, 10 ("follower opening shifted -7/-14 to uncross the rep seed
   vertical") but the crossing at bar 7 is at **beat 3, mid-figure** -- the
   descending `arpeggiated_fifth_down` (soprano) meets the climbing bass figure
   partway through the bar. The opening uncross cannot prevent a mid-bar
   crossing; there is no mid-figure crossing guard.

3. **The tight crossed second is contrapuntally "legal", so no checker fires.**
   `piece_checker_dissonance` (R015) correctly treats the soprano B3 as an
   ACCENTED PASSING TONE (A3->B3->C4, step in / step out), so it is exempt. The
   `piece_checker_crossing` (L004) fires only on PERSISTENT crossing (>= half a
   bar); a beat-long crossing is below threshold. So both checkers pass it -- yet
   a semitone at tight spacing with the hands crossed grates, and there are many
   of them (checker-clean != ear-clean; cf. acceptance-instrument turning point).

The `episode.episode_solver` soft costs (`voice_crossing_base: 15`,
`cost_spacing_critical: 25`, `unprepared_strong_dissonance: 120` in
`data/episode/solver_config.yaml`) do NOT reach these notes, because the episode
verticals here come from **fixed figure pitches + register placement**, not the
soft-cost path -- the solver never gets to price this vertical away.

## Fix direction (options, not yet implemented)

The target (real Bach two-part inventions): the lower voice stays below the
upper; voice-crossing is rare and, when it happens, consonant; accented
dissonances between the hands are prepared suspensions, not bare tight seconds.

- **(A) Mid-figure crossing guard (preferred, most targeted).** Extend the
  R014/#0060 uncross from the opening seed vertical to the WHOLE figure span:
  when a selected figure pair crosses the roles mid-bar within the shared-body
  (keyboard) pair, octave-shift or re-select so the realised lines do not cross
  (scoped to shared-body pairs like L004/#0103, so consort crossing is
  untouched). Deterministic, upstream of the solve (A005/D008), matching the
  existing uncross idiom.
- **(B) Wider register separation for the two hands.** Increase the lower voice's
  register offset / raise `spacing_critical`/`ideal_spacing_low` so descending
  upper figures and ascending lower figures cannot meet at a semitone. Blast
  radius: all genres through the episode solver -- needs full re-audition.
- **(C) Figure-pair compatibility.** In `figure_select`, forbid pairing a
  descending upper figure with an ascending lower figure when their registers
  are close enough to cross.

(A) is the smallest canonical change and directly addresses the mechanism.
Whichever is chosen must be verified deterministically (`.note` interval scan
across many seeds: harsh-close + strong-beat crossing density must drop) AND
re-auditioned by the operator (the ear is the judge), and must not regress the
episode/solver test suite.

## Relation to 0143

Same physical cause -- the lower voice invading the upper voice's register --
produces BOTH the cross-staff notation mess (0143) and this voice-crossing
dissonance. Reining the lower voice below the upper improves both.

## Resolution

Implemented fix direction (A): the opening-only seed uncross became a
**whole-span** uncross. `render_knots_build._uncrossed_opening_knots` →
`_uncrossed_span_knots(f_knots, leader_positions, ...)`: it now tests EVERY
follower knot against the leader's realised position at that onset (resampled via
`render_grids._resample_to_grid`), not just the opening, and octave-shifts the
follower so it stays on the correct side across the whole rep (in-band, #0066
ceiling-aware). `render_repetition_lines._seed_uncross` builds the aligned
`leader_positions` and passes them; the re-exports (`render_knots`,
`episode_renderer`) and the `voice_leading` doc were updated to the new name.

A clean downbeat could previously hide a mid-figure crossing (a descending upper
figure meeting a climbing lower one) that struck the ear as a tight crossed
second the checkers spare (a contrapuntally-legal accented passing tone). Testing
every knot prevents it at source, deterministically, upstream of the solve
(A005/D008).

**Verification** — `.note` interval scan (scratchpad clash.py) across the audition
seeds: the tight adjacent-second count dropped (seed 11: 7→4 total, 3→1 on strong
beats, 3→1 crossed; seed 42: 5→2, 2→0, 3→1; seed 37 already clean stayed 0).
Operator ear-approved ("all ok") on seeds 11/42/37. New falsifiable fixture
`episode_renderer_test.CheckSeedUncross.check_midspan_crossing_shifts_even_with_clean_opening`
(opening clean, a later knot crosses → the whole voice shifts an octave). 410
episode/solver/checker tests green; the six pre-existing uncross fixtures updated
to the span signature.

The register-separation this shares with 0143 is handled complementarily there
(`staff_assign._destination_free`, approach C): the notation keeps a run home
rather than migrating onto an occupied staff, while THIS fix reins the episode
figures so the two hands do not cross mid-bar in the first place.
