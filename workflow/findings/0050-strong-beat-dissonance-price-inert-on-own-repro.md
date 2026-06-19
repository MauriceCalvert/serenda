---
id: 50
slug: strong-beat-dissonance-price-inert-on-own-repro
severity: medium
scope: subject_generator/solver, subject_generator/countersubject
rules: [R015, D010, A005]
blocked_by: []
disposition: open
---

# The #0036 strong-beat dissonance price is structurally inert on its in-scope stretto clangs (bars 23, 26)

> **Unblocked from #0056 (2026-06-19).** #0056 fixed the EXPOSITION-entry
> clangs (single-vs-double counterpoint + an R014 seed inversion). The
> STRETTO clangs here are a separate mechanism -- subject-vs-subject at the
> stretto offset, fixable via the stretto delay, not the CS solve -- so
> this is now independent and READY.

This is the CS-solve class of the seed-3331 strong-beat audition. The
other two classes the same audition surfaced are split out:
[[0051-entry-simultaneous-attack-strongbeat-dissonance-unpriced]] (entry
clangs bars 4, 6) and
[[0052-episode-strongbeat-dissonance-not-prevented]] (episode clang
bar 11). This finding is ONLY the in-scope-but-inert pair.

## Repro

Lab audition, full / C / seed 3331, `subject_max_span_diatonic: 10`,
sweeping `data/rules/cs_weights.yaml::strong_beat_dissonance_penalty`:

| run  | penalty | `full_C_3331.note` |
|------|---------|--------------------|
| 0032 | 0       | baseline           |
| 0034 | 20      | byte-identical     |
| 0035 | 500     | byte-identical     |

(run-0035 via headless `lab_core.run_compose`.) Across 0→20→500 the
surface never changes: same 259 notes, `harmonic_quality` 0.5015, same
warnings. The two warnings this finding owns persist unmoved:

```
23.1 unprepared_dissonance (0,1): ic 11 (71 vs 60)   # bar 23, offset 22.0
26.1 unprepared_dissonance (0,1): ic 1  (72 vs 59)   # bar 26, offset 25.0
```

These are NOT out of scope — `full_C_3331.trace` places both in stretto
entries (`Entry bar 22 stretto voice=1`, `Entry bar 25 stretto
voice=0`), and in each the fixed subject attacks the downbeat while the
**countersubject sustains** a dissonance that does not resolve down by
step:

- 22.0: subject (v1) attacks C4; CS (v0) sustains B4 (deg 7, M7), next
  CS note D5 — up a third, no downward resolution → not exempt.
- 25.0: subject (v0) attacks C5; CS (v1) sustains B3 (deg 7), next CS
  note D4 — up a third → not exempt.

This is exactly the [[0036]] term's target shape. The plumbing reaches
it: `strong_beat_dissonance_penalty` loads via `_load_cs_weights`
(`countersubject.py` L52-74) into the CS solve at L119, the same path the
suspension weights use (those demonstrably change the CS). Yet the price
moves nothing — at any weight.

## Cause — structural inertness, NOT domination

Byte-identical at weight **500** refutes "the 20 weight was merely
dominated by a competing melodic reward" — a 500 penalty would swamp any
such reward. The term adds no *active* cost: it never shifts the argmin,
and no finite weight will. Two remaining sub-causes, indistinguishable
without one instrumented solve (count the cost vars the term emits):

1. **Pinned CS degree.** The sustained CS note is a constant, not a
   solver variable — part of the transformed kopfmotiv prefix or a
   contour-locked knot — so `d[k_sound]` is fixed, the penalty is a
   constant added to every feasible solution, and the optimum is
   unchanged.
2. **No matching offset.** The term's match conditions
   (`is_strong_beat_onset` AND a fixed attack landing strictly inside a
   CS sustain AND `k_sound is not None`) are never satisfied here, so no
   cost var is emitted at all.

Either way the headline holds: **weight tuning is futile; the fix is
structural.** The slider therefore stays at a sane taste ceiling (max 40)
— no value above 0 does anything on this piece.

This is why the [[0036]] price has never demonstrably fired on real
output: its tests are synthetic fixtures (arm A admits a degree-7
seventh, arm B removes it), but on the actual repro piece it is inert.
"A validator that has never failed proves nothing."

## Direction (gated on the instrumented solve)

- If pinned: free the offending sustained-CS degree to the solver's
  variable set so the price can act, or move prevention to where the pin
  is set (the kopfmotiv-prefix / knot derivation).
- If no-match: repair the term's match conditions so it sees the stretto
  sustain.
- Either way NOT a weight change.

[[0036]] is `implemented`; whether it becomes `superseded` depends on the
instrumented outcome and the fix here. Recorded, not silently re-flagged.

## Scope/name note (separate, smaller defect)

`strong_beat_dissonance_penalty` is CS-only by construction (it fires
only in the CS solve, where `fixed_voices` is non-empty; the subject
solve has no fixed voice and the episode solve is a different engine).
Its name advertises whole-piece reach it does not have, inviting the
operator to turn it up expecting global effect. The slider should be
relabelled to make the CS-only scope explicit. Tracked here as a note,
not the main defect.
