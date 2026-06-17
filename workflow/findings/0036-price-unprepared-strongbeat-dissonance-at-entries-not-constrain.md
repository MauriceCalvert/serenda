---
id: 36
slug: price-unprepared-strongbeat-dissonance-at-entries-not-constrain
severity: low
scope: subject_generator/solver, subject_generator/countersubject
rules: [R015, D012, R014]
disposition: implemented
blocked_by: []
---

# Unprepared strong-beat dissonance at entry and stretto onsets should be priced in the CS objective, not enforced as a hard constraint

## Repro

```
# brief: genre=full, home_key=C, seed=3331, tension_curve=arch, tempo=120
# artefacts: output/lab/run-0025/
```

- Strong-beat unprepared dissonances (R015) at bars 4, 5, 9 (entries / key
  seam) and bars 22, 26, 27 (stretto entries), all voices (0, 1).
- `result.json`: `hard_fault_count` = 1.0 -- only the bar-13 parallel_perfect
  is error-tier (D012). Every unprepared_dissonance is a warning, so the solve
  is never required to remove one.
- `harmonic_quality` = 0.60; the warning cluster is the main contributor.
- Perceptual stratification (Bob, run-0025): the bar-4 fourth (ic 5) is
  idiomatic at an entry; the bar-5 seventh (ic 11) and bar-9 ninth (ic 1)
  are the genuine clangs.

## Cause

The CS / pair CP-SAT solve places the other voice around the fixed
subject-entry pitches. On strong beats at entries and stretti the resulting
vertical can be an unprepared dissonance; D012 classes R015 as a warning
outside cadence bars, so the solver carries no obligation to avoid it, and the
objective contains no soft term that prefers prepared or consonant strong-beat
verticals at entries. The solve therefore has no gradient away from a clang
when one is cheap, and accepts it.

This is a missing price, not a missing constraint, and it must stay that way.
[[0032-cs-realised-coupling-hard-veto-over-constrains]] is the governing
precedent: a hard veto over the realised surface (D013, Step 8c) emptied the
feasible region for gesture subjects and was replaced by a selection-time
filter -- "a hard veto can eliminate the entire feasible region; a selection
filter cannot." A hard R015 constraint at a fixed-pitch entry has only two
escapes: reject the entry (lose the placement) or octave-displace it (which
produces the spacing faults run-0025 already exhibits). R014 already mandates
configurable cost-weighted constraint resolution, not if-chains; a price fits
that framework, a hard ban contradicts it. Pricing also preserves D012/D015:
the piece still renders, it merely prefers clean strong beats when it can and
pays a known cost when it cannot. Operator direction: price, not constrain.

What the price does NOT yet address (audit required before wiring, per
CLAUDE.md "Designing"): whether an existing-but-unwired strong-beat-consonance
term already lives in the CS objective. Audit `solver.py` and the sg_tunables
weights (contrary_motion_bonus, oblique_motion_bonus, stepwise_bonus,
suspension_*) first; extend an existing term rather than add a new knob if one
exists -- cf. the dead-knob findings
[[0003-suspension-chain-bonus-dead]], [[0004-harmonic-direction-bonus-unconsumed]],
[[0005-oscillation-penalty-dead-field]]. Stratify the cost by interval class
(weight ic 1/2/10/11 above ic 5, matching the perceptual reading) and default
it to inert (byte-identical baseline) until auditioned, per the
no-defaults-without-audition rule.

Related: [[0008-piece-hard-faults-episode-exordium-seams]] (R015/D013 at
seams, the hard-fault sibling of these warnings).

## Resolution

Audit result (the finding asked which existing term to extend before
adding a knob):

- **No existing strong-beat-consonance term lives in the CS objective.**
  Step 2 (`solver.py`) is a HARD consonance gate on the CS's own
  strong-beat *attacks*; it is not a soft term and it cannot reach the
  offending offset. The named candidates do not price this: `oblique_
  motion_bonus` is dead (unwired, the #0004 pattern), `stepwise_/contrary_
  motion_bonus` reward melodic shape, `suspension_*` reward *prepared*
  dissonance. So a new knob is justified by the finding's own condition.
- The dissonances at entries are not CS attacks (Step 2 forbids those);
  they occur where the **fixed voice attacks on a strong beat while the
  CS sustains** -- the D013 common offset Step 2's attack-only gate
  cannot see. `countersubject._count_harsh_contacts` already prices that
  family but only at *selection* (post-solve), only class-6 sevenths and
  tritones (it misses the class-1 ninth the finding flags at bar 9), and
  with a hardcoded weight. It is the selection-layer sibling; the finding
  asked for an in-*solve* gradient, which selection cannot provide (the
  solver returns one incumbent per rhythm).

Implementation: a new CS-only objective term in `solve_pitch_sequence`
prices, at each fixed-voice strong-beat attack landing during a CS
sustain, the vertical interval class against the sustained CS degree,
stratified by `STRONG_BEAT_DISSONANCE_CLASS_WEIGHTS` (sg_constants:
seconds class 1 and sevenths class 6 above fourths class 3 -- the
degree-class image of Bob's "ic 1/2/10/11 above ic 5"). A CS note that
resolves DOWN by step is exempt (R015's only justification for a
dissonance sustained into a strong beat -- it cannot be an accented
passing tone, having not attacked there), so the price never fights the
suspension bonus. Operator direction honoured: a price, not a constraint
-- a hard veto over a fixed-pitch entry empties the feasible region (the
[[0032-cs-realised-coupling-hard-veto-over-constrains]] precedent).

Wire-but-zeroed: the weight `strong_beat_dissonance_penalty` loads from
`cs_weights.yaml` (default 0), the term is guarded by `> 0`, so the CS
solve stays byte-identical to v8. The operator moves it off zero only
after auditioning the run-0025 entry clangs, per the
no-defaults-without-audition rule -- that audition is not done here.

Falsifiable tests (`tests/sg_solver_test.py`): arm A asserts the price OFF
admits the clang (degree 7, a seventh over the fixed voice -- the fixture
is non-vacuous), arm B asserts a dominating price removes it (a consonant
degree) even against an opposing span/ascending bonus; a third test
asserts penalty 0 is identical. Removing the objective term makes arm B
fail. Full suite green (483 passed); the seed-3331 pipeline output is
unchanged by this term (penalty 0).
