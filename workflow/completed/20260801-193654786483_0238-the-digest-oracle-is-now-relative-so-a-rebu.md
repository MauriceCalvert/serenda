## 2026-08-01 (19:36) — 0238 -- the digest oracle is now relative, so a rebuild cannot invalidate it

Four of the five failures were ONE fact: BWV 855's fugue reports bars 2..43 with
its first onset at offset 0.75, one 3/4 bar in. The span is still the
hand-measured 42, the doubling runs are still 19 and 38 bars into the music, the
episodes still recall 20 bars apart. Only the origin moved -- and that leading
empty bar is a MIDI count-in, i.e. #0242. The checks were reporting a corpus
defect in the least useful possible form.

Every bar oracle is now an offset from the movement's own first bar, read from
the data. The surface gap is asserted to END on the stranded onset rather than to
sit at one absolute offset. Re-pinning to today's numbers was refused: it buys
one build, and this file has gone red at two consecutive rebuilds for the same
reason.

The falsifiable consequence: fixing #0242 will shift these bars back to 1..42 and
this file must stay green untouched. If it needs an edit then, the assertions
were absolute again.

The fifth failure was unrelated -- a reject fixture matching "no notes" when
#0225 moved the grid ahead of the note load, so an absent movement now trips the
missing-ppq refusal first. Both are loud; the test was asserting which one fires.
It matches the movement id now.

Mutated all three relative assertions and confirmed each goes red before
reverting.
