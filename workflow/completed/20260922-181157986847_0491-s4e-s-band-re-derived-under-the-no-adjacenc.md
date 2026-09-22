## 2026-09-22 (18:11) — #0491: S4e's band re-derived under the no-adjacency law -- and it still refuses the piece

The operator's 2026-09-22 ruling on #0491 implemented as written, in `serenda-wt\f0491band`
(`s/f0491band`), UNCOMMITTED. The population was corrected, the number is whatever the corpus
yielded, no band was tuned and no test was edited. It does NOT close the finding.

THE INSTRUMENT. `tools/mine_cello_prelude_strands.py` gained `stat_slots_no_adjacency`, emitted as
`harmony_stated.figure_slots_no_adjacency` beside `harmony_stated.figure_slots`, which is left
exactly as it was so S22.5's pooled scalars in `surface.yaml` do not move. It runs the same per-slot
histogram over only those figure windows in which no ONSET GROUP sounds a pitch the group before it
sounded -- the deal's own law, read on Bach, inside the window only.

A HARD STOP FIRST, AND IT WAS NOT A DEFECT. The strands mine refused to run: `implied_harmony.yaml`
carried the 2026-09-17 corpus stamp and `corpus/canonical.db` is the 2026-09-21 rebuild. The
2026-09-21 slice re-mine deliberately left `data/mined/cello_preludes/` alone, so the whole
directory is stale. Predicted the rebuild content-neutral for this slice (same roster, ids
368/375/382/389/396/403 + 770 verified live, all Tier-1 passes at 2.0.0), re-ran M2 and CONFIRMED it:
`implied_harmony.yaml` moved 4 lines, all of them the stamp. `strands.yaml` likewise -- 154 lines
added, 2 removed, and the 2 are the stamp. Not one chord or slot moved.

THE MEASUREMENT. Windows the law removes: BWV 1008 0 of 187, BWV 1009 2 of 254, BWV 1007 8 of 84,
BWV 1010 5 of 181, BWV 1012 44 of 208, BWV 1011 intro 18 of 52. Nearly free in the two-model family,
expensive only in the parts whose figures restate a pitch inside the window.

THE BAND. BWV 1007 slot 1, the only slot that ever failed: 69/79 = 0.8734 floor 0.7802 -> 63/71 =
0.8873 floor 0.7908. The eight notes it dropped there were SIX chord tones and two non-chord tones,
BELOW the slot's own rate, so the share went UP and the floor with it -- the worst of the three
arithmetics a prior read enumerated, and what the corpus said. The generator reads the new table and
rises 0.769 -> 0.783. `check_a_slot_states_the_chord_as_often_as_the_model_does[1007-C]` FAILS by
0.007 where it failed by 0.011. Kept exactly as derived.

THE SURPRISE, which ends the attempt. `check_the_strands_sit_on_the_slots_the_model_gives_them[1007-C]`
went green -> red: slot 0, the bass sounds it 0.445 against the model's 0.579 and a floor of 0.465.
The prediction was that it would track the row. It did not. Diagnosis, not another attempt: the gate
and the draw disagree about what `bass_share` MEANS. `_strand_slots` draws ONE slot weighted by the
eight shares, which sum to 1.368 -- the bass sounds 1.368 slots per window -- so slot 0 can only
realise 0.579/1.368 = 0.423 of single-strike windows however the marginal is measured. Master's own
row gives 0.524/1.381 = 0.379 against a floor of 0.416. The gap pre-dates this work; the wider band
hid it. An OLDER mis-specification exposed, not one created.

THE SCOPE JUDGEMENT, stated so it can be reversed. The whole row was promoted, `bass_share` and
`top_share` included. The ruling names a POPULATION, not a column; `_strand_slots` obeys the same
law; and no half-measure is structurally available, because `notes` sets the Wilson width of the
STRAND gate as well as the chord-statement gate and the model contract allows one `row_source` per
row list. Half a row would be a two-population chimera whose `notes` misstates the precision of the
columns it widens.

NOT RE-DERIVED, named so it is not assumed: `strikes_bass`/`strikes_top` and
`forced_share`/`two_seats_lower_share` are still measured over every figure window. The same
argument reaches them; the ruling does not.

CONSEQUENCE TO DECIDE. `strands.yaml` now carries the 09-21 stamp while `census.yaml` and
`voices.yaml` carry 09-17, so `tools/mine_cello_prelude_surface.py` refuses to reduce them
(`_check_inputs`). `surface.yaml` itself is unchanged and nothing composed reads a stamp. Completing
the slice re-mine is the #0405/#0523 work item, not this one, so it was left.

Gates: `tests/solo_line_weave_test.py` 4 failed / 8 passed in 149.13s against master's 3 / 9 in
149.80s; `tests/analysis/cello_prelude_model_test.py` 15 passed (the promotion's own falsifier);
lawcheck on the edited module exit 0. Docs repaired in the same change:
`cello_prelude_rules_layer.md` (the bullet still claimed the law was unmerged on a branch that no
longer exists), `cello_prelude.md` S21.2, `todo.md`'s red register, and #0491 itself.
