## 2026-07-31 (23:53) — Seam-register family: #0173 closed on a proof, the other three re-measured and re-scoped

#0173 CLOSED wontfix on a proof, not on taste. The 2026-07-19 skip called it
'unconfirmable' because the only repro was boxed in. That was too kind: the seed it said
it could not manufacture exists (fughetta 7/C, four reseats each with MORE THAN ONE
feasible octave) and it DISPROVES the fix. In every case the alternatives are strictly
lower than the chosen placement.

The invariant: a reseat only fires when |d| > max_leap, and both a positive and a negative
shift being feasible would force |d| <= max_leap - 12. So the feasible shift set is always
single-signed, minimal |k| is the placement nearest the unshifted seat, and for a downward
reseat that is the HIGHEST feasible placement -- already the least-crossing one. A
crossing-aware cap can only remove options; it can never find a higher one, because none
exists. Verified algebraically and exhaustively: 6,128 firing cases over the real
compasses, 0 two-signed feasible sets.

Landed: the invariant in seam_octave_shift's docstring so the vacuous fix is not rebuilt,
and tests/seam_octave_shift_invariant_test.py pinning it. If the invariant ever breaks the
test announces it and #0173 must be reopened -- the wontfix rests entirely on it.

#0175/#0177/#0187 re-measured and re-scoped; they are ONE coupled change, ear-gated, NOT
landed. #0175's 2026-07-20 progress note is STALE and the fault has REGRESSED: 8 of 60
seed-key combinations exceed 24 st at --bars 30, at ERROR severity, and 11 of 13 land on a
span OPENING bar -- the within-span thread is a no-op on the first bar of every span
because both threads reset there. #0177's framing was WRONG in a load-bearing way: the six
live parallel_perfect faults are one BAR apart INSIDE spans, not at carrier-swap seams, so
its own fix candidate 1 catches none of them; re-scoped to the bar boundary, which subsumes
the seam. #0187 confirmed verbatim (k_range=[0,0] at the 27-st seam) and the ORDER settled:
#0175's carry is a PREREQUISITE, not an alternative, because other seams print k_range
[-1,0] and [0,1] and the carry would close those.
