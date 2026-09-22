## 2026-09-23 (00:23) — #0508 half one rebuilt, error-clean, refused by blind Bob 3/3 and reverted

Half one of the 2026-09-21 ruling ("the note that sounds long takes the consonance") REBUILT from
the ruling on `s/f0508-snap`, with the orchestrator's 2026-09-22 rulings (A) (never mint a
`literal_repeat`) and (B) (consonance with the bass that sounds). Preserved at `f7632c344`,
REVERTED by the next commit.

Built: `realizer/spun_long_note` (a window pass: a note longer than its statement's shortest value
snaps to the nearest chord tone consonant with the bass under it -- the planned root, since the
spun path has no pedal slot -- declining any target the checker's own `find_loops(hard=True)`
reads as a new loop) and the weave's `held` guard. Prediction held exactly: 14 of 20 seeds
bit-identical, the 6 mixed-head seeds moved, every named bar as written, (A) firing at 1018 b23.
`prelude --affect klage` 1001-1020: 18/20 error-clean before and after (1007, 1015, same errors);
202 of 6599 notes moved (3.06%); chord_not_stated +12/-2.

Blind Bob on 1001, 1018, 1020: NO x3, each naming a fault the build creates -- re-struck goal notes
and "one pitch dropped an octave" (1001), the snapped D6 a major 9th over the moving bass's C3
(1018 b23), held notes on the bass's own pitch as bare octaves (1020 b13, b15-17). Diagnosis in
#0508: the second voice is seated after the figure, so "the bass that sounds" does not exist when
the figure snaps, and a per-note snap of an octave or stepwise cell cannot make a line.

Half-two residue measured read-only from canonical.db: Bach's second prelude figure is neither one
block (0/17 at floor 4) nor bar-by-bar alternation (3/17); it comes in several short clumps, 0.68
(floor 4) and 0.42 (floor 8) of a random order's run count.

Doc drift corrected: `device_schedule_seat.companion_admits` no longer cites the non-existent
`sequence_cell`; `spun_cell` stated the strong-beat snap floor as an eighth (it is
PIECE_VERTICAL_MIN_DURATION, 1/16 since 2026-08-19); #0508's retro experiment is refuted by
`cell_currency`'s first-encountered modal tie; #0508's "admitted" meant "excluded". CORRECTION to
the 2026-09-22 22:33 entry "the ruled period widening is BUILT and REVERTED": its sentence "every
verb in derived_companions preserves the head's duration sequence" is false (`retro` reverses the
durations, `sub+`/`sub-` append a note and halve the last); the zero it measured is `is_tiling`'s
length arithmetic (equal lengths are never a tiling; n + 1 is never a multiple of n). todo.md: the
46 -> 21 vocabulary fall is `b5c6baace` (46 -> 22) then `924f55268` (22 -> 21), and re-promotion
needs no DB.
