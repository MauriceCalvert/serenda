## 2026-09-21 (23:25) — 0491 repair built: the legality leaves the member draw, and the gate does not move

Built the candidate repair #0491 named, on `s/f0491-repeat` rebased onto master `ed4a6c5d`.
VERDICT: the repair is right on principle, it does what it claims, and it does NOT recover the
`[1007-C]` gate -- it moves it the wrong way. The proposed root cause is therefore REFUTED by its
own fix. Stopped there rather than chasing it.

THE REPAIR. `solo_line_weave_deal._filler` struck the previous slot's seat out of `offers` BEFORE
drawing the chord function, so every member whose only interior seat was that one vanished from
`live` and its mined count was shared out among the survivors -- a legality silently deducting from
the chord-tone marginal S4e pins to Bach. Now `offers` is every interior seat stating a member, the
member is drawn at the mine's own count, the seat is taken clear of `before`, and only a member with
no seat the law leaves falls through to the new `_boxed`, which redraws over the members that still
have one. `_seat` factors the lower/upper split both paths share.

THE OWED MEASUREMENT: how often the fall-through fires. Instrumented `_filler`/`_boxed` through
compose.py over three pieces, 1135 filler draws, then reverted. Pooled 107/1135 = 0.0943, and it is
confined to narrow windows exactly as the design predicted: 0.2674 at two interior seats or fewer,
0.0994 at three to six, 0.0346 at seven to nine, and **0 of 199 from ten interior seats up**. The
standing deduction is gone; what remains is the window's geometry.

THE GATE DID NOT MOVE. `solo_line_weave_test.py` is still 3 failed / 9 passed.
`states_the_chord[1007-C]` slot 1: master GREEN, 0.776 before the repair, **0.769 after**, floor
0.780. `states_the_chord[1009-F]` slot 0: master 0.784, 0.791 before, **0.786 after**, floor 0.848.
That `[1009-F]` returns to master's own share to three decimals is the check that the repair really
does restore the unconditioned marginal -- and `[1007-C]` going further out says the deduction was
real but was not that gate's cause. It was FLATTERING slot 1: the member deleted at a taken seat was
disproportionately a non-chord tone there, so removing the deduction removed an accidental credit.

WHAT IS LEFT, NOT INVESTIGATED. Two other things in this branch move slot 1's share and neither is
`_filler`: `_strand_slots`' own no-adjacency rule, which relocates the bass and top and so changes
which slots are fillers at all, and `solo_line_top._floor`, which rebuilds the seat ladder. Slot 1 is
the slot immediately after the pinned bass, so it is exactly the slot a bass-adjacency rule
displaces. That is the next measurement and it is a design session's.

KEPT rather than reverted, deliberately: a legality must not deduct from a measured marginal whatever
the arithmetic happens to be, and reverting to a construction known to be wrong because its number
sat nearer the band is tuning to the gate. One revert undoes it if the operator disagrees. No band
was widened and no test was edited. `solo_line_line_test.py`'s 11 failures left exactly as they are.

The music is unaffected by the repair: 0.0203 repeat links per note (0.0194 before, master 0.1657,
Bach 0.0110), longest run 2, zero onsets inside a run of three or more, and all three seeds compose
0 errors 0 warnings.

Gates: lawcheck exit 0 over 15 existing .py paths (list filtered to paths that still exist);
validate.py exit 0; M008 direct -- solo_line_weave_deal.py 60 of 80, piece_checker_repeat_runs.py 48
of 80, every function under 30; targeted tests 20 passed.
