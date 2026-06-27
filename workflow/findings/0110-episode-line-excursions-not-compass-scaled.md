---
id: 110
slug: episode-line-excursions-not-compass-scaled
severity: medium
scope: episode/solver+renderer
rules: [D010, A006, L025]
blocked_by: []
disposition: open
---

# Episode line excursions are not scaled to the voice's instrument compass

## Origin (lab recorder duo on an invention, 2026-06-27)

After #0109 unblocked the octave assignment, composing an invention on the
two-voice recorder duo (`baroque_recorder_duo`: recorder_alto `[65,88]` +
recorder_bass `[53,76]`) composes but emits **range faults**: the lower voice
sounds pitches outside its instrument.

## Repro

`compose({"genre": "invention", "affect": "Freude", "seed": 42,
"ensemble": "baroque_recorder_duo"})` (lab RUN #2, `invention_C_42`). Voice 1
(recorder_bass `[53,76]`, a 23-semitone compass):

- realised span **27 semitones** (MIDI 50..77) — wider than the whole instrument;
- bars 10-11 the line dives `…65, 64, 60, 50, 52 | 53, 52, 53, 55, 57, 59, 60…`
  (D3 = 50 is 3 below the F3 floor);
- bar 17 reaches `77` (1 above the E5 ceiling).

Checker faults: `range … pitch 50 outside [53, 76]` (×2 plus 52, 77).

## Root cause

Two layers; the second is the real defect.

**1. Renderer can only translate, not reshape (the symptom).**
`episode_renderer._degrees_to_notes` seats each rendered line by
`_anchor_pos_in_compass` -> `best_octave_shift_into_compass`, which picks the
**whole-octave** shift minimising the line's total breach of the voice compass.
Whole-octave steps preserve diatonic spelling (correct), but they only
*translate* the line. On a keyboard (~60-semitone single-body compass) the slack
(compass minus line width) far exceeds 12, so a zero/near shift always fits and
the corpus is byte-identical. On a 23-semitone recorder the slack is *under* an
octave, so frequently **no** multiple-of-12 shift lands wholly in range (for the
bar-10 segment the in-range continuous shifts are +3..+11 semitones — none a
multiple of 12), and a residual 1-3 semitone breach is unavoidable by octave
shifting. `best_octave_shift_into_compass`'s own comment even *assumes* "a line
never exceeds the instrument's compass in octaves" — that assumption is what a
narrow consort violates.

**2. The episode solver sizes excursions for a keyboard, not the bound voice
(the root cause).** The line's melodic excursions — leap sizes, contour range,
run lengths — come from global limits in `data/episode/solver_config.yaml`
(`step_costs`, `max_run`, `contour_cost_per_step`, the spacing band, …), tuned
for the wide keyboard register. The #0079 work made the register **anchor**
per-voice (`Scoring.voice_planning_band` / `voice_compass`), but the **excursion
magnitude** was never conditioned on the instrument. So an episode line written
for a voice bound to a 23-semitone recorder still gets a keyboard-scale contour
(here a 10-semitone descending dive), which no seating can rescue. This violates
D010 (generators prevent; the range fault is only the guard detecting it) and
A006 (the line should reach the bound instrument's compass through the data
model). It is not duo-specific: any consort whose compass is narrower than a
natural episode line is exposed — latent on the three-voice sinfonia recorder
consort too, for a seed whose episode line runs wide.

## Direction (not yet built — operator asked for analysis, not a fix)

Make episode line **generation** compass-aware at source (D010): bound the
solver's excursion/leap/run limits and the line's realised diatonic span to the
narrower of the keyboard default and the bound voice's compass
(`Scoring.voice_compass` / `voice_planning_band`, already per-voice from #0079),
so a recorder voice is written a line that fits its instrument with margin. The
existing whole-octave seating then suffices. Keyboard genres are unaffected (the
wide compass never binds the new limit) and must stay byte-identical (guard).

A pure renderer-side clamp (e.g. per-note octave folding, or non-octave
transposition) is the wrong layer: it is a downstream fix (D008) that would
mangle the contour and the diatonic spelling. The line must be *born* inside the
compass, not folded into it afterwards.

Do not pre-build before the operator's steer: the magnitude of the excursion
clamp is ear-gated (too tight makes a consort line dull; too loose keeps the
breach), and whether the duo's alto+bass pairing is even wanted is itself an
open taste question (the invention's two equal voices span wider than alto+bass
recorders cover).
