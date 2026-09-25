## 2026-09-25 (04:53) — Cello C0 step 4: the anti-copy gate and Bach through the checker, committed

Cello rewrite commit 4 (docs/Tier3_Design/cello_prelude_passage.md S7.8, S7.11 row 4): the gate tools, committed this time (the violin's were scratch-only).

What changed:
- src/analysis/anticopy/ (anticopy_line, anticopy_sources, anticopy_gate, anticopy_landmarks; 41, 80, 51, 69 statements) with tools/analysis/anticopy_cli.py (44; --slice --db --note --trace, exit 1 on HARD). HARD = 4+ bars equal in contour AND downbeat root motion to a source's, failing closed where the source has no roots; REPORTED = longest exact interval run per source (flag > 13) and the LANDMARK rule (same pitch, same tonic mode-free, same role class) against the hand-read table data/anticopy/landmarks.yaml (50 rows from slice B S1, S2a incl. the stopped pins, S5a; keys from _HAND_KEYS).
- Roots: chains.yaml publishes the root grid but does not hold it; the grid is the chains miner's _HAND_ROOTS/_READ_ROOTS, imported (never copied) by the CLI loading the miner by path. Asserted before use: the published position counts and the part bars equal today's DB (1007 42, 1008 63, 1009 88, 1010 91, 1011 intro 1-26, 1012 104).
- tests/analysis/checker_bowed_preludes_test.py: Bach's twelve bowed preludes through the real check_piece, S7.8's counts exactly; it replaces checker_calibration.yaml as the record (the yaml goes at commit 6).
- tests/analysis/anticopy_test.py + tests/fixtures/anticopy/ (constructed landmark cases; the violin's six released lines copied byte-identical from the baseline, never recomposed).
- Runbook: the anti-copy CLI, the read protocol (the COPIED question verbatim, the schema), the COPIED adjudication, SERENDA_CORPUS.
- The stale F3 counts corrected, dated 2026-09-25: laws.md D019, piece_checker.md, violin_prelude.md (lines 16, 1067, 1107 and the calibration-drift paragraphs), repetition_pedal.py's docstring; data/mined/_readme.md and cello_prelude.md S8.6 no longer call checker_calibration.yaml owed a re-mine. Cause of the old 7 -> 5: the pre-2026-09-23 1005/4 source wrote its repeats out (2392 onsets against today's 1196), so each of its two cells counted twice.

Prediction vs measurement:
- Screens: predicted 0 bytes, only commit 1's walk_grammar in the .brief -> differing files 0; .brief residue exactly walk_grammar in all ten.
- Set V: predicted green but the known stamp red -> identical to commit 3 (95/18/18/15/64/15/2/29/20/34/13/28/12, valve 29+7 skipped, grammar 1 failed 73 passed: check_every_cited_mine_carries_the_promoted_corpus_stamp; quality 22).
- checker_bowed_preludes_test: predicted S7.8 exactly -> 16 passed, RAN (SERENDA_CORPUS): F3 literal 3 (5 before P1), dead 0, range 0, unseated 1, bar_shape 0; cello literal 8 (10 before P1), dead 10, range 20, unseated 39, bar_shape 2.
- anticopy_test: predicted every must-reject HARD, the root guards refusing, the 14-run flagged, landmarks G minor 4 / Eb 4 / F#m 2 / E 1 / F minor 0 -> 30 passed, RAN.
- Violin released lines: predicted 0 HARD, longest B 7 G 9 Bb 7 Bm 9, D <= 9, A 9; G and Bm's 14 cleared runs vs 1009/1 -> all as predicted (D 7); D and A carry 28 cleared runs each in their open-PEDAL pins, all cleared by roots.
- ONE MISS, in my own enumeration: I predicted D 1000's landmark report as its approach (A3 dominant pedal) against 1012/1 68-74, 90-91 only; the tool also reports 1008/1 43-47, the open A3 dominant pedal of D minor, which the rule's parallel-mode clause matches by definition. The tool applies the specified rule; nothing was tuned.
