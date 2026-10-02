## 2026-10-02 (14:02) — A3b landed: the swell's co-run states its member's shape (A3b.3)

Stage A3b (lane A, /goal unattended, his veto stands): the swell's CO-RUN lands. This is A3b.1 + A3b.2 + A3b.3; the
first two stopped at Bob and are recorded in output/nvoice_parts/a3b/STOP.md.

A3b.3 (design_r5.md; one critique round with 1 FATAL and 4 MAJOR, all folded):
- Measured Bach's four co-runs (scratch/bach_corun_relation.py, _parallels.py). The second line is never a mirror:
  similar motion exceeds contrary in all four. It takes one of two shapes: a stepwise line (821 .76, 863 .53,
  868 .75 step share) or a chord outline (860 .20). Dissonance at common attacks is treated, 8 of 9 in the line
  members.
- The co-run states its MEMBER'S mined shape: tools/mine_swell_corun.py writes second_steps and second_shape (cut
  0.35, mid-gap). The line and the outline both use the head's rhythm, with no drawn contour. inv/run+/run- are
  retired from the co-run, along with the tie draw and SEED_AXIS_CORUN_SALT.
- `attack` now reaches EVERY common attack. It spares:
  - a runner passing or neighbour note (RunnerLine.treated);
  - a co-run NCT, which pays `diss` instead (the Eb_23 density);
  - an outline's chordal dissonance (chordal_free).
- TURN rule per family (LineProfile.turn): the peer and the bass pay every reversal, the co-run line only a reversal
  by leap, the outline none.
- The register reads the head's reach; its seam veto and the register chain's `metre` are retired.
- Rebased twice over master: lane B's octave_move becomes LineProfile.octave_carry, and design C's rock becomes
  LineProfile.rocks.

Q1 (D:\q1\a3b3c_before = master e8f4640a3, a3b3c_after): notes move in exactly the 12 co-run pieces, and only in
co-run bars and the chain around them. 1993 files identical, the refusal set unchanged, E010 0.

Bob (bob3/bob_reads.md, blind, 5 + 1 reads):
- Eb_7 and C_9 FIT.
- 006, Eb_23 and Bb_1 NOT FIT on inherited faults: stuck middles and the stamped cell.
- Every co-run-bar fault is Bach's own, shown from the corpus (rocking: 821 b10; parallel imperfects: 863 6;
  repeated notes: 821; perfects .19-.21; chordal dissonance: 860). The one exception, Eb_23's dissonance density, was
  cured and re-read ("cloudy" gone).
- Landed by way_of_working item 4. 006 is NOT republished (his bars 28-30 ruling).

nvoice_parts.md item 223.
