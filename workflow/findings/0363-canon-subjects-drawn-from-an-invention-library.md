---
id: 363
slug: canon-subjects-drawn-from-an-invention-library
severity: high
disposition: open
scope: subject_source_dcp, canon.draw
rules: [D010, L017]
blocked_by: []
---

## Problem

A canon draws its subject from a library admitted on **double-counterpoint invertibility** -- an
invention/fugue property the canon path then explicitly discards. It is never selected for working
as a canon at its own preset's `(delay, interval, inversion)`.

`subject_source.DEFAULT_SUBJECT_SOURCE` is `DcpSubjectSource`, *"the committed DCP
counterpoint-solver subject library -- the SOLE subject source"*. The manifest header states the
admission criterion:

> *Criterion (OR): a subject is kept if it is invertible in double counterpoint at AT LEAST ONE of
> the octave (8), tenth (10) or twelfth (12).*

And `subject_source_dcp` records that the canon family *"read ONLY the subject line"* -- it takes
the subject and drops the countersubject, which is the entire double-counterpoint half. The canon
is drawing from a pool whose entry ticket it throws away at the door.

## Measured

`data/counterpoint/subjects/4-4_1bar_bar_2v/subject_prizes.yaml`, the frame a 2-voice canon draws:

| population | count | canon-relevant? |
|---|---|---|
| pairs searched | 79,659 | -- |
| invertible in double counterpoint | 57,391 (72%) | **no** |
| **with a viable SELF-stretto** | **3,138** (3.9%) | **yes** -- a canon is a perpetual stretto |
| **with a viable MIRROR-stretto** | **14,118** (17.7%) | **yes** -- these presets invert |
| GRAIL prize stratum | 982 | mixed |
| **listed in the manifest (the drawable pool)** | **500** | what is actually drawn |

The 500 are `10th AND 12th invertible AND self-stretto AND mirror-stretto` -- two criteria the
canon discards ANDed with two it needs. For the inverting presets the canon-relevant population is
**14,118** and the draw sees **500**, about **3.5%** of it. Thousands of subjects that would serve
a canon never enter the library because they are not invertible in double counterpoint.

**The draw itself is not the bottleneck.** Measured over the engine's full 40-draw budget: ~24
reach `canon_admit` (the breathing filter kills the rest) and all 24 are DISTINCT -- 74 distinct
subjects over 74 draws across three seeds, no resampling. The budget is spent efficiently on the
wrong pool.

## The stretto evidence does not cover the delay the presets use

`stretto_offsets` and `inversion_stretto_offsets` are the one genuinely canon-relevant thing in
those rows -- and every certified offset is short: `3/16`, `1/4`, `3/8`, `7/16`, all under half a
whole note. The presets ask for something else entirely:

```
canon_fifth_accompanied  v0: delay 2 whole notes, level 4, inversion true
drawn subject length:        2 whole notes
```

The delay EQUALS the subject length: the follower enters as the leader finishes. That is not the
stretto the library certified. So the rows' canon-relevant data is evidence about a different
musical situation from the one the presets create, and nothing anywhere checks the one they do.

## Why this matters beyond the pool size

It is the upstream cause of a class of downstream repair:

- **Register.** #0355 found the image seated against a line it never sounds. Fixing the probe made
  the register measurably correct and the ear preferred the old accident, because the subject was
  never chosen to sit well at this preset's map -- the seat is left closing a gap in 12-semitone
  steps that the map never opened.
- **Rhythm.** The breathing filter discards ~40% of draws AFTER the fact for 32nds and long fast
  runs. The library was not selected for canon rhythm either.
- **The admit gate is now toothless.** Measured: `canon_admit.refusal` accepts **48 of 48** draws
  across four presets. Since #0354 put the instrument's own compass `(29, 89)` behind it, it
  refuses nothing -- so the solver is the only surviving filter, and it selects for solvability,
  not for musical fit.

The shape is the one Bach did not have: he chose a subject FOR its canon; this engine chooses a
subject for something else and repairs the consequences downstream with coarser and coarser tools.

## Fix sketch

A canon subject SEARCH, selecting on canon criteria: viable imitation against its own image at the
preset's own `(delay, interval, inversion)`, a breathing-compatible rhythm, and a register that
fits the preset's map on its consort. The machinery exists -- `tools/dcp_subject_search.py`
produced these manifests and already computes stretto viability -- so what changes is the
CRITERION and the offsets it certifies, not the search.

Open questions for whoever takes it, none of them cheap to assume:

* **Does the draw walk the whole manifest?** 74 consecutive draws were distinct, but it was not
  established that the sequence reaches all 500 rather than a seeded region of it. If the
  effective pool is narrower than 500 the numbers above understate the problem.
* **What replaces invertibility as the breadth criterion?** Dropping it entirely admits ~14k
  subjects for the inverting presets; some second axis will be wanted for ranking.
* **Per-preset or shared?** A subject viable at `delay 2, level 4, inverted` need not be viable at
  `delay 2, level 0, inverted` (`contrary`). A shared canon pool may not exist, and per-preset
  manifests are a different shape of artefact.

## Relation

- **#0355** (implemented, `85e00576`) is the register symptom. Its ear gate is the evidence that a
  correct seat cannot rescue a subject chosen without reference to its register.
- **`canon_contrary` specifically**: its preset is a pure mirror at `level: 0` while its
  `violin_cello` consort separates the voices by 20 semitones, so map and consort disagree about
  how far apart the voices sit. It scored worst on every register measure (10 of 48 within a
  semitone, against 27-29 for the others) on IDENTICAL subjects -- verified: all four presets draw
  byte-identical subjects at the same seed, so the difference is entirely the map. Whether
  `contrary` should carry a level offset for that consort is a musical question for the operator
  and is not folded in here.
- Operator observation 2026-09-14, unfiled: *"the subject, with a rest, is strange"* -- the
  breathing work (`55af8e76`) gives subjects holds and rests, and it affects every canon
  independently of this. Recorded so it is not lost; it needs its own repro.
