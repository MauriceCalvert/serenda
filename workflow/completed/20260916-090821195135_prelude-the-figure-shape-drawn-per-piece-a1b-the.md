## 2026-09-16 (09:08) — Prelude: the figure SHAPE drawn per piece (A1b) -- the operator heard five alternation figures; the pool was balanced, the ordering was not

Operator audition of preludes2 (A1 + A2-A5 + B2 state): "they are still all cut from the same cloth,
alternating notes", quoting a bariolage bar (a moving note against a re-struck upper note).

MEASURED before any change: the promoted pool is balanced by shape -- arpeggio 12 / alternation 11 /
scale 11 / mixed 3 of 37 (a documented classifier over signed diatonic intervals) -- yet the five heads
were 855 (a neighbour wobble), 884, 887, 938, 938 (four alternations). The seat gate refused NOTHING on
the five real grids (instrumented draw). A forty-seed simulation of the real ordering (shuffle ->
variety-first -> currency-first, no seat) gives alternation 20 % in 4/4 but 45-65 % in 3/4, 6/8 and 3/8:
every alternation cell is "interesting" (a leap on every other note) and most are sixteenth-currency,
so with a sixteenth currency drawn on three seeds in four they lead the queue. The shape was a musical
decision the piece never made (D018) -- it fell out of a ranking.

BUILT: composition_model/device_schedule_shape.py -- cell_shape (alternation / scale / arpeggio / mixed,
measurement bins), feasible_shapes (the pool's admissible counts at the drawn currency: divides the bar,
interesting, seats), piece_shape (drawn at those counts on its own salt 0x5A4E), the currency pattern of
finding 0330 applied to shape; draw_cell gains a generic `prefer` predicate ranked as the most
significant key (above currency; a preference, never a filter) and the seat passes the drawn shape; the
trace gains a FIGURE node (shape, currency, cell). Tests: tests/device_schedule_shape_test.py.

CONFIRMING COMPOSE seeds 1-5 (0 errors): scale (855) / scale (-4,1,1,1,-4) / alternation (884) /
arpeggio (846) / scale (1,1,-2,1,2,2,-1,-1) -- three classes, alternation on one seed instead of four.
Prediction [>= 3 classes, alternation <= 2] HELD. Re-delivered to d:\downloads\serenda\preludes2 (the
judged set replaced; the .brief/.trace identify the state). Not auditioned by me; Bob not re-run on this
set (his five reads of the previous state are in the A2-A5 and B2 log entries).
