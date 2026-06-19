---
id: 52
slug: episode-strongbeat-dissonance-not-prevented
severity: low
scope: episode/episode_solver, episode/figuration, checker/piece_checker
rules: [R015, D013, D010, D008]
blocked_by: []
disposition: implemented
---

# Episode strong-beat dissonance is unpriced — the CS knob cannot reach it (bar 11)

> **Blocked on #0054 (2026-06-18):** the bar-11 strong-beat degree is a
> skeleton knot, inert to any episode-solve soft cost; prevention belongs
> in knot construction. Resolved via #0054.

The episode class of the seed-3331 strong-beat audition. Siblings:
[[0050-strong-beat-dissonance-price-inert-on-own-repro]] (stretto CS,
in-scope inert) and
[[0051-entry-simultaneous-attack-strongbeat-dissonance-unpriced]] (entry
clangs). The crossing in the same span is [[0044]].

## Repro

Lab compose full / C / seed 3331, `subject_max_span_diatonic: 10`
(run-0032/0034/0035, identical). One warning:

```
11.1 unprepared_dissonance (0,1): ic 5 (62 vs 57)   # bar 11, offset 10.0
```

`full_C_3331.trace` places it in `Episode bars 9-13 G -> G` — episode
material, not an entry, not a CS solve. A perfect fourth (D4 over A3) on
a strong beat, unprepared. Milder than the seventh/second clangs
elsewhere, hence severity low, but it is the same R015 family on the
strong beat.

## Cause — wrong solve, by construction

The [[0036]] `strong_beat_dissonance_penalty` lives in the CS objective
(`countersubject.py` → `solve_pitch_sequence`). Episodes are composed by
a different engine (`episode_solver.py`), which constructs no
`ObjectiveWeights` from `cs_weights.yaml`. So the CS price has no
variable in the episode and structurally cannot touch this clang — which
is why the seed-3331 penalty sweep (0→20→500) left it untouched.

This is the realised-surface leak class of [[0023]]/[[0028]]: the episode
solver checks verticals at attack points, not at the realised common
offsets where a dissonance actually sounds (the same blind spot
[[0043]] fixed for parallels and [[0044]] tracks for the bar-12
crossing). An R015 strong-beat check belongs in the episode solve, at the
realised common offsets, not bolted onto the CS knob.

## Direction (D010 generators prevent; D008 no downstream fixes)

- Add episode-side R015 strong-beat prevention in `episode_solver`,
  evaluated at the realised common offsets (generalise the [[0043]]
  pre-attack-leader technique from parallels to dissonance), as a
  cost-weighted soft term defaulting inert until auditioned — NOT a hard
  reject (a hard veto over pinned episode endpoints empties the feasible
  region, the [[0032]] precedent).
- Do NOT attempt to widen the CS knob to cover episodes; that violates
  per-solver prevention (D010) and same-engine separation. The
  cross-piece authority is the checker, which already detects this; the
  episode generator must prevent its own.

Lower priority than [[0050]]/[[0051]] (a single, mild, isolated fourth);
filed so the queue is complete and the episode-side gap is not lost
inside the systemic [[0023]]/[[0028]] follow-up. Falsifiable fixture
required (an episode strong-beat dissonance the prevention removes) plus
a zero-weight identity test.

## Resolution (2026-06-19)

The bar-11 strong-beat fourth no longer reproduces. Composing
`briefs/full.yaml --seed 3331` (default tunables) yields 0 errors and no
`unprepared_dissonance` at bar 11 (offset 10.0); the only bar-11 warning now
is a register crossing (#0044 family), not the R015 fourth.

Mechanism: the episode joint pair solve (#0057) replaced the per-voice solve,
and the follower's now-soft interior knots (#0054) let the pinned strong-beat
degree move off the dissonant vertical -- the correction the CS-objective price
could never make because the degree was a hard knot. Where the strong-beat
dissonance sits in the pre-cadential zone it is additionally a HARD veto
(cadence-scoped per D012); elsewhere it is the soft cost the moved knot
escapes. Either way the specific repro is gone. Verified on the default-tunable
seed; the original lab repro used `subject_max_span_diatonic: 10`, the same
seed and section.
