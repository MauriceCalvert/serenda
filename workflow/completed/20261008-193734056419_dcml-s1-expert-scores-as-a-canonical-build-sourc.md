## 2026-10-08 (19:37) — DCML S1: expert scores as a canonical build source

dcml_programme.md S1 built and rehearsed: DCML expert-annotated scores are a canonical build source.

tools/corpus/dcml_to_midi.py transcribes every row of tools/corpus/dcml_sources.yaml (89 canonical rows:
BWV 806-817 less 813/5, plus 1013; 69 Scarlatti rows for S7) into d:\downloads\serenda\sources\dcml\<db>\
as dcml_*.mid: ppq 1440 (every DCML position is a whole tick there), one track per staff, written
durations, measures placed by DCML's mc_offset (dcml_place) so the bar grid holds, annotations as
dcml: text events. Byte-deterministic; all 158 files parse through the build's own reader with note
counts equal to DCML's onsets.

The build reads them as a third root (--dcml), a third file family (dcml, by filename prefix), and
selection's new score_source rule (operator ruling R1) prefers them; the family is left out of
segmentation_witness (its ordinal is the catalogue's). load 2.1.0, select 2.2.0.

Rehearsal build in the worktree, certify GREEN (0 violations). Prediction held: 89 movements changed
preferred source, all to DCML files, all by score_source, none elsewhere; metre-less preferred
movements 81 -> 54 (all 27 English-suite ones fixed). 366 targeted tests pass.
