## 2026-09-20 (13:16) — Audition GATED: Bob says the woven surface is not fit -- no figuration

Composed cello_prelude in C, seeds 1000-1002. 1001 (88 bars, 1009 model) and 1002 (42 bars, 1007 model)
are error- AND warning-clean, so E010 passes and the Bob checkpoint ran on 1002. NOT RENDERED FOR THE EAR:
Bob says NOT FIT, and CLAUDE.md's pipeline forbids auditioning what Bob rejects.

BOB, BLIND: "There is no figuration. The piece has a bar-by-bar chord plan and a register arch, and then
fills each bar with sixteen unordered notes, roughly one in seven of them a repeat of the note before
it... it is texture without a surface." Every number confirmed against the file: 102 immediate repeats of
659 notes (0.155); 36 of 42 bars carry one; bar 13 spans 3 semitones over 16 notes and bar 30 spans 4;
median 5 pitch classes a bar against a triad's 3; bar 11 puts C natural, C# and A#2 in one bar.

ROOT CAUSE, and S21.5 understated it. `filler_seats` asked "given the member, is the pitch forced?" --
yes, 0.883. It never asked whether the MEMBER SEQUENCE across slots is correlated, and the generator draws
each slot independently. Adjacent slots drawing the same member take the same forced seat = a repeated
note; distant members = a zigzag. Bach's bar 1 rolls (G2 D3 B3 A3 B3 D3 B3 D3); ours scatters (E3 D3 E3 G2
E3 C2 C2 C3 C2 E3 G2 C2 E2 E2 E3 E3). The forcing picks the pitch; the ORDER of members IS the figure and
nothing models it.

Two of Bob's faults are not S4e's and are recorded so: the final chord C2+E3+C4 is 1007's own G2+B3+G4
transposed, written sustained where Bach rolls it (S6a, a realisation matter); the register fusion of bars
1-5 and 16-19 is the bass anchor and the roof in one octave (S3d/S3i).

WHAT THE THREE ATTEMPTS SETTLE (cello_prelude.md S21.9). Strands as TARGETS (S19): infeasible, four
follow-on faults, 1009 refused 111/200. Strands as a note-level VOICE assignment (S20): refuted by a fair
null. Strands PLACED with harmony filling the rest (S21): always draws, harmony right, figurally empty.
All three point one way -- keep the CELL as the generator, because it carries the figuration, and make the
strands WEIGHTS on it rather than targets it must hit or slots it must yield. The cell chain's state
carries the window's realised highest seat; its transition is weighted by window_motion; the roof becomes
an OUTPUT steered toward, never a pitch struck. Nothing can fail and nothing is placed.

Branch s/cello-soprano UNCOMMITTED. lawcheck clean, validate 456, 116 passed / 2 failed.
