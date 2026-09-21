---
id: 391
slug: second-entry-gate-judges-the-orientation-that-does-not-sound
severity: medium
disposition: implemented
scope: counterpoint.certify
rules: []
blocked_by: []
---

## Problem

Stage D's second-entry gate, `counterpoint.certify.answer_profile`, judges the transported countersubject
BELOW the answer (the answer realised at anchor octave 3, the countersubject at 2). The exposition sounds it
the other way up: `data/exordia/standard_exposition.yaml` puts `counter_subject_with_answer` in voice 0 over the
answer in voice 1, and `exordium_span_octave.choose_octave` stacks voice 1 an octave below voice 0. The body
entries do the same whenever the lower voice leads (`entry_planner_lines._fit_and_assign`, `cs_above`).

**Premise strengthened 2026-09-16 (#0408).** On a shared body (a keyboard), the exposition's octave dodge now keeps
the countersubject strictly ABOVE the answer, or refuses. Before #0408 it could seat it under the answer (duetto
G/1005). So the orientation this finding says the gate misjudges is now the only one a keyboard exposition sounds.
Voices on distinct bodies (a consort) are not screened and may still sound either way up.

- A REAL answer is a uniform transposition, so the sounding orientation is the pair's own octave inversion.
  Only octave certification covers it, and the invertible frame's survivor gate requires *one of* 8/10/12, not
  the octave (1 of the committed frame's 500 listed rows certifies `[10, 12]` alone).
- A TONAL answer's mutated head makes new verticals, and nothing checks them the way they sound. A strong-beat
  fifth with the answer on top passes, and sounds as a struck fourth with the countersubject on top; a fourth
  with the answer on top is refused, and would sound as a clean fifth. So the gate errs in both directions.

## Evidence (measured 2026-09-15)

For each listed row with a tonal answer, the (answer, transported countersubject) pair was certified at the
octave: the countersubject lifted above the answer through `certify.invertibility_profile`, the same
realiser and hard-fault set as `answer_profile`. Script (its worktree since pruned): main checkout
`output\pruned_worktrees\subject-library-repair\step4_line_ab\measure_second_entry.py` (read-only over the manifests).

| frame | listed | tonal answer | answer_clean | fault with the CS above the answer |
|---|---|---|---|---|
| `4-4_1bar_bar_2v` (committed; the invention's frame until the line frame lands) | 500 | 322 | 322 | **45** |
| `4-4_1bar_bar_2v_line` (swept 2026-09-15, sg_engaging_subjects_solution.md 4.6) | 500 | 331 | 331 | **30** |

Examples on the committed frame: `prize_C_10_07`, `prize_Am_48_14`, `prize_Am_67_29`, `prize_C_57_38`,
`prize_C_57_45`. Not yet confirmed on a composed piece: the first step of the fix session is to compose one of
these through `standard_exposition` and read the second entry's realised verticals.

## Root

`answer_profile` was written as "is the second entry clean" and reused the statement orientation (subject over
countersubject) for answer over countersubject. The exposition's voice order was never consulted.

## What it touches

Every imitative genre whose exposition sounds `counter_subject_with_answer`: the invention, the duetto (both
`standard_exposition`) and the sinfonia (`three_part_exposition`). Both 2-voice 1-bar frames. The draw-time
filter (`subject_source_dcp_select._row_answer_clean`) and the refusal in `exordium_recipe_material` read the
same verdict.

## Direction (not decided)

Judge the transported countersubject against the answer in BOTH orientations, since the body sounds both. That
is octave certification of the (answer, transported countersubject) pair, at the sweep (`evaluate_pair`) and
in `answer_profile`. The fix changes which rows survive, so re-sweeping and re-promoting each frame is the
operator's call.

## Resolution

2026-09-16, with #0436 (see its Resolution and the worktree's `output\f0436\predictions.md`).
`counterpoint.certify.answer_profile` now judges the second entry AS IT SOUNDS: the answer as an exact transposition
with its accidentals, and the countersubject transported with it, lifted ABOVE the answer by the octave exchange
shift -- the orientation `standard_exposition` and `three_part_exposition` sound, and #0408's dodge enforces on a shared
body. Every answer type is realised; the real-answer short-circuit is gone, because the distance kinds (masked
resolution, the exposed second) are seat-dependent and the statement's certification does not carry to the answer's
seat. Judged BELOW (the old orientation) on the corrected answer, 70-75 of the 322 tonal rows of each 1-bar frame were
refused; ABOVE, 18-19. The new verdict refuses 27 of 500 listed rows on the invertible frame and 12 on the line
frame; both frames were re-swept and re-promoted (every listed row clean). The BOTH-orientations direction sketched
above was not taken: the answer and its countersubject sound in one orientation only (the exposition), measured.
Unchanged, and recorded in the library readme: the 3/4 and 2-bar frames keep their old stamps (no answer exposition
draws them; not rebuildable), and the 3-voice frames carry no stamp (recomputed at draw; the three weaver anchors are
clean under the new verdict).
