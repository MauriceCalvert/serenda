## 2026-09-30 (14:06) — Cello open strings: more subtle, then approved -- ON for the cello

Cello open strings, lane "open-strings-subtle", under the operator's unattended /goal ("continue unattended as far as possible ... you have unlimited permissions, including to commit, merge, ff, prune"). No findings.

HIS VERDICTS, in order, on d:/downloads/serenda/OURS_cello_open_strings_Dm_1006/ (the D minor seed 1006, the published 009's notes):
1. On the 2026-09-29 render (rings 1.5 either way off an open string; the bank T60 1.0 s / 0.25 s at 2 kHz, -24 dB): "good but needs to be more subtle".
2. On this lane's render (below): "OURS_cello_open_strings_Dm_1006 approved". The cello's switch is ON on master from this commit.

THE DECISION (the supervising session's, on verdict 1): make BOTH parts more subtle without touching what he approved before -- the upward string ring's 1.5 (the Philharmonia landing's ear-approved value) stays for every stopped note and every upward crossing.
- The rings the either-way rule adds (an open string left for a LOWER string: 39 in the D minor 1006, 2 in the F minor) hold 1.25 of the gap, not 1.5: a new data value, `open_strings.ring_either_way_fill` (mix.mix_open_strings), bounded 1 < fill <= string_ring (a downward ring sounds over the line, so it never outlasts the ring under it). No instrument name in code (M011).
- The bank: level -24 -> -30 dB; T60 at a string's fundamental 1.0 -> 0.7 s, at 2 kHz 0.25 -> 0.175 s (the same quarter).
- The fill parser moved to src/mix/mix_fill.py (fraction_field, assert_fill, fill_field, out of instrument_mix.py, which mix_open_strings could not import back): one rule for every fill. instrument_mix 88 -> 77 statements.

PREDICTED (docs/Tier5_Guides/bowed_string_dynamics.md 8.4, written before the render, from dry bank-free renders simulated with the JSFX's equation) vs MEASURED:
- Rings: D minor 137 (39 down-open at 1.25, 98 at 1.5), F minor 95 (2 at 1.25). Measured: exactly that; the 39 at 1.243-1.250 of their performed gap (tick rounding), a median 64 ms into the next note (57-74) against 129 ms for the 1.5 rings.
- The halo, D minor: RMS -32.1 dB under the note (was -27.4 on this input), half-second windows median -32.2, p95 -27.6, loudest -25.97 (the final D). Measured: -32.05 / -32.24 / -27.58 / -25.97, the render equal to the simulation to -81 dB. F minor predicted and measured -33.50 / -36.1 / -28.1 / -25.79 (-79 dB). So >= 26 dB under the cello in every half second but one window each (short by 0.03 and 0.21 dB); the -6 dB buys 4.7 dB of RMS, because the shorter decay alone is louder.
- The tail: 60 dB down in 0.62 s (D minor) / 0.66 s (F minor) simulated; the 24-bit render reaches digital silence (below 1 LSB, ~115 dB under the loudest note) at 0.60 / 0.50 s (8.3's render-read F minor 0.76 s is most likely the same floor). Gone within 0.7 s.
- The .note and .mid of the render byte-identical to the one he heard (and to the published 009); Bob had nothing to read -- timbre is the operator's ear.

LANDED ON (his verdict 2): `enabled: true` in data/humanisation/mix/cello.yaml -- the cello only; the violin and every other bowed instrument stay off.
- Re-certified with the bank in the chain, all CERTIFIED: cello_solo (slopes 0.9975 0.9990 0.9974 0.9971, largest move from bank-free 0.0033), flute_cello, violin_cello, violin_solo; each certificate now keys the bank (JSFX sha + sliders 0.7 / 0.175 / 2000 / -30). All four read CURRENT on the rebased branch.
- The gate that replaced the switch-off byte-identity screen: master's cello renders now change by his ruling. The .note stays byte-identical and only the rendered sound changes: the F minor 1006 .note and .mid identical to master's (git-archive baseline in the same checkout), its .human.mid differing in exactly 2 note-offs (the G2 downward open rings) and one dynamic-curve breakpoint; the render gate passes on a cello_solo render of Fm 1006 with the switch on. (Before his approval, the switch-off screen held too: Fm 1006 .note/.mid/.human.mid/.brief/.formation byte-identical to master's, render project identical but for output and IR paths, all four certificates current.)
- Docs moved in this commit: bowed_string_dynamics.md 8.2-8.4 and 10 (the subtle values, predictions and results, his two verdicts, ON), render_mix.md (the schema's new field, the loader rule, the test matrix, the switch state), runbook 3 (the cello renders with open strings ON; another instrument on, or any cello number changed, means re-certifying), data/humanisation/mix/_readme.md, src/mix/_readme.md (+ mix_fill.py), performance_render_model.md (assert_fill's new home).
- Tests: open_strings_test.py -- must-reject fixtures for ring_either_way_fill (not a number, <= 1, <= 0, > MAX_FILL, > string_ring), 1.25 down vs 1.5 up for open and fretted strings, the performed line ringing 1.25 x gap; the two ring tests made independent of the shipped switch (open_strings_test, perf_render_phrasing_test).

REPUBLISH CANDIDATES (not republished; his call, the supervisor lists them): publish/009_Cello_prelude_D_Minor_Cello_solo and publish/009_Cello_prelude_F_Minor_Cello_solo -- both rendered with the open strings off; same notes, the sound now differs.

Delivered: d:/downloads/serenda/OURS_cello_open_strings_Dm_1006/ (8 files + README.txt in sound words, replacing the render he heard first).
Gate (rebased on master a9c8b0eb5): 26 targeted test files, 562 passed (never the full suite); lawcheck incl. M011/M006 clean, --new-only clean; M008 measured directly (mix_fill 11, mix_open_strings 38, mix_string_ring 32, instrument_mix 88 -> 77, consort_balance 45; largest function 15); validate OK. E010: both 1006 pieces 0 errors, 0 warnings. E011 does not apply: a listener named the fault, and no note moves.
