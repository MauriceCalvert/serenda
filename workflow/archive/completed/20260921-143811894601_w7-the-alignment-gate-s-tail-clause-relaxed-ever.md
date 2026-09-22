## 2026-09-21 (14:38) — W7: the alignment gate's tail clause relaxed -- every 2-bar frame off zero, and the cluster collapses

Three operator rulings in one message: relax the tail clause, collapse the clusters, and tighten
the finding SOP. All three landed.

1. THE SOP (binding from now on). way_of_working.md section "When you find an issue", CLAUDE.md
   "Work Tracking" and workflow/README.md "What earns a finding" all rewritten to the 2026-09-21
   ruling: "fix things before creating findings. a finding is justified only if it involves
   design work that absolutely requires its own session. always ask before creating a finding."
   The default is now FIX, NOT FILE; the one test for a finding is design work whose answer is
   not yet known and that cannot be done in any other session -- not "out of scope" (outstanding
   list), not "has a repro" (a reason to fix it), not "needs the ear" (assignee: operator).
   Closing is part of the job: a finding whose premise a measurement refutes is superseded or
   wontfix, never re-framed in place. The arithmetic that forced it is in the docs: 9 to 68 open
   in eight days with no down day, 2.25 filed per closure.

   APPLIED TO MYSELF IMMEDIATELY: the alignment-gate finding I had drafted this morning (#0522)
   was NOT filed. The defect is fixed, so under the new rule it is not a finding; its measurement
   lives in the campaign doc, this log entry and the commit.

2. THE TAIL CLAUSE. subject_dcp_stretto._follower_onsets_aligned refused a follower onset past
   the leader's LAST onset, because its lookahead for "the next leader onset" returned nothing --
   although no attack remains there to be straddled, so the rule its own docstring states is
   vacuously satisfied. Measured gate-by-gate over the committed frames (tools/probe_stretto_gate.py,
   verified against the live certifier on 8,000+ offsets, zero disagreements, its prize counts
   reproducing each manifest's own prize_count):

     align:past_last_onset  1,532 of 2,514 one-bar delays (60.9%),  1,399 of 4,621 two-bar (30.3%)
     align:straddle           693 (27.6%)                           3,091 (66.9%)
     parallel / strong dissonance / quality                         all the rest, at most 3%
     viable                   157 (6.2%)                                8 (0.17%)

   So the gate everyone had been blaming -- the double gate, the offset grid, the harmonic span
   (#0503), the strong-beat rule (#0511) -- saw at most 3% of the delays. Relaxed the tail only;
   the straddle rule and the half-span tightness bound are untouched, and the harmony in the
   leader's final note is judged exactly as before (find_common_offsets samples every attack).

   EFFECT, on rows already committed, no re-sweep: prizes 33/13/0/0/0 -> 94/48/4/1/1 across the
   five frames. EVERY 2-BAR FRAME IS OFF ZERO, which is W7's founding problem.

   CORROBORATED ON THE CORPUS. tools/mine_stretto_alignment.py asks Bach's own subjects the
   question the gate asks a swept one. Inventions 36 -> 38 of 39 delays admitted; duetti 2 -> 14
   of 23, and all three measured duetto subjects now admit one where two did not. The mechanism
   is the RHYTHM: five of Bach's six measured invention subjects use ONE note value, and a
   single-valued subject lands on its own onset lattice at every delay by arithmetic (23 of 23).
   The operator's 2026-09-15 subject rule requires ours to use at least two, and the 2-bar frame
   holds ONE two-value row in 500 -- which is the 32x gap between the frames, not the double gate.

3. THE COLLAPSE. The subject/stretto cluster was 8 READY findings for one root. Recorded the
   measurement in #0496, #0497, #0500, #0509, #0511, #0519, and chained the two dependencies the
   findings state themselves: #0511 blocked_by [519] ("the finding this blocks", #0519's own
   text) and #0496 blocked_by [500, 509, 511] (its own Related section names them as its causes).
   #0497 was already blocked on #0511. Cluster READY 8 -> 5, and only #0519 opens the chain.

   Also recorded in #0511: its ruled suspension fix admits ZERO offsets on the committed library,
   with corrections 1+3 and the true contour threaded. 85% of the 174 strong-beat rejections have
   NEITHER voice sustaining, and the straddle rule had already deleted every delay in which the
   follower could suspend (lower suspends: 0 of 174). Its statement of the rule stands; its
   predicted cost does not, so #0519's contract change need not be bought for it yet.

QUEUE: 52 ready / 7 awaiting operator / 3 blocked -> 50 / 7 / 5.

GATES: validate 485 valid; lawcheck exit 0; 92 targeted tests pass, including 7 new fixtures in
tests/stretto_alignment_test.py -- a straddle that must be refused, a nested note that must not
be, the tail that is now admitted, a delay carrying BOTH that must still refuse on the straddle,
the placement census keeping past_last_onset as a fact rather than a verdict, the uniform-rhythm
arithmetic, and the equivalence of the restated rule to the live gate. Pipeline run and read:
invention C/1000, 37 bars, 593 notes, 0 errors, 5 warnings -- byte-inert on the compose path as
predicted, because compose reads the manifests' recorded offsets and not the live gate.

OWED NEXT, recorded in algorithmic_fingerprints.md section 4 W7: (1) a re-sweep and promotion of
all six frames -- the manifests now record certified sets the OLD gate produced and are stale --
which is EAR-GATED (blind Bob on the .note, then the operator's blind ranking); (2) the straddle
rule's zero tolerance, which needs its own corpus read, since what a stretto's straddle rate may
be is not what a free texture's is; (3) the collision between the subject rule and strettability.
