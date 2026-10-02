## 2026-10-02 (22:51) — KB3.8a.4 not built: the N=3 register is a structural wall (runner has no octave inside the leash)

Lane B, KB3.8a.4 (the runner as a register-DP node voice at N>=3, S2.12 reopened by the operator): NOT BUILT. The
design's critique (BUILDABLE WITH FIXES) set a go/no-go first step, and it refuted the target.

Measured on master fc0b4f24e, keyboard trio (harpsichord3_free) seeds 1-24, 23 plans reaching the register stage
(census serenda-wt/m1w/output/nvoice_parts/kb3/census_kb38a4_bound.py, read-only):
- base (as built): 1 plan passes the register DP (16 DP refusals, 5 pedal secondaries by name, 1 co-run A1).
- bound (companion_runner, a4 and A1 principal_runner never fail): 16 pass. Every DP refusal, the edge ones
  included, is runner-caused -- the design's diagnosis is right.
- held (those rows pass at ANY shift fill 1 held at the bar): 1 pass, identical refusals to base. Fill 1 holds ONE
  shift on 517 of 528 runner bars (two on 11): admitted_shifts admits an octave off the trajectory root only within
  REGISTER_LEASH = 7 of the bar's register home.

0 of 16 refusals curable by the runner's own options (< 12, the critique's threshold): the majority target is
unreachable. The freedom the DP needs moves the runner's register HOME, which admitted_shifts forbids by
construction and S2.12's reopening did not rule. Structural wall: abandoned after one attempt and recorded, not put
to the operator (rule 2026-10-02). Record: kb3/design_kb38a4_runner_dp.md OUTCOME, STATUS_laneB top.

Consequence: lane B's KB3 chain (KB3.8c lanes, KB3.8d fill 3, KB3.9 audible, KB4) runs after the register DP, which
no N=3 plan clears (the one DP-passing plan refuses at the ladder: reach v2 bar 3). Not built blind. A future basis
would be a ruling on the N=3 per-part home, not on the runner's shift.
