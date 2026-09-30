## 2026-09-30 (14:06) — WTC II keys: canonical rebuilt, swapped into main, every stamped artefact re-stamped

Lane wtc-keys-rebuild, 2026-09-29/30. Rulings: "Fix source now, rebuild after K10" (source fix ede89cb0b) and, 2026-09-30, "Swap now, re-stamp N-voice data".

BUILD. Rehearsed from scratch in the worktree (a catalogue edit plans REBUILD), certify GREEN. Same-roster: against the 2026-09-23 DB, 20 tMovement rows change key/key_authority (the five works' per-movement files: 872 fugue D-flat -> C-sharp major, 879 -> E minor, 881 -> F minor, 883 A -> F-sharp minor, 893 D -> B minor, and NULL -> catalogue on the per-movement played files; 872/1 authority only; the three whole-work files keep theirs). Beside the catalogue digest and the build dates (tDerivation, tFile.imported, Tier-2 run_date), every column of every table is identical, ids included.

INSTALLED in the main checkout 2026-09-30 13:55 (old DB kept as corpus\canonical.db.prev-20260929; no lock met; SHA256 verified), corpus\samples\bach regenerated (old kept as bach.prev-20260929; 9 .note headers change, identical to the pre-built set), certify in main GREEN.

RE-MINED, by reading every reader of tMovement.key: tonal_answer.yaml (BWV 883/893 fugue degrees a third up, both subjects now open on degree 5; opening degree 5 at the fourth 12 of 12, docs updated in counterpoint.answer and the _corpus readme). Stamp only: countersubject_figures.yaml, the six pipeline slices, the three entry_seam.yaml.

RE-STAMPED, every other artefact on the old stamp, by its own tool: nvoice frame_ranks_2v/3v with preludes_3v/register_frame.yaml, texture_2v/3v, seat_census_3v, finals_census, companion_profile, parts_census, part_kinds_calibration. No measured value moved; beside the stamps only provenance did (code head and closure counts, the finals census's digests of the re-stamped frame files, and generated prose naming playability_body_reach.body_reach, renamed by K8).

NOT regenerated (their owners' acts): data/cadences/bach_finals.json (compose-time; the fix adds 5 finals: 879/2, 881/2, 883/2, 893/1, 893/2), countersubject_span.yaml (the fix moves nothing). The subject-repeats worktree's uncommitted subject_heads.yaml and subject_spin.yaml carry the old stamp.

Tests: 683 passed against the rehearsed DB (targeted, 4 processes); validate and lawcheck green. No composed note moves.
