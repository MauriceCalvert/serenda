---
id: 56
slug: cs-knot-pinning-entry-strongbeat-clang
severity: high
scope: subject_generator/solver, subject_generator/harmony, subject_generator/countersubject, subject_generator/generate
rules: [R014, R015, D010, A007]
blocked_by: []
disposition: implemented
---

# Unprepared strong-beat dissonances at exposition entries

> The slug's "CS knot-pinning" hypothesis was REFUTED during diagnosis.
> The verified root cause is below.

## Symptom

Full (`briefs/full.yaml`, default tunables), the three acceptance seeds --
recurring entry `unprepared_dissonance` warnings (voices 0, 1):

```
seed 42:   4.3, 5.3, 6.1, 6.3
seed 3331: 5.3, 6.3
seed 13:   6.1, 6.3
```

The countersubject forms a 2nd/7th -- or a 5th the entry's octaves realise
as a 4th -- with the entering ANSWER on a strong beat.

## Root cause (verified)

Two compounding defects.

1. **Single vs double counterpoint.** The CS was made consonant against the
   SUBJECT only (`generate_countersubject`), but `standard_exposition` plays
   it against the ANSWER (voice 1 = answer, voice 0 = CS). The tonally
   mutated answer differs from the subject in the head, so a CS clean
   against the subject clangs against the answer. Double counterpoint was
   never enforced.

2. **An R014 priority inversion in the strong-beat gate.** Solver Step 2
   seeded the CS degree set by each degree's interval to the TONIC
   (C03 `chord_membership_e`) -> `{1,3,6}` at the octave, and the R014
   relaxation fired only when that seed emptied ALONE -- never when the seed
   left `{1,3,6}` and per-voice consonance then emptied THAT. So a degree
   genuinely consonant-and-invertible with both voices (e.g. degree 4 vs
   answer-degree 2: a 3rd that inverts to a 6th) was rejected as a false
   clang: a lower-priority chord-membership rule overruling R015. A/B
   verified -- dropping the tonic seed turned 100% of the apparent "duds"
   feasible.

Three earlier root-cause claims (CS knot-pinning; an active CS-solve
strong-beat penalty; a subject/answer alignment mismatch) were each tried
and refuted. The seed/R014 inversion is the one that held.

## Resolution

- `harmony.consonant_cs_degrees` -- single source of truth for the
  strong-beat gate: tonic chord-membership seed, then R014-relaxed to
  per-voice consonance when the two conflict. Additive -- feasible beats are
  byte-identical; the relaxation only rescues a beat the seed falsely failed.
- `solver.py` Step 2 refactored to call it (A007; the dud filter and the
  solve now agree by construction).
- `generate.py` -- CS1 solved as DOUBLE counterpoint: the answer is a second
  fixed voice. `harmony.answer_pitch_levels` (shared with
  `exordium_recipe._answer_pitch_levels`) gives its realised contour.
- `countersubject.double_counterpoint_dud_beats` -- a cheap degree-class
  pre-screen (and instrumentation): drops a (subject, answer) pair only when
  NO CS degree is consonant with both at some strong beat.
- `countersubject._cs_realised_clean` -- checks the CS against each fixed
  voice PAIRWISE (subject and answer never co-sound, so a combined
  realisation would fabricate a spurious subject-vs-answer clash).

Verified (Full {42, 3331, 13}, default tunables): entry clangs eliminated on
all three; subject-pool exhaustion gone at the default pool (the relaxation,
not pool-widening, was the fix); full suite green (541 passed).

Dependents: #0051 (entry simultaneous-attack clangs) is resolved by this and
flipped to implemented. #0050 (stretto clangs) is a SEPARATE mechanism
(subject-vs-subject at the stretto offset), now unblocked. The selection
shift exposed episode parallel fifths on seed 13 (bars 8, 22) -- filed as
#0057.
