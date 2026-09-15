## 2026-09-16 (01:10) — Prelude break plan A1: the prelude-provenance pool, the companion drawn at source, the realised-cell trace labels

Step 2 (A1) of docs/Tier3_Design/prelude_break_plan.md.

POOL. data/grammars/device_schedule/motion_preludes_cells.yaml is now PROMOTED from the preludes
slice's own mined vocabulary (tools/corpus/build_prelude_cells.py --slice preludes: 46 rows -> 39
prelude-suitable -> 37 figures, every source a prelude; 15-17 candidates per common metre, 6 at 3/8;
currencies 19x16th, 12x8th, 6 other; four half-bar cells 846/847/921/922) with a meta.population line
and tests/prelude_cell_pool_test.py. The corpus-wide pool of 2026-08-19 is retired beside it as
corpus_wide_cells.yaml (read by no genre). SURPRISE on the way: re-mining the slice through
mine_slice_cells (the corpus-wide tool's reader) gives 21 rows / 8 figures -- it admits a soprano-only
cell -- while the phase-12 pipeline's committed vocabulary (regenerated at #0311, same corpus stamp)
carries 46; the promoted artefact is the deliverable data/mined/_readme.md names, so the builder
promotes it and no longer touches the DB. tests/metre_seed_test.py re-pinned to the promoted pool's
attested metres.

COMPANION AT SOURCE. device_schedule_seat.companion_admits: the second cell is drawn only among cells
distinct from the head, AT the piece's currency, seatable -- the silent off-currency drop is gone (an
empty draw refuses, naming the gate). TRACE: device_schedule_figure_schedule.cell_figure_label reads
the REALISED cell (F.subject / F.subject/2 / F.subject*2 / F.companion) against the piece's head; the
plan tree carries the head, so a companion bar can no longer be labelled F.subject.

CONFIRMING COMPOSE (prelude seeds 1-5, twice). First run: all five at 0 errors, heads BWV 855, 884,
887, 938, 938; but companion bars on two seeds only (4-5 bars) and head-contour share 0.62-0.86 -- the
spine's forced key seams split the 15-bar ground into sub-blocks and plan_ground_figure_slots
restarted on the head in each (the seam-baseline drift B6 names). Fixed at source:
device_schedule_seat.merged_grounds schedules the figure runs over the MERGED same-device ground (a key
seam is not a figure seam; a climax/liquidation panel still breaks it). Second run: companion bars
7/3/6/6/5 on all five, every one labelled F.companion; head-contour share 0.50/0.71/0.52/0.47/0.65;
0 errors. The design's "below 50 %" was optimistic for 3-7 companion bars: 2 of 5 reach it.

Not auditioned. Next: the event plan (A2 migration, A3 swell as a drawn event, A5) on one draw from
break_grammar.yaml, then B2.
