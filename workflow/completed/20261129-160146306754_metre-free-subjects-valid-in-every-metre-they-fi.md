## 2026-11-29 (16:01) — Metre-free subjects: valid in every metre they fit

A subject is a metre-free line, valid in every metre it fits (operator 2026-11-29: "no frame, no metre concept up front; generate the subject, find valid metres, it is valid for those").

Model: subject_dcp_mapping.valid_frames(durations) names the frames a line fits. The sweep certifies a line in each (shared_subjects: a frame takes its own picks plus every line a peer frame picked that it also fits and screens; the frames' seen sets advance together so picks never depend on who asks; a one-frame sweep is unchanged). A frame is an output and the Composer's join key, never an input.
Catalogue: subjects.yaml version 2, one entry per LINE, id = mode letter + 7 base-36 digits of the line hash (same in every metre), frames: one record per metre (frame, audition with that metre's counts, devices, combinations). The v1 collector kept one metre per stem and silently dropped the others: 82 of 3138 lines in the 2026-11 sweep were valid in 6/8 x2 and 12/8 x1. Regenerated from output/test8/run-y2t15m28: 3138 subjects, 3220 records.
Readers: subject_dcp_flat_library yields a row per (subject, frame) with metres and the table's counts; flat_subject(stem, frame) refuses an ambiguous or invalid metre naming the valid ones. Composer: table columns come from the server, a "Valid in" fact, list = subjects valid in the Brief's metre and mode.
Checked: A23U7YVT pinned composes in 12/8 x1 (0 errors, 16 warnings) and 6/8 x2 (0 errors, 13 warnings). Old ids (A84063O7L4GQU ...) no longer exist; the blind seed draw still reads the per-frame library.
Stale tests fixed on the way: the 2/2 and 3/2 sweep metres left in de6ff9947 and the Accepted log wording changed.
Not done: stage-one composing still draws in 3/4, 4/4, 6/8 contexts; no re-sweep yet to see how many multi-metre lines the shared selection yields; 3-voice layering still needs a committed 2-voice frame per metre.
