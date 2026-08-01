## 2026-08-02 (00:52) — Fortspinnung laps shrink: #0123 implemented

#0123 IMPLEMENTED. plan._spin returned `circle + circle[1:] * (repeats - 1)`, so laps 2 and 3
of every interior leg were note-for-note repeats of lap 1 -- same degrees, same figure, same
floor. The examiner-style review this finding quotes named it: "if I removed this bar, would
the piece lose something necessary, or would it just be shorter?"

Every lap now opens one station DEEPER than the last: an eight-station wheel spun three times
gives 8, 7, 6 instead of 8, 7, 7. Stations are dropped from the FRONT, so each lap still ends
where the wheel ends -- the leg keeps its arrival and tightens only its approach, and _leg's
bend alignment is untouched.

This is the finding's own candidate 2 ("shorten later laps ... a compile-time truncation,
D005 compute-from-budget"), chosen over the other three because it needs no new generation
MECHANISM -- which is exactly what the 2026-07-19 skip note flagged as the whack-a-mole risk.
It is fragmentation, the sequence's own intensifier, and it obeys the finding's constraint:
no harmonic material is added inside a leg, some is taken away.

A wheel cannot spin more distinct laps than it has stations to give up, so _spin ASSERTS
rather than clamping -- a clamped implementation silently re-admits duplicate laps, which is
this defect.

The D006 checker the finding demands ships with the fixture it rejects: the test builds the
OLD shape, asserts that its laps 2 and 3 really are identical (so the fixture exhibits the
defect rather than assuming it), then asserts the compiler no longer produces it. Six more
checks pin the shrink profile, the kept arrival, the one-lap case, the open-circle case, the
refusal, and the floor the refusal protects.

Measured: C/seed-42 is 21 bars, down from 27 -- shorter, and that is the point. Over 18
pieces (six keys, three seeds) hard faults 94 -> 90, no follow-on fault.
fortspinnung_selfsize_test's emergent-length assertion moved 27 -> 21, which its own comment
already called incidental.

Ear-gated: it changes every fortspinnung piece's length.
