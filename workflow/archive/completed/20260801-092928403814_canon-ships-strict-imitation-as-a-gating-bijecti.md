## 2026-08-01 (09:29) — Canon ships: strict imitation as a gating bijection

#0136 CLOSED -- both halves. The gigue half landed in July; the canon half is built now.

The invariant is the point, and it is a BIJECTION rather than a sample: the dux multiset of
(onset+distance, pitch+interval, duration) must EQUAL the comes multiset of (onset, pitch,
duration), so a comes deviating by one note fails in BOTH directions at once. It GATES every
compose -- render_body asserts zero breaches on the notes it just built, so a non-strict canon
cannot leave the model. Five reject fixtures, each mutating a real strict canon.

THE FEASIBILITY PROBLEM IS REAL AT THE NOTE AND FALSE AT THE PIECE, and the co-design this
finding asked for is what dissolves it: whole-octave interval (pitch classes stay in the local
scale) and distance = the ground's period (the comes replays its model over the same chord).
Over 3,184 dux notes: 10.5% of seats refused, 33% of notes denied their first choice, 45 notes
with exactly ONE legal seat -- and 32 of 32 briefs admitted a canon on the FIRST subject drawn.
The refusal path was OBSERVED firing when an earlier over-strict gate refused all 8 subjects
with a message naming the fix. L021 working, not a retry loop dressed up.

Additive: 88 pairs compared, 88 identical, 0 moved. The 8-pair hole is reported, not papered
over -- subject_generator's ThreadPoolExecutor livelocks on this machine (65-75 threads at
near-zero CPU, OS timeouts not firing); gigue|42 composed in 154s earlier in the same session
WITH the change in place and byte-matched. Pre-existing; deserves its own finding.

A canon at the fifth is REFUSED by design: it would need answer mutation on the derived voice,
which would stop the comes being mechanically derived and so stop it being a canon.

NOT auditioned. output/canon/ holds three pieces at 0 errors, strict by the invariant.
