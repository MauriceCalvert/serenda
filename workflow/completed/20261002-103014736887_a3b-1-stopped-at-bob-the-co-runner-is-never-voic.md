## 2026-10-02 (10:30) — A3b.1 stopped at Bob: the co-runner is never voice-led against the runner (design defect); cure 3 built

# A3b.1 -- STOPPED AT BOB (2026-10-02, lane A session 2e239f0f, under his /goal delegation)

**Verdict: A3b.1 does not land.** Bob refused 4 of 5 spot-checks (C_9, Eb_23, 006, Bb_1; Eb_7 FIT narrowly) on faults
the co-run INTRODUCED, all vertical, between the co-runner and the runner (`bob/bob_reads.md`). Chaz: one root cause,
in the DESIGN. The build is on `s/nvoice-parts` (WIP over master `16279de79`, tip `26f7310f8`), gated up to Bob:
- targeted tests green, lawcheck and M008 clean;
- the mirror and Q1 as registered, with two understood extra moves;
- S7.2 fault rows at the registered maxima, E010 clean.

## The faults (Bob, blind) and their cause (Chaz)

| piece | bars | Bob | cause |
|---|---|---|---|
| Eb_23 | b20, b22 beat 1 | parallel major sevenths, RH C5 -> G5 over LH Db3 -> Ab3 | co-run `inv` against the runner's head on the same root: each vertical = runner degree + mirrored degree, a fixed function of the head (attack dissonances 0/18 before -> 12/36 after) |
| C_9 | b13-14 | the walking co-runner leaps tritones onto struck sevenths | the head's +4 inverted diatonically on F; no tier prices a melodic tritone |
| C_9 | b14-15 | B4 -> C4 seam, weak arrival | fill 1's runner seat planned for the running cell; P3 prices only co-run barline leaps |
| Bb_1 | b20-23 | ninths and sevenths over a stepping bass; tritone leaps | (a) as Eb_23; (c) b23's walk opens on E3, not the A3 seat: `spun_cell.rotation_anchors` falls back silently to the nearest anchor when seat + reach leaves the compass -- a BUILD defect against S3.3's root pin |
| Eb_7 | b24 (B bar) | "two different chords at once", a grind | diatonic inversion maps {0,2,4} to {0,5,3}: the IV triad over the root, against the runner's chord |
| 006 | b22 (C bar) | "neither clearly leads" | R1, registered in S8 ("the redesign is S9 Q5's hold or the half-bar exchange") |

**Root (Chaz):** design.md S3.4 -- *"Inside a bar every interval and motion is the derivation's at a root-pinned seat;
the octave steers only the seams, crossing, compass and fusion proximity."* The design gave the co-runner a material and
an octave, never a voice-leading. Its vetoes (D013, order, unison, fusion) cannot see a struck seventh. Its one interval
price, P4 ("3rds and 6ths on the beat"), ranks fourth, over at most three derivations per turn, and in 4 of 5 panels
only one derivation was admissible -- the price chose nothing.

**Existing machinery that does the missing part:** M1w's exact per-span solve (`planner/spun_line_skeleton.solve_span`
over `spun_line_problem.solve`, tiers in `spun_line_tiers`: D013 hard; `rub`, `tritone`, `class`, `sits`, `hidden`,
`diss`/`perf`, `contrary`, `contour` priced). The drawn bass (`spun_line_bass`, built, not stamped) already has the shape
the co-runner needs: prescribed onsets, a model contour as the `contour` tier, refit to our harmony inside a band around
the register seat.

## What it means for the design

The cure is a design change, A3b.2 (design revision 4): the co-runner becomes a SOLVED line. Its derivation is kept as a
contour preference in M1w's solve, not as literal pitches. Its onsets are the pace's. Its band is the register seat's.
The root pin binds its window openings. The compass fallback is removed at source. What it must not lose: Bob's credit
for the B bars as events (C_9 b11-12, 006 b20), and the see-saw refusal of the drawn bass (contour must outrank `step`
and `persist`). R1 stays his ruled default (5: the non-running part walks) until Bob names it again on the redesign.
The runner's walk seams (C_9 b14-15, 006 b22-23) need a walk-aware seat price in fill 1.

## Also learnt at this gate (kept, on the branch)
- Cure 3 (design rev 3.6): a co-run C bar holds one chord on the half-bar clock (prelude 1022 b20's L030).
- The close follows the co-run's real low (C_9 b21-22, Eb_7 b35-36 an octave down: #0417's body floor). Correct by the
  rule; Bob named one consequence (C_9's B4 -> B3 drop into the close).
- The S7.2 direction row ("at most one bar against") was stricter than the mechanism (one reversal priced).
