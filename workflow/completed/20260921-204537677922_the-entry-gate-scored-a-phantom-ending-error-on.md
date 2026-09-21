## 2026-09-21 (20:45) — The entry gate scored a phantom ENDING error on every two-bar fragment, and it outranked every real term

REGRESSION, from today's #0399 commit 831ff261 -- not from W7. Two earlier sessions dismissed
`formal_planner_test.check_irreducible_stretto_parallel_redelays_or_surfaces` as a stale premise
invalidated by W7's relaxation of `_follower_onsets_aligned`. That was wrong twice over: the test's
fixture is a LEGACY SCALAR pair with an empty `stretto_offsets`, so it never reaches the DCP
certifier at all and W7 cannot touch it.

THE ROOT. `_search_anchor_grid` (planner.entry_planner_build) is a FRAGMENT gate: it calls
`check_piece` on a two-bar entry plus its seam context. `check_final_sonority` reads the LATEST
onset of whatever notes it is handed, so on that fragment it judged the entry's arbitrary stopping
point as if it were the piece's close -- and #0399 made it an ERROR, the FIRST term of the grid's
ranking key `(errors, inverted, warnings, crossing, muddy, reused)`. Measured on the #0050 fixture:

  delay 7/8 (canonical)  0 errors, 8 parallel_perfect warnings
  delay 3/4, 1, 1/2, 1/4  1 error (final_sonority), 0 warnings

So the paralleling canonical delay beat every parallel-free re-delay on term one. `parallel_perfect`
is a WARNING since 2026-08-28, so it never reached a piece's error count -- which is why nothing
caught it.

#0399 KNEW about fragment gates and enumerated them BY HAND ("deliberately NOT in
TWO_VOICE_HARD_ERROR_KINDS ... the fragment gates filter by kind"). That reasoning holds only for a
gate filtering by an ALLOW-list (certify, certify_slice, subject_dcp_statement_gate, weave_gate --
all verified). The entry realisation gate is the one DENY-list fragment gate in the tree, and the
hand-kept list missed it.

THE FIX. `common.constants_piece.PIECE_ENDING_SCOPED_KINDS` -- the one EXECUTABLE home for "this
verdict is about the close, so only a whole-piece gate owns it" -- read by the entry gate beside its
existing voice_crossing drop. Nothing infers "is this a fragment" from the notes; the gate knows what
it is holding. The alignment gate is untouched: no part of W7 is undone.

PREDICTED, then measured. Predicted: canonical 7/8 no longer early-returns, 3/4 scores all-zero and
wins; the test goes green; on REAL pieces the delay dimension is pinned to ONE certified offset by
W2's exhibition ledger (`entry_planner_spans._owed_delays`), so the re-delay cannot happen there and
only the register grid can move -- warnings down or equal, errors and parallels unchanged.
Confirmed exactly.

CENSUS, invention + duetto + sinfonia, C, seeds 1000-1011 (36 pieces), before and after:

  error-clean        34 -> 34   (invention 10/12, duetto 12/12, sinfonia 12/12)
  parallel_perfect   11 -> 11 pieces, 19 -> 19 faults -- identical piece by piece
  notes changed      7 of 36 pieces
  warnings           11 REMOVED, 0 added: invention_C_1004 -4 (two exposed_second, two
                     exposed_second_over_sustain, bar 12), invention_C_1006 -4 +0 (bars 20, 31) and
                     one chord_not_stated moved, duetto_C_1000 -1, duetto_C_1002 -1.

The parallel count not moving on real pieces is the mechanism, not a miss: the ledger owes each entry
exactly one certified offset, so the grid's delay axis is a singleton there and the phantom error was
only ever corrupting the register axis. The re-delay it broke is reachable on the legacy-scalar path,
which is what the test exercises.

CERTIFIED OFFSET SET UNMOVED. `tools/probe_stretto_gate.py data/counterpoint/subjects/4-4_2bar_bar_2v
--limit 60` is byte-identical before and after. The committed library was neither re-swept nor
promoted.

BOB, blind on invention_C_1004 (error-clean, the biggest mover): NOT FIT, root named as *"the subject
is placed, never developed: it returns at its original pitch, in its original voice, unaltered, at
bars 1, 3, 9, 25 and 29 ... with only two transpositions in the whole piece"*, with bar 25 note-for-
note identical to bar 9 and bar 28 to bar 6. That is #0496 (blocked on #0500) and #0415, not this
change: he named no fault in the entry seating, which is the only thing this moves on a real piece.
Fault-scoped refusal, so it does not end this change.

GATES. formal_planner_test 33 passed; the derived set (16 modules off every changed file) 190 passed;
lawcheck exit 0 on the four explicit .py paths; validate 489 findings valid. entry_planner_build
stays at 75 statements (M008 cap 80), constants_piece 42.

DOC DRIFT. `piece_checker_final`'s docstring, `src/checker/_readme.md` and #0399's own Resolution all
stated the hand-kept enumeration; all three now state the allow-list / deny-list rule and name the
constant. #0399's "what it costs us: nothing today" sweep is corrected too -- it counted the fault at
the PIECE level, where it was 0, while the damage was inside the entry gate's candidate ranking.
