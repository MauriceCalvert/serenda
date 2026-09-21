## 2026-09-21 (19:18) — #0403: the dance bar's two jailers, and the one that is not in the gait

Measured Bach's dance MELODY bar against ours, then built the fix the finding's step 2 pointed at,
then hit a hard stop that renames the root. The change is REVERTED; the measurement and the
diagnosis are banked in the finding, which stays open with its scope corrected.

THE DIVERGENCE, n/n. Bach: 96 two-actuator barred dance movements, 3999 bars after section
collapse. Ours: 81 pieces, 4 periodic genres x 5 keys x 4 seeds, 1416 bars.
  bars with NO melody attack on the downbeat   Bach 1110/3999 (27.8%)   ours 0/1416 (0.0%)
  pulse beats with no melody attack            Bach 3084/9839 (31.3%)   ours 203/3888 (5.2%)
  3/4 bars attacking EVERY pulse               Bach 477/935 (51.0%)     ours 600/696 (86.2%)
  4/4 bars attacking EVERY pulse               Bach 420/891 (47.1%)     ours 340/360 (94.4%)
  distinct 3/4 bar attack patterns             Bach 374 over 935 bars   ours SIX over 696 bars
  distinct patterns per movement (median)      Bach 16 (35 bars)        ours 4 (18 bars)
Six bar shapes across 696 bars is Bob's "twelve of eighteen bars do exactly this, in exactly the
same place", as a number.

A NEGATIVE RESULT THAT KILLS A RULE SHAPE. P3 predicted a spine plus a short partner list (the
2026-09-20 ruling) and its falsifier FIRED: Bach's commonest 3/4 dance bar pattern covers 92/935
(9.8%) and his 4/4 one 84/891 (9.4%), top five 27.7% and 26.5%. The dance bar has NO spine, so a
fix stated in that shape would be stating something he does not do. Written into the finding.

THE ATTEMPT AND THE HARD STOP. Built: the phrase's PRIMARY cell keeps treading every pulse, the
SECONDARY is drawn from a new SUSTAINING pool, and GAIT_RHYTHM_PLANS -- the form -- decides which
bars tread. Census BEFORE 78/80 error-clean; AFTER, 20 of 80 REFUSED, every bourree in every key
and seed. C5's falsifier fired and the change was reverted.

THE SECOND ROOT, which is why. The sustaining pool is EMPTY in 4/4 (0 of 11 cells, 0 of 23 at a
widened count range) and in 3/2 (0 of 7, 0 of 52); only 3/4 has one (3 of 7). The cause is
theory.rhythm_shape._check_grid_alignment -- "every note onset must fall on its own undotted grid,
and no note may cross a bar boundary". A half note may not begin on beat 2, so in 4/4 nothing can
sound across the half-bar. And its second clause IS Bob's "nothing crosses a barline", verbatim, in
every metre and every genre -- a rule of the shared partition engine the subject generator, ground
bass, countersubject and rhythm budget all use.

So #0403's scope was wrong and is corrected to theory.rhythm_enumerate, gait.gait_rhythm. Neither
periodic.py nor gait_span.py can carry this, and relaxing the grid rule globally would perturb
subsystems the finding never named -- the honest shape is a per-caller grid policy.

Kept from the attempt: two "# lawcheck: L028" justifications for breaches that pre-existed in
gait_rhythm.py (proven at master in a throwaway worktree, same 3 sites, exit 1 -> 0).
