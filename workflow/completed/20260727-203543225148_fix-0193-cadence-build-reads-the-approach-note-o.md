## 2026-07-27 (20:35) — Fix #0193: cadence_build reads the approach note off the Offset axis

`analysis/interpret/cadence_build.py` loaded the note stream with `ORDER BY n.rawOffset`
while every value it stores and compares is the quantised `Offset`. `cadence_scan`
consumes that list POSITIONALLY -- `final_arrival` takes `bnotes[i-1]` as the approach
note, `interior_arrivals` breaks on `n.offset >= final_onset` -- so wherever the two axes
disagree it read the approach degree off the wrong note. `3f7fed9` had fixed exactly this
in `cells_build` / `theme_build` and landed one file short.

## Fix

`ORDER BY n.Offset, n.midiNote`, matching `line.py:44` and the `3f7fed9` treatment.
Deliberately NOT partitioned by voice (unlike cells/theme, which build per-voice
streams): `cadence_scan.bass_voice` filters to the bass itself and `_top_deg` needs every
voice sounding at a given offset. Reasoning recorded in a comment at the query.

## Reject fixture (E007)

`check_approach_note_comes_from_the_offset_axis` builds a piece whose bass notes sort in
OPPOSITE order on the two axes -- note 2 (deg2) is first by `Offset`, second by
`rawOffset`. Offset axis -> approach deg5 -> **PAC**; rawOffset axis -> approach deg2 ->
**IAC**. Verified falsifiable by temporarily restoring the old ORDER BY: the test fails
with `[(2, 'IAC', 4, 1)] != [(2, 'PAC', 5, 1)]`. Both outputs are plausible cadence types,
which is precisely what made the wrong axis silent (spec R1) -- nothing crashes, the
analysis is just quietly wrong.

Test file refactored so `_make_db` takes the note list + degree/beat-strength maps, and
`tNote` rows now carry an explicit `rawOffset` distinct from `Offset`.

## Related site (spec §6.2) -- treated, not changed

`analysis/decoration/rows.py:29` has the same `ORDER BY n.rawOffset`, but there it is
DELIBERATE: the docstring pins it to the `.note` serialisation / corpus-reader order.
Changing the axis would break that documented alignment, so this is not the same defect.
The real gap was an unstated contract -- the emitted values are on the quantised axis, the
row order is not. The module docstring now says so and names the re-sort obligation for
any positional consumer, citing #0193.

## Checks

`analysis/tests`: 118 passed, 17 skipped. `lawcheck_run.py`: clean (exit 0).
`validate.py`: 189 findings valid. No `src/` change, so no composition, no Bob/Chaz gate.

`tCadence` / `tSection` need a rebuild for this to reach stored data -- deliberately NOT
run standalone; it folds into the requantisation project's single corpus rebuild (spec
§5.6), per the batching constraint recorded there.

#0193 -> implemented, with `## Resolution`.
