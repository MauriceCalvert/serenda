## 2026-10-02 (16:30) — KB3.5 -- the three-row register frame lands dark

KB3.5 (dark): the register frame draws the three-row artefact (preludes_3v) by part on keyboard_3.

- The hull never read a movement's id: MovementRow.movement_id is int | None (a triple-keyed artefact, #0484) and
  the frame maps its dominant source back by position among the axes' rows (identical to the id map at N=2).
- The 2-row guard in the draw is lifted: the middle part draws its home, shape, gather, opening and apex residual
  from its own row; the apex span and the quantile-drawn apex_h/opening stay the first row's.
- The home clearance is per adjacent pair (planner/register_frame_floors.pair_clearance): 8, or Bach's tightest home
  gap of the pair where tighter (3-row: upper-middle 6.272, middle-lower 6.406; both 2-row artefacts clear 8).
- The ledger keeps the house 8 and corpus-wide reach (its order rows bind WINDOWS, a different quantity); its
  three-row bounds land with the three-row script (KB3.8). Close holdability moved to KB3.9 (where a keyboard_3
  piece first draws a close), possibly as a rung-0 gather clause.

Gate: register tests 228 pass (frame 113 incl. 5 new: a 12-seed 3-row draw, the pair floors, two must-rejects, the
triple-keyed blend); lawcheck clean; Q1 (N2,I,X,DA,CN,B,CS,SD + AA,P) byte-identical to master (B_007's failure
message carries the worktree path). One critique: BUILDABLE, its MAJOR (ledger unit) matched the narrowed build;
minors folded (unrounded floor, citation, nvoice_parts.md S3.1/S3.2 doc drift). Design:
m1w\output\nvoice_parts\kb3\design_kb35.md.
