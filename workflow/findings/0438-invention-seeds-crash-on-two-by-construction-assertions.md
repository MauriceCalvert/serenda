---
id: 438
slug: invention-seeds-crash-on-two-by-construction-assertions
severity: medium
disposition: open
scope: episode.render_finalise (emit crossing gate), episode.render_seams._pedal_anchor (free-tail seam pedal)
rules: [L004, L030, L025]
blocked_by: []
---

## Problem

Composing the gesture floor's invention set (#0437; 24 seeds, 12 major and minor keys, seeds `1000 + 21 i`,
master `e038dd8e`) refused 6 seeds. Three of the six are sanctioned L030 episode rejections ("no rhythm transform
yields a clean two-voice..."): Gm/1189 bar 5, Em/1399 bar 26 and F/1420 bar 29. The other three are INVARIANT
assertions, the engine saying its own construction broke:

1. **The emit crossing gate fires** (`render_finalise._assert_no_episode_crossing`, "episode voice crossing survived
   the by-construction gates ... a seat produced a crossed vertical"):
   - E/1126: the soprano sounds below the bass at bar 5 beat 3 for a sixteenth. Drawn subject `subject_C_44_313`.
   - A/1252: the same, at bar 14 beat 3 for a sixteenth. Drawn subject `prize_C_67_60`.
   Seen before: duetto C/1003 on 2026-09-15 (the subject-library-repair log), then filed under nothing.
2. **The dominant pedal has no octave** (`render_seams._pedal_anchor`, "no octave places the dominant pedal (degree 5
   of 'Em') inside register (48, 58)"): Em/1105, drawn subject `subject_Am_66_165`.

## Analysis (summary, not yet traced to a root)

- **Class 2 is arithmetic.** The band handed to the free-tail seam's pedal is 48 to 58, which is ten semitones, less
  than an octave, so it cannot hold every pitch class. B (the dominant of E minor) sits at 47 and 59, both outside it.
  Any band narrower than twelve semitones leaves some degree with no octave, and the key decides which. Where that
  band is computed, and why it can be narrower than an octave, is the open question. The assert is right to refuse
  (L025: no nearest pitch); the band is the defect.
- **Class 1** is a crossing no by-construction gate saw. The gate's own docstring names the one case it covers alone:
  "the post-seat pedal reps that no by-construction gate sees". Both sightings are a sixteenth on beat 3. Whether they
  come from a pedal rep, a seat path, or the natural-scale judgement is not yet read from the traces.

## Repro

Observed on `e038dd8e`. Master has since changed the exposition's octave dodge (`d2e9e51d`, #0408), which can move
the registers every later seat starts from, so re-run these on master first. The `.brief` and `.trace` of each
refusal are written (#0377):

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key E --seed 1126 --out output\f0438_E_1126 --no-pdf --mechanical
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key A --seed 1252 --out output\f0438_A_1252 --no-pdf --mechanical
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Em --seed 1105 --out output\f0438_Em_1105 --no-pdf --mechanical
```

## Coverage

Three of 24 seeds, which is 12.5% of an invention sweep across keys, crash on a construction invariant. Another 12.5%
reject under L030. The C-major seeds the audition convention uses (1000 onward) did not hit either class here, so the
rate is invisible on the usual A/B keys.

## Fix sketch

Trace each class to its producing site before any change. For class 2, find the pedal band's producer and why it can
be narrower than an octave. For class 1, find the seat path that realised the crossed sixteenth. Neither assert should
be loosened (D010: guards detect).
