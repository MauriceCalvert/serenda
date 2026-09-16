---
id: 438
slug: invention-seeds-crash-on-two-by-construction-assertions
severity: medium
disposition: implemented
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

## Resolution

2026-09-16, worktree `f0438-construction-asserts`. The repros were re-run on master `c0c2787c` first:

- **Class 1 (emit crossing gate) no longer reproduces.** A/1252 composes with 0 errors. E/1126 no longer crosses
  at bar 5. It now runs past the exposition, which #0408's octave dodge changed (`d2e9e51d`), and refuses later on
  class 2. With the pedal fixed it composes with 0 errors (below). No sighting is left to trace. The gate stays as
  it is and will fire again if one returns.
- **Class 2 (dominant pedal has no octave) is fixed.** Root: the episode band is a register TARGET at least a
  fifth wide (`episode_planner_register._MIN_REGISTER_WIDTH`), not an octave, so it need not hold the pedal's pitch
  class. `render_seams._pedal_anchor` asked it to anyway, with its own stricter octave rule. The episode's octave
  authority (`episode_planner_octaves`, used for every skeleton pitch) already seats a pitch its band omits:
  nearest the band. Now the pedal keeps the lowest octave its band holds, as before, so every piece that composed
  is unchanged. Only when the band omits the pitch class does it take that authority's octave
  (`nearest_register_octave`, which now takes an optional instrument compass bounding both of its scans, so a
  pitch the instrument lacks is never a candidate). A compass that holds no octave of the pedal still refuses.
  Tests: `tests/episode_pedal_anchor_test.py` (the E/1126 band 48..58 seats B2; a compass floored at 48 seats B3
  rather than refusing; a compass holding no B refuses).
- **Confirmed:** invention E/1126 composes with 0 errors and 9 warnings; the bar-38 dominant pedal sounds B2 (47),
  as predicted.
- **Blind Bob on E/1126: NOT FIT.** His faults are the queue's known classes (literal returns #0413/#0415, crossings #0439, stretto seams) plus the pedal episode's texture, which this fix only let compose: filed #0465.
- **Em/1105** now refuses on a third invariant, the exposition's octave seat. Filed as #0464.
