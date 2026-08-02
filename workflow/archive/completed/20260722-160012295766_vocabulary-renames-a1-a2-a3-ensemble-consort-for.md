## 2026-07-22 (16:00) — Vocabulary renames A1/A2/A3 (ensemble→consort, forces→instrumentation, ambitus→compass) + finding 0180 finalized

Executed rename.md's three behaviour-preserving term renames as separate findings, then finalized finding 0180.

A1 (0181) ensemble→consort: case-preserving rename across code/data/tests/tools/docs; git mv data/ensembles→data/consorts, src/mix/ensemble*.py→consort*.py, 2 tests, guide fragment. Generic prose, GM program names, instrument YAMLs, frozen artifacts left. No forces:ensemble value existed. 109 targeted tests pass; gavotte/bourree/bwv1054 .note BYTE-IDENTICAL vs baseline.

A2 (0182) forces→instrumentation + src/forces→src/playability (operator-approved): careful concept rename avoiding English-verb "forces"/"enforces"/"reinforces"; full-rename in 7 vetted concept-only files, high-confidence patterns elsewhere; brief/genre key now instrumentation:. git mv package + forces_playability_test. Fixed a def/call split compileall misses. 216 tests pass; gavotte/bourree/bwv1054/minuet/fortspinnung .note BYTE-IDENTICAL.

A3 (0183) ambitus→compass at INSTRUMENT-range sites only (audited): _assert_compass_overlap + message + base/imitative prose; git mv ambitus_overlap_test→compass_overlap_test; new music4dummies/compass.html; ambitus.html realigned to "line's realised span". Line-span km/cs_ambitus + viterbi kept. invention .note BYTE-IDENTICAL.

Finding 0180: definitions.md Forces deferral-note replaced by real Instrumentation & Consort value section; vocabulary.md §5/§6 flipped [fixing]→[canonical].

validate.py: 176 findings valid. Pre-existing failures (lab_core_test x11, gesture_vocab_port_test GestureSeed.minor_affinity) confirmed on master, not caused by renames. Deferred: section→span (rename.md §B, needs ratification); optional flatten of playability.playability. NOT committed (awaiting operator approval).
