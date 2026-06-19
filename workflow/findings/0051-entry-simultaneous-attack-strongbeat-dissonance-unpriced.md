---
id: 51
slug: entry-simultaneous-attack-strongbeat-dissonance-unpriced
severity: medium
scope: subject_generator/solver, subject_generator/countersubject, checker/piece_checker
rules: [R015, D012, D010]
blocked_by: [56]
disposition: implemented
---

# Entry simultaneous-attack strong-beat dissonances fall between the #0036 price and the D012-relaxed Step 2 gate (bars 4, 6)

> **Resolved by #0056.** The diagnosis below (a #0036-price/Step-2 gap)
> was the wrong frame: the real cause was the CS being single counterpoint
> against the answer, plus an R014 priority inversion in the Step 2 seed.
> Fixing #0056 (double-counterpoint CS solve + R014 relaxation) removed
> these entry clangs. See `## Resolution`.

The entry-region class of the seed-3331 strong-beat audition. Siblings:
[[0050-strong-beat-dissonance-price-inert-on-own-repro]] (stretto CS,
in-scope inert) and
[[0052-episode-strongbeat-dissonance-not-prevented]] (episode clang).

## Repro

Lab compose full / C / seed 3331, `subject_max_span_diatonic: 10`
(run-0032/0034/0035, identical). Two warnings:

```
4.3 unprepared_dissonance (0,1): ic 11 (76 vs 65)   # bar 4, offset 3.5
6.1 unprepared_dissonance (0,1): ic 11 (76 vs 65)   # bar 6, offset 5.0
```

Both are the SAME vertical: CS (v0) E5 against subject (v1) F4, a major
seventh, recurring. `full_C_3331.trace` places them in the bar-4
statement entry (`Entry bar 4 C statement voice=1`, v0 the CS). In the
`.note` both voices share the offset — two rows at 3.5 (76/65), two at
5.0 (76/65): **simultaneous strong-beat attacks**, not a sustain.

## Cause — a gap between two nets

The clang is a CS strong-beat *attack* coinciding with a subject attack.
Neither mechanism catches it:

1. **#0036 price skips it by design.** The strong-beat dissonance term
   prices a fixed-voice attack landing during a CS *sustain*; it
   explicitly continues past a simultaneous attack (`solver.py` ~L832,
   `if onsets[k_sound] == fv_onset: continue`), delegating coincident
   attacks to Step 2.
2. **Step 2's hard gate is relaxed here by D012.** Step 2 is a hard
   consonance gate on the CS's own strong-beat attacks, but D012 scopes
   Fux-strict dissonance rules to cadences: a non-cadential strong-beat
   CS attack (bar 4/6 beat 3) is not hard-rejected. So the gate that
   #0036 delegates to does not fire either.

The dissonance therefore has no obligation in any solve and no error in
the checker — it is a permanent warning. [[0036]]'s repro listed bars
4-5 as targets, but its fix addresses sustain-into-attack only; the entry
clangs are a different *shape* and were never actually covered.

## Direction (price, not hard reject — the [[0032]]/[[0036]] precedent)

A hard veto over a fixed-pitch entry empties the feasible region; the
resolution must be cost-weighted (R014, D012-aware). Candidates:

- extend the CS objective term to also price a *simultaneous* CS
  strong-beat attack forming a dissonance against the fixed voice (drop
  the `onsets[k_sound] == fv_onset` skip for a priced — not gated —
  path), stratified by the same `STRONG_BEAT_DISSONANCE_CLASS_WEIGHTS`;
  OR
- add a D012-scoped soft strong-beat-consonance preference for CS attacks
  at entries (not cadence-only), defaulting inert until auditioned.

Note the interaction with [[0050]]: if the sustained-CS degree there is
pinned, the same pinning may bind these attack pitches; confirm the CS
attack degrees at 3.5/5.0 are solver variables before pricing them, else
this finding inherits [[0050]]'s structural-inertness problem. Falsifiable
fixture required (a simultaneous CS strong-beat seventh the price must
remove) plus a zero-weight identity test.

## Resolution

Superseded by [[0056-cs-knot-pinning-entry-strongbeat-clang]]. The entry
clangs were not a pricing gap but single-vs-double counterpoint: the CS
was consonant against the subject, not the answer it actually accompanies,
and the Step 2 tonic chord-membership seed (with a too-narrow R014
relaxation) blocked the consonant-and-invertible CS degree that would have
fixed it. #0056's double-counterpoint solve + R014 relaxation eliminate the
bar-4/6 entry `unprepared_dissonance` warnings on Full {42, 3331, 13}. No
new pricing term was needed; the "price, not hard reject" direction above
is moot.

