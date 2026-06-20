---
id: 67
slug: subject-pair-gate-admits-crossed-minor-second
severity: medium
scope: subject_generator/generate.py (_attempt_pair, _crossed_minor_seconds)
rules: [D012, D013]
blocked_by: []
disposition: implemented
---

# A crossed minor 2nd in the home-key statement (countersubject a semitone above the subject) goes undetected and the subject-pair gate admits it

## Origin (M0 sixth listening, 2026-06-19)

Operator audition of the v1.6 M0 **subjects** batch (lab subjects tab,
three candidates each from the seed strips at 13, 3331, 42 → seeds
13-15, 3331-3333, 42-44). All sang except the third of the 42 strip —
**seed 44** (key C) — *"a dissonance somewhere around bar 2.5."* Saved
to the library as `full-C-44`.

## What it actually is (corrected diagnosis)

The first hypothesis — that the pair *ends* on an exposed 2nd — was
**wrong**: seed 3331 (liked) has a byte-identical terminal sonority, so
the close cannot be the discriminator. The real, ear-confirmed fault is a
**crossed minor 2nd** in bar 2's back half ("bar 2.5"): the
countersubject (lower role) crosses a **semitone above** the subject
while one voice sustains.

Generated with the operator's knobs (`subject_max_span_diatonic: 10`,
`strong_beat_dissonance_penalty: 40`), the C-major statement of seed 44
holds, at onset 1.75 (bar 2, beat 4):

```
v0 (subject)  B3 (sustained 1.75–2.0)
v1 (CS)       C4 (1.75–1.875)        → minor 2nd, CS a semitone ABOVE the subject
```

`check_piece` flags **none of it**: the notes are stepwise, so #0062's
leap-isolation test never fires, and the existing voice-crossing check
does not catch this offset. The pair scored `overall 0.94`,
`melodic_quality 1.0`, gate `clean: true`.

The discriminator is sharp and confirmed across the whole M0 batch (same
knobs, C-major home-key statement — the key the subjects-tab audition
plays):

| seed | operator | home-key crossed dissonance |
|------|----------|-----------------------------|
| 42, 43 | liked | none |
| 13   | liked | crossed **major** 2nd (ic2) @ 1.75 |
| 3331 | liked | crossed **major** 2nd (ic2) @ 1.25 |
| **44** | **flagged** | crossed **minor** 2nd (ic1) @ 1.75 |

So: an **uncrossed** minor 2nd (subject above CS, e.g. seed 44 @ 0.625,
shared with the liked 3331) and a **crossed major** 2nd (seeds 13/3331)
are both tolerated by the ear. Only the **crossed semitone** offends.
Seed 44 is the sole seed with one.

## Repro

Saved pair: `tools/lab/subjects/full-C-44.subject.yaml`. To see the
clash via the real gate realisation:

```python
import sys; sys.path.insert(0, "src")
from fractions import Fraction
from types import SimpleNamespace
from subject_generator.generate import _realise_pair_statement, _crossed_minor_seconds
f=lambda xs:[Fraction(x) for x in xs]
pair=SimpleNamespace(
  subject_degrees=[1,7,2,1,5,6,7,1,6,7,1,3,2,1,7,5],
  subject_durations=f(["1/8","1/4","1/8","1/4","1/16","1/16","1/8","1/2","1/4","1/4","3/8","1/16","1/16","1/8","1/8","1/4"]),
  subject_pitch_levels=[0,-1,1,0,-3,-2,-1,0,-2,-1,0,2,1,0,-1,-3],
  cs1_degrees=[3,4,5,2,6,7,1,2,6,4,5,1,7,6,4,3,2,6],
  cs1_durations=f(["1/8"]*8+["1/2"]+["1/8"]*8+["1/2"]),
  cs1_pitch_levels=[0,1,2,-1,3,4,5,6,3,1,2,5,4,3,1,0,-1,3], metre=(4,4))
print(_crossed_minor_seconds(_realise_pair_statement(pair, "C")))  # -> fault @ 1.75
```

## Fix landed (wire-but-zeroed, awaiting M0 audition)

`REJECT_CROSSED_MINOR_SECOND` (sg_tunables.yaml
`reject_crossed_minor_second`, default **0** = frozen). When armed,
`_attempt_pair` rejects a pair whose **home-key** statement contains a
crossed minor 2nd, forcing the deterministic retry to a cleaner pair.

- **Home-key only, by design.** Unlike the parallel/dissonance statement
  walk — transposition-invariant, so judged in every journey mode — a
  crossing's *quality* (major vs minor 2nd) is mode-dependent. Seeds 13
  and 3331 carry a crossed minor 2nd in their A-minor statement but a
  crossed *major* 2nd in C major, the key the audition played and the ear
  approved. Judging the crossed 2nd in every mode would silently re-roll
  the approved subjects; judging it in the home key alone changes **only
  seed 44** (verified: 13/42/43/3331 byte-identical with the flag armed,
  seed 44 → a new pair `4d05b06d…` with no home-key crossed minor 2nd).
  The minor-mode crossings of 13/3331 are a real but unflagged subtlety —
  the actual entries are realised at planner-chosen octaves, not the
  statement's fixed anchors — left for a separate decision.
- **Falsifiable fixtures** (`tests/sg_generate_test.py`): the detector
  must reject a crossed semitone, and must ignore both an uncrossed minor
  2nd and a crossed major 2nd; the seed-44 home-key statement must flag
  one at 1.75; `_pair_statement_faults` must stay pure (no crossed-2nd in
  the per-key walk).
- **Closes on the operator's ear**, not here: arm the lab knob "reject
  crossed minor 2nd", regenerate seed 44, audition the replacement; if it
  is an improvement, the default moves to 1 (operator ruling).

## M0 consequence (OD-1)

The subjects pass is ratified for this seed once the seed-44 replacement
is auditioned. A check_piece-side detector for crossed semitones (so full
pieces are guarded too, not just subject generation) is a candidate
follow-up, deferred to keep this change's blast radius to subject
generation.

## Resolution

Operator auditioned both pairs in the lab (2026-06-20): saved
`full-C-44-0` (`reject_crossed_minor_second=0`, hash `bce45ae8…`) and
`full-C-44-1` (`=1`, hash `4d05b06d…`). Verdict: *"-1 sounds better, no
clang."* `full-C-44-0`/`-1` are very different (a whole new pair, since
the gate rejects and the deterministic retry re-rolls); `full-C-42-0`/`-1`
are identical (seed 42 has no crossed minor 2nd — the no-op confirms the
fix is targeted).

Architecture ruled (operator asked: fix the CS instead?): keep the
**gate**, not a CS-solve constraint. The statement walk is already the
single authority for intrinsic pair faults (parallels, dissonances) and
works by reject-and-retry; the crossed minor 2nd is the same class.
Gate-and-retry is prevention, not a downstream fix (D008). And the
crossing is a property of the fixed-anchor statement alignment the
audition plays, not an intrinsic CS defect — the realised piece re-voices
octaves — so a CS-solve constraint would bake a judging-frame convention
into the model and tighten the deliberately-free weak-beat space.

Default moved to **1** (`data/rules/sg_tunables.yaml`); the curated lab
knob was dropped once the ruling landed (f6e22c6). Detection lives in the
gate (`_crossed_minor_seconds`
over the home-key `_realise_pair_statement`); a `check_piece`-side
detector (D010, so composed pieces are guarded too) is filed as a loose
item in `workflow/todo.md`.
