## 2026-09-21 (23:07) — 0491 gated: the repeat law works and the S4e gate refuses its construction

Gated the salvaged WIP of `9ac6f45f` (the solo-line repeat law) for the first time, rebased onto
master `c4b86fd5`. Verdict: **the LAW is correct and the CHECKER half is finished; the GENERATOR
half is the naive fix #0491 itself ruled out, and the S4e gate caught it exactly there.** Not
merged, and it must not be until the design question is answered.

GATES. lawcheck exit 0 over 15 explicit .py paths; validate.py exit 0, 489 findings valid; M008
measured directly with lawcheck's own tokenizer -- `piece_checker_repeat_runs.py` **48** statements
against the cap of 80, `solo_line_weave_deal.py` 51, every function under 30, so no fifth violation
joins master's four. `tests/piece_checker_repeat_runs_test.py` + `voice_capability_test.py`: 20
passed. Falsifiability proven rather than assumed -- neutering `check_repeat_runs` fails exactly the
4 MUST-REJECT fixtures and leaves the 8 MUST-NOT-REJECT green.

THE MUSIC. Three composed pieces (2366 notes), read with the branch's own probe: repeat links per
note **0.1657 -> 0.0194** against Bach's family at 0.0110; longest run **14 -> 2**; onsets inside a
run of three or more **650/6709 -> 0/2366**; stopped three-runs 106 of 136 -> 0. That is the fault
blind Bob refused an error-clean prelude on ("one note in six is an immediate repeat", "seventeen
percent of this piece is in that condition") reduced to roughly one note in fifty. Seeds 1002 and
1006 compose 0 errors 0 warnings; seed 1013 composes 0 errors and one real `unseated_repeat`
warning, so the WARNING tier is falsifiable on production output and not only in fixtures.

THE COST, measured against a same-worktree baseline. `tests/solo_line_weave_test.py` is 2 failed /
6 passed on master and 3 failed / 9 passed on the branch. The two `[1009-F]` failures are NOT the
branch's -- one of them even moves 0.007 towards its band. The new one is
`check_a_slot_states_the_chord_as_often_as_the_model_does[1007-C]`, 0.776 against the model's floor
of 0.780, short by 0.0039 on a band read off 79 of Bach's own notes. Root cause:
`solo_line_weave_deal._filler` strikes the previous slot's seat out of the live set BEFORE drawing
the chord function, so a member whose only interior seat is that seat drops out entirely and the
draw falls through to the non-chord tones. The no-adjacency legality is being paid for out of the
chord-tone marginal, which is the quantity S4e pins to Bach. Candidate repair recorded in #0491 and
NOT built: draw the member unconditioned first, then choose a seat for it clear of the one before.
No band was widened; the finding names that as the knob the method forbids.

#0492 CLOSED `superseded` and archived. Its bands are right and nothing moved, but its SCOPE was
mis-stated: `draw_line` and `solo_line_cell_chain` have exactly one caller in the repository, which
is `tests/solo_line_line_test.py` itself, and `solo_line.py` composes with `draw_weave`. Every other
mention of `solo_line_line` in production code is a docstring. So the 11 red checks gate a library
and no composed note is affected. Confirmed unmoved on this branch at 11 failed / 54 passed despite
the branch changing `draw_top`. Two things it never recorded, now written into it: 18 of its 27
`[1009-F]` cases are STILL green over a population of zero, and the LIVE path's own gate
(`solo_line_weave_test.py`) is red on master, which the dead path's noise was hiding.

Doc drift cleared in the same commit: laws.md D012's tier lists (which also omitted `final_sonority`),
`solo_line.py`'s own docstring and `composition_model/_readme.md` (both still called the superseded
cell path "the LINE"), cello_prelude.md S21.8's "nothing models it", and the rules layer's build list.

NO finding was created. Outstanding and reported to the caller: the [1007-C] band, the unbuilt
candidate repair, and the 18 zero-population greens.
