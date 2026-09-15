## 2026-09-15 (15:53) — L002 pitch tables to one home; #0371 guide re-harvested and closed

L002 (pitch-name / note-letter tables)
- common/constants_notation now holds each table once, re-exported by common.constants: PITCH_CLASS_NAMES (sharp), PITCH_CLASS_NAMES_FLAT, PITCH_CLASS_NAMES_MIXED (the key finder's C# Eb F# Ab Bb spelling), NOTE_LETTERS and NATURAL_PC (hoisted from output.pitch_letters so subject_generator, weave and tools need not reach into the notation layer), beside KEY_PC.
- 29 modules repointed (src + tools). Same-concept variants are DERIVED, never re-typed: corpus.pipeline PITCH_CLASS_BY_NAME = KEY_PC + B#/Fb/E#/Cb; subject_extract = upper-cased KEY_PC + FB/E#/CB; decorate_key = KEY_PC with engraved glyphs; gesture_regions and grammar_executor = the sharp table's inverse; keysignature._ENHARMONIC = the sharp/flat pairing; weave_frame's letter semitone = NATURAL_PC[NOTE_LETTERS[i]]. The extra enharmonics were measured absent from every legacy DB InferPitch and every corpus/samples header.
- Behaviour-neutral: every derived table asserted equal to its pre-merge literal; M008 flat or down everywhere (constants_notation 13 -> 17).
- New guard tests/pitch_table_single_home_test.py compares VALUES, so a copy under any name fails (reject + accept fixtures). Exempt: `# lawcheck: vendored` files and tools/weave_prototype.
- Operator decisions: deleted src/corpus/research/ (5 scripts; the gesture docstrings and #0350 now cite 0d63d788); deleted the prototype's 33 audit scripts and 8 fixture_*.json, build/data/out kept.
- Surfaced and fixed: theory_constant_single_home_test read gait/renderer.py, renamed gait_renderer.py at 256a6739 (red on master).

#0371 (Composer's Guide)
- 96 stale paths (95 declared + 1 in a detail): 23 repointed, 73 dropped, by class (M010 cull, device_schedule prefix rename, figuration package, excised Forms, kopfmotiv engine, archived docs). Excised content dropped from 15 digest sections and 13 frags; guide rebuilt, never hand-edited. One re-harvest over-edit (CONTINUOUS_FLOW_IDIOMS) reverted; the live prelude row corrected.
- Filed #0374 (the guide misdescribes the live system, incl. the three knobs 5a93f623 retired), #0375 (excision leftovers: suites.yaml culled movements, preset-less occasions, inert knobs) and #0376 (below). Renumbered at integration: master's 5a93f623 had taken 0372/0373, and its #0372 already covers the surface algebra.

Gates (after rebasing over 5a93f623 and e0071b79)
- Targeted tests 443 passed / 41 skipped; guide path guard and table value guard green; lawcheck --new-only clean; validate.py OK (369); guide rebuild byte-identical.
- Confirming compose: minuet seed 1000, 4 s, 19 bars, 0 errors, 0 warnings, engraved. sinfonia seed 7 first ran 19 min inside the weave backtracking search (13 nodes/s, a full check_piece per node, a 20k-node budget before a refusal, then subject substitution) and was killed -- pre-existing, filed #0376 (operator: minutes per compose is unacceptable).
