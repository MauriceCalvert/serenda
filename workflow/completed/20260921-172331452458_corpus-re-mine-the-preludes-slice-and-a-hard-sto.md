## 2026-09-21 (17:23) — Corpus re-mine: the preludes slice, and a hard stop on register_frame

The #0405/#0523 re-mine after the from-scratch rebuild. The prediction was that exactly two
classes of number may move -- BWV 873's key flip, and the ruled solo-string exclusion -- and
anything else is a hard stop.

RULED CHANGE AT SOURCE. Solo-string sources are refused by the SLICE DESCRIPTOR, not by a
reader: `analysis.io.selection_source` declares the exclusion and `Slice.admit_solo_string`
(default False) carries it, stated as the catalogue's own `tWork.scoring` (`Vl`, `Vc`) rather
than a list of BWV numbers. `selection.py` was 96 statements against an M008 cap of 80, so its
genre half moved to `selection_genre.py`; both are clean now and every name is re-exported.
BWV 1006 stays in on purpose -- the catalogue files it under section `lute` with no scoring, so
by the corpus's own statement it is the lute suite. The prelude slice is 96 again: the same 96
works as before the cello split.

THE PREDICTION HELD, MEASURED RATHER THAN ARGUED. The engine ran twice on the rebuilt DB -- once
at 102 with --admit-solo-string (the committed population) and once at 96 -- which decomposes
every change exactly. 102-on-new vs the committed 102: only movement 1616's six per-id files
move, and the aggregates that count it; the other 101 movements are byte-identical and
gesture_grammar.yaml does not move at all. 96-on-new vs 102-on-new: only the six cello preludes'
own files move. No residue. Worked instances: figure_recipes' maj/min columns move by exactly
(-4,-2) for the cello preludes' modes then (-1,+1) for 873's flip, in every row;
interior_cadence re-cases 873's home-relative romans I->i, bIII->III, bVII->VII and the pooled
tables move by exactly those three tokens; the phase-8 sample shift reproduces from the OLD
feature table minus the two cello rows.

Regenerated and checked the same way: preludes/{interior_cadence, sequence_spans, subject_length,
beat_verticals, prelude_journey, break_grammar}. The last two were the artefacts frozen on the
2026-08-03 stamp BECAUSE regenerating them would have put the cello preludes inside their own
keyboard comparator -- the exclusion is what unblocked them, and outside 873 and the movement ids
not one number moved across two rebuilds.

HARD STOP, and it is the return. preludes/register_frame.yaml moved apex_h_log_slope 1.019 ->
0.936 and three seam_bounds rows while its 35-movement slice population was unchanged. Those
fields are measured over the CORPUS-WIDE strict-2-voice population (312 movements, 283 after the
exclusion), not over the slice -- the artefact's own header says so -- and the #0461 roster change
moves it again. That traces to neither of the two allowed classes, and
src/planner/register_frame_load reads those numbers LIVE at compose time. The artefact was
checked out back and the re-mine stopped there. inventions/register_frame.yaml, the other four
slices, _corpus/* and every nvoice topic are left un-regenerated.

NO COMPOSED NOTE MOVED. prelude_arch is the genre whose schedule_type is `preludes`, so it reads
the two engine-read artefacts that did change. Two composes -- Bb/4 and Gm/11 -- are error-clean
(0 errors, 1 monotone_pitch_field warning each, the known baseline class) and BYTE-IDENTICAL to
the same seeds composed against HEAD's artefacts. So no ear gate is owed, as a measurement rather
than an assumption.

Also fixed at source, both L017 second authorities #0523 names: mine_register_common.strict_two_voice
built its own SQL and would have pulled six unaccompanied cello preludes into a keyboard register
frame; mine_half_bar_clock._members read raw movement ids out of break_grammar.yaml and joined them
against the live DB with no stamp check, and now checks it the way mined_slice.slice_movements does.

Measured for #0425 rather than assumed: of bach_finals.json's 405 entries, 229 resolve to a
different catalogue number and 112 are absent from the live corpus -- 341 stale, 64 still naming
their own music. And #0405's premise in data/selection/populations.yaml (catalogue_key_wrong_0405)
is now half refuted; annotated, not narrowed, because dropping a member moves every table
fig13_no_0405 feeds.
