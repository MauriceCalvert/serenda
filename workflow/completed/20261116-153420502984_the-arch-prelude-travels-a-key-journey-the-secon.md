## 2026-11-16 (15:34) — The arch prelude travels a key journey; the second voice hears the sounding figure

The arch prelude travels a key journey; the second voice hears the sounding figure. s/prelude-arch-harmony, uncommitted.
Design and measurements: docs/Tier3_Design/harmonic_journey_spine.md S9.

His ear: published 011_Prelude_arch_C_Major_Harpsichord "rather childish". Root: prelude_arch never took the
2026-08-14 journey ruling -- one key, a fixed diatonic degree list, plain triads (727 notes, 0 accidentals);
92 of 95 mined Bach preludes change key area, median 6.

Built (composition_model/phase_bank_journey.py, prelude_arch.py): the prelude's mined journey (plan_journey,
mode alphabet) laid on the SPIN's turns, HEAD and both pedals at home; each arrival opens on its own tonic after its
own planned applied dominant (the grid's `secondaries`; the prelude's `pivot_seams` was tried first and voiced only
fifth-up seams, so C -> A minor sounded no G#); each chord its drawn quality (`quality_context`).
Confirms, 0 ERRORs: C/1002 8 accidentals, C/1000 53, Am/1001 71, Dm/1003 74 (was 0); sevenths in 11-21 half-bars.

Bob's BLOCKER on Dm/1003 b4 (bass C3 under V/v) root-caused by measuring the peer solve: the second voice read the
figure as written (G4 Bb4) while it sounds G#4 B4 -- a slot's raise is applied after the lines are planned. Fixed
in the shared realizer: SpunOnset's fig_midi and rub_pcs read `spun_vertical.sounding_figure`. Recomposed: arch
Dm/1003 2 of 513 notes moved (bar 4 now E2-F2-E2), arch C/1002 unchanged, prelude Dm/1003 and C/1000 0 ERRORs
(their movement not measured). Bob released Dm/1003 (FLAWs: hollow close, top note doubling the bass, a wandering
middle). Renders of arch Dm/1003 and C/1002 in d:\downloads\serenda\prelude_arch_journey\.

Left, the cause of what remains "naive" (Bob, both pieces): the figure is re-seated as a block on every chord, two
chords a bar like clockwork, static pedals, a bare close -- the figure and realizer layers. Seeds whose mined journey
draws one area twice (C/1002, Am/1001) visit one key only.
Tests: 502 spun-family tests and 23 arch tests pass, new phase_bank_journey_test and spun_sounding_figure_test;
lawcheck clean. Full suite not run.
