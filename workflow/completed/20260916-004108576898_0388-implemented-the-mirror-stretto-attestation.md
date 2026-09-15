## 2026-09-16 (00:41) — #0388 implemented: the mirror-stretto attestation reads the first change of pitch, so a repeated-note head publishes

checker.device_attest_recover.recover_delayed_imitation compared each line's FIRST move; a subject head that repeats its opening pitch (prize_C_16_17: 0, 0, 2, ...) has a first move of 0 in both leader and mirror, so every mirror-stretto entry refused and an E010-clean duetto could not publish. Now it compares the first move that CHANGES pitch (_first_move): an inversion maps a repeat to a repeat, so that change sits at the same note in both lines.

Reach measured first: 8 of 70 prizes (80 of 500 listed rows) in the duetto's grail frame 4-4_1bar_bar_2v open on a repeated pitch; no other committed frame has one.

Fixtures: hold (mirror of a repeated-note head) and must-reject (same-direction follower past the repeat); tests/duetto_devices_test.py 29 passed, lawcheck clean.

Confirming compose: duetto C seed 1001 --publish passed E010 and the attestation and reached render_flac; the render then refused on the single-pitch-wheel temperament limit (harpsichord channel 1, two bends at once; performance_render_model.md S9.3) -- a separate render issue, not #0388's. Notes unchanged by this fix, so no Bob read is owed.

Same branch, landed first: tools/mine_prelude_break.py's sys.path bootstrap removed (the 16th; import_root_test green on master).
