## 2026-08-19 (23:29) — D3 exchange: dovetail the figuration + lower the dissonance weight floor to 1/16

D3 workstream (branch s/episode-clash, UNCOMMITTED). Follow-up to the flowing-exchange landing:
the operator's ear caught a few dissonances the checker did not flag. Design in
counterpoint_solver_legal_set.md S16.3.

DIAGNOSIS. check_piece's dissonance tier is (a) STRONG-BEAT only and (b) exempts any vertical whose
shorter note is below PIECE_VERTICAL_MIN_DURATION (figuration). S16 figured BOTH voices
independently, so their passing 16ths collided on weak beats (bar 23 B3/C4 m2, etc.) and on
figuration-exempt strong beats -- a two-voice clash the single-voice-figuration exemption was never
meant to permit (same blind-spot family as #0313). The baseline joint-solve avoids it by pricing
weak-beat dissonance while solving; the diminution had no such steering.

TWO FIXES (operator-directed).
1. DOVETAIL (counterpoint.diminish.dovetail_candidates + support_line): one voice CARRIES a running
   diminution while the other SUPPORTS its structural line, held -- so the two never both attack a
   16th at once; every passing tone sounds over a held note. Carrier role alternates across the
   candidate set. render_certified_exchange builds the pairs; rank_seated now takes pairs.
2. WEIGHT FLOOR 1/8 -> 1/16 (PIECE_VERTICAL_MIN_DURATION): a clashing 1/16 is now weighty and
   FLAGGED (only a 1/32 is brushed off). ONE shared concept -- the checker's dissonance/exposed
   sensitivity, the solver's weight gate (melodic_types.weight_cells) and the realizer's snap
   (spun_cell) all read it, so it moves consistently and the S6 conformance (feasible = legal)
   stays green (soundness/completeness/roundtrip verified at 1/16). A first pass tried a
   dissonance-only constant and the solver conformance FAILED (solver at 1/8 emitted 1/16 clashes
   the checker rejected) -- proving it is one floor; reverted to the global constant.

MEASURED (seed 1000, prize_C_0_33, BLAS-capped): 12 exchanges (down from 22 -- dovetail + the
stricter 1/16 cert is more selective), 0 organum; 10 errors ALL chord_not_stated/unrooted_arrival
(S1 non-issues; bar21/35 pre-existing). Direct .note analysis: CLOSE (within-8ve m2/M2) dissonances
in exchange bars dropped from many to 2 mild passing M2s (F3/G3, G3/A3, weak-beat passing) -- the
harsh B3/C4 m2 is gone. Wide 7ths/tritones (octave-spread passing tones) remain, mild. Tests
re-pinned both directions (1/16 clash flags, 1/32 spared) in piece_checker_test, exposed_slice_test;
132 counterpoint+checker tests green. Render:
d:\downloads\serenda\inv_C_1000_exchange_dovetail.flac (+.mid).

STATE: ear-pending (operator gate), UNCOMMITTED. Committed master/maurice still at 97764c7b.
