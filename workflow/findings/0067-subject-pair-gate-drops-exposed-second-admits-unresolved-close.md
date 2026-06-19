---
id: 67
slug: subject-pair-gate-drops-exposed-second-admits-unresolved-close
severity: medium
scope: subject_generator/generate.py (_pair_statement_faults), checker/piece_checker.py
rules: [R015, D012, D013]
blocked_by: []
disposition: open
---

# The subject-pair "piece-clean" gate keeps only parallel/unprepared faults, so a pair whose statement ends on an exposed (voice-crossed) 2nd is admitted as clean

## Origin (M0 sixth listening, 2026-06-19)

Operator audition of the v1.6 M0 **subjects** batch: lab subjects tab,
three candidates each from the seed strips starting at 13, 3331 and 42
(i.e. seeds 13-15, 3331-3333, 42-44). All sang except the third of the
42 strip — **seed 44** (key C) — *"a dissonance somewhere around bar
2.5."* Saved to the library as `full-C-44`.

## Repro

Saved pair: `tools/lab/subjects/full-C-44.subject.yaml`
(seed 44, brief genre=full / affect=Full / home_key=C / curve=arch,
overrides `subject_max_span_diatonic: 10`,
`strong_beat_dissonance_penalty: 40`; `pair_hash` bce45ae8…). The lab
`verify` button regenerates it bit-identically.

Run the generator's own pair gate on the statement alignment:

```python
import sys; sys.path.insert(0, "src")
from fractions import Fraction
from subject_generator.harmony import realise_statement_voices
from checker.piece_checker import check_piece
subj_deg=[1,7,2,1,5,6,7,1,6,7,1,3,2,1,7,5]
subj_dur=["1/8","1/4","1/8","1/4","1/16","1/16","1/8","1/2","1/4","1/4","3/8","1/16","1/16","1/8","1/8","1/4"]
subj_pl=[0,-1,1,0,-3,-2,-1,0,-2,-1,0,2,1,0,-1,-3]
cs_deg=[3,4,5,2,6,7,1,2,6,4,5,1,7,6,4,3,2,6]
cs_dur=["1/8"]*8+["1/2"]+["1/8"]*8+["1/2"]
cs_pl=[0,1,2,-1,3,4,5,6,3,1,2,5,4,3,1,0,-1,3]
F=lambda xs:[Fraction(x) for x in xs]
notes=realise_statement_voices(voices=[(subj_deg,F(subj_dur),subj_pl,5),
                                       (cs_deg,F(cs_dur),cs_pl,4)],key="C",metre=(4,4))
for f in check_piece(notes=notes, metre=(4,4)):
    print(f.kind, float(f.onset), f.voices, f.detail)
```

Output (4/4, onsets in whole-notes, bar 3 = 2.0..3.0):

```
exposed_second 2.75 (0, 1) exposed vertical 2nd (67 vs 69) on a weak beat: a voice is
  leap-isolated (leapt in and out), so the clash is unprepared and unresolved (#0062)
```

The subject ends (voice 0) C–B–**G** (degree 5) over the countersubject's
sustained final **A** (degree 6, a half note held to the close). The
terminal vertical is a **major 2nd, voices crossed** (the CS sits a tone
*above* the subject's cadential note) and **unresolved** — held through
the last quarter. That is the "around bar 2.5" clash the ear caught (the
sustained A enters at onset 2.5, bar 3 beat 3, and clashes through the
cadence; a passing B–A 2nd precedes it at 2.625).

Yet `subject_scorer` rated the pair `overall 0.94`, `melodic_quality
1.0`, and the audition reports `gate.clean: true`.

## Diagnosis

Two layers each decline to act on the detected fault:

1. **The piece checker** emits the clash as kind `exposed_second` — the
   #0062 detector. By #0062's ruling that kind is a **warning that never
   gates**.

2. **The subject-pair gate** `generate._pair_statement_faults`
   (`src/subject_generator/generate.py:566`) runs the full `check_piece`
   on the statement alignment but then filters to a two-kind allowlist:

   ```python
   return [f for f in faults
           if f.kind in ("parallel_perfect", "unprepared_dissonance")]
   ```

   `exposed_second` is not in the set, so the fault is discarded and the
   pair clears the gate. The audition path
   (`tools/lab/subject_runner.py:184`) then hardcodes
   `gate: {clean: True, reasons: []}` "by construction" — so nothing
   downstream re-examines it.

The result: a subject pair whose canonical statement **ends on an
exposed, voice-crossed, unresolved 2nd** is presented to the M0
ratification listening as clean. This is the #0062 class (an exposed
weak-beat 2nd the strong-beat checks miss) surfacing at the **terminal**
of a subject pair, where it is maximally audible, through a gate that
sees the detection and drops it.

## What a fix must address (not yet implemented)

- The subject-pair gate's allowlist is the lever: an exposed 2nd in the
  statement alignment — at least a **terminal / sustained-to-close** one —
  should reject the pair, the same way a parallel perfect does. (A blanket
  rejection of every `exposed_second` may over-constrain mid-statement
  passing clashes that the ear tolerates; the terminal/sustained case is
  the one the operator flagged. Size the gate against the corpus, not
  blindly — D008/D005.)
- This is generation-side prevention (the pair must not be *born*
  ending on a clash), not a checker change — `exposed_second` detection
  already works (#0062). Any change is a wire-but-zeroed amendment under
  the Phase-B subject protocol and closes only on an operator ear verdict,
  not a soft term.
- Related: #0062 (same fault class, episode/piece surface). This finding
  is its subject-generation sibling.

## M0 consequence (OD-1)

The sixth listening's subjects pass is **not clean** — this is the one
ear-flagged subject fault. Per OD-1 it is filed here rather than
ratifying the drain silently; B-tier ordering (OD-2) and the B3 go/no-go
(OD-3) remain the operator's call once the full-piece M0 batch is also
heard.
