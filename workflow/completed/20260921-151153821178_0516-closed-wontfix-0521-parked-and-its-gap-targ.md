## 2026-09-21 (15:11) — 0516 closed wontfix; 0521 parked -- and its gap target does not rank the two candidates

Two findings worked in `s/f0516-apex`, both re-measured against the tree before anything was
written. No behaviour changed: the only `src/` edit is a docstring.

**#0516 CLOSED `wontfix`.** Its own "settled 2026-09-21" section said both its suspicions were
wrong; every claim was re-checked and each one holds. `register_frame_draw._feasibility_violations`
DOES bound the drawn apex -- `frame.apex.midi_by_voice[voice] > compass[voice][1]` -- and the
harpsichord's right hand is `range: [53, 89]` / `tessitura_high: 84`, so the three numbers are
`53 + round(0.8 * 31) = 78`, `84` and the drawn `85`, with 85 inside the compass ceiling 89. The
naming correction the finding claimed as done is in the tree. The six rows reproduce: invention
C/1002 mechanical traces `apex v0=85` and three `apex_supremacy v0 bar {3,9,34}: seat 72 sounds
[79,86]` at 0 checker errors -- a 1-semitone breach of a mined statistic, already priced by the
node cost, unable to seat lower without dropping a whole octave. Not a musical fault. Its one live
residue -- is a mined apex a hard CEILING or a TARGET once the ledger rows are promoted -- was
never this finding's; it is S7's, and it now sits in S7's own contract in
`register_authority_specs.md` S8 with the measured residue attached, so the close does not lose it.

**#0521 PARKED, `assignee: operator`.** The non-ear half is done and the measurement was RE-RUN
rather than trusted -- which was the right call, because the finding's round number was too kind.
Same sweep (C, G, Am, Dm x 1000-1002), n=11 (`Am/1001` refuses in the episode renderer on a bar-12
voice crossing, #0472's class, pre-existing, nothing to do with the register). Every median lands
on the finding's own row to 0.1:

| | p10 | p50 | p90 | spread |
|---|---|---|---|---|
| Bach, 15 inventions | 10.8 | 18.0 | 25.1 | 13.9 |
| this branch (= master) | 10.3 | 17.5 | 23.3 | 12.5 |
| master's signed error | -0.5 | -0.5 | **-1.8** | **-1.4** |
| #0520 one-rung's signed error | +2.2 | +1.8 | **+1.1** | **-0.3** |

"Within a semitone at every quantile" is NOT what the numbers say. Master is inside half a
semitone at p10 and p50 and **1.8 NARROW at p90** -- and on the two statistics it misses by most,
p90 and the within-piece spread, **#0520's plan-seated build is the CLOSER of the two**. Master
wins on total absolute error (2.8 vs 5.1 semitones) and loses on the swing. So the falsifiable
target is real and it does NOT rank the two candidates; they sit 1-2 semitones apart in opposite
directions on a statistic neither was written to hit. Building the event chain to close that is
"chasing statistics, not nice music", and a session cannot rule itself out of that trap. Hence the
park, for a DIRECTION ruling: is a plan-governed entry seat still wanted on the imitative path?
The ear question named in the finding, B alone, is `invention C/1000` seated from the plan --
*does the register sound planned?* If not, the event chain buys nothing, S4's plan-governed seat is
dropped there, and #0521 closes `wontfix`.

**Doc drift cleared in the same commit.** Three places still asserted the consolation #0521
refutes -- "the steadiness the ear asks for comes from the SEAT obeying the plan (S4)" --
`register_script_solve`'s docstring, `register_authority.md` S7 item 8 and
`register_authority_specs.md` S4.4; all now say there is no steadiness to deliver. The
"within a semitone at every quantile" rounding was corrected in all four places that carried it
(those two docs, `algorithmic_fingerprints.md` W5, and the probe's own docstring). #0516's three
live citations -- as a W5 blocker, as an S4 blocker, and as an open apex question in S4.4 -- now
record it settled. The `gap_q` grammar entry in S9.1 now says the loader permits it and
`RegisterMovement` carries no such field, so nobody reads it as live.

**One defect fixed in passing** (fix, not file): `tools/probe_hand_gap.py`'s documented usage was
unrunnable -- it needs a label argument it never documented, and it globs `output/<prefix>_*` one
piece per directory while the repro told you to compose everything into one folder. Usage line
corrected, and a missing label now throws a message naming the fix instead of an `IndexError`
(verified by running it).

Gates: 38 targeted tests green, lawcheck clean, validate 489 findings valid. One confirming
compose, predicted byte-inert and read: C/1002, 38 bars / 584 notes / 0 errors / 4 warnings, same
apex and the same three rows.
