## 2026-08-01 (01:18) — The movement is anchored on its notated start, not its first note

#0225 closed. The movement is now anchored on its NOTATED start -- tMovement.origin_tick, the
bar line at or before its window -- not on MIN(onset_tick), its first sounding note.

The finding asks for the two candidate anchors to be weighed on evidence. They were, and
candidate 1 wins on a point NEITHER candidate accounted for: the origin cannot be recovered
afterwards. By quantise time both facts that could distinguish a pickup from a downbeat are
already gone -- the window boundary lives only inside file_plan._windows and is discarded,
and the numerator-1 anacrusis markers are filtered out of the metre stream by plan_metre
(#0220, correctly: an anacrusis is not a metre). So MIN(onset_tick) was not a shortcut the
old code took; it was all that was left to it. Hence a stored column, decided once at load.

notated_origin reads the UNFILTERED signature stream for that same reason: an anacrusis is
not a metre but it IS a bar, and counting it as its own short bar is exactly what puts the
next bar line on the real downbeat.

The certify gate caught the change and was right to: adding a column without a field rule
turns certify_fields red, because 'every field is checked' stops being true the moment a
column is added. The rule written is stronger than NOT NULL -- origin_tick must lie at or
before the movement's first onset, since an origin AFTER the first note would mean a note
sounding before the bar it is numbered in: this defect inverted.

quantise_rebar's docstring, which the finding calls half the defect, now says bar is
MOVEMENT-relative rather than FILE-ABSOLUTE, while restating what the old warning was really
protecting -- that the origin is stored once at load and never a rebase applied by a reader.

7 pure checks. The two the finding demands each assert the notated anchor DIFFERS from the
first-onset one, so they fail against the old code by construction, and each asserts that
difference explicitly so a fixture that stopped discriminating fails loudly rather than
passing vacuously. A downbeat-opening movement is asserted unaffected. 440 corpus checks green.

Takes a rebuild to reach the data, structurally: the installed canonical.db has no such
column and quantise refuses it by name, pointing at build_canonical.cmd.
