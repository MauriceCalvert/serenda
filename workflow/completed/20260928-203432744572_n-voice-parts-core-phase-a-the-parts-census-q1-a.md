## 2026-09-28 (20:34) — N-voice parts core, Phase A: the parts census, Q1 as a tool, reference renders; stopped for his rulings

Worktree serenda-wt\nvoice-parts (s/nvoice-parts off master eb1b9396a), nothing committed. Prompt: serenda-wt\_prompts\continue_nvoice_parts.md; state in output\nvoice_parts\STATUS.md; report output\nvoice_parts\phase_a_report.md.

Census (tools/nvoice_parts_*.py, data/selection/{formations,part_map}.yaml, data/mined/nvoice/parts_census/census.yaml): 333 movements in 11 formation classes, each pair of PARTS classed by body topology. Headline, Bach: keyboard one body 0.5% inverted; obbligato rh~lh 0.0%, solo~rh 25%; organ manual pair 18%; trio trebles 32% (within an octave 91%, unison 6.1%, fused 4.5% of bars). Ours: recorder_trio sinfonia G/2004 top pair 1.2% inverted, 19.5% unison; published 007 never crosses, middle part never holds a lead turn.

One independent method verifier: pair geometry reproduced to the last digit; 4 major + 12 minor defects (legacy clock, doubling through a third actuator, selection, by-name pooling; tie-break, count-in bar, quantiles, ...) all fixed, listed in definitions.md S9b.

Q1: tools/q1.py (+ q1_sets, q1_diff, tests), sets as data. Baseline on master: published 004/005/006/008/009 identical, 007 moves, 003 refuses (both pre-existing). publish_folder._PASSED_KEYS gains subject_library (003's imported pin).

Renders: BACH_1039-2 two flutes, BACH_525-1 two manuals, TELEMANN four violins in d:\downloads\serenda\. His ear: "2 flutes, clearly"; "2 lines, clearly".

Tests: census 87, q1 19, publish_folder 8 pass; lawcheck clean. Outstanding (outside the lane, asked him): humaniser rubato accumulates across voices (timing_offsets._rubato_offsets); the edit guard refuses d:\downloads writes.
