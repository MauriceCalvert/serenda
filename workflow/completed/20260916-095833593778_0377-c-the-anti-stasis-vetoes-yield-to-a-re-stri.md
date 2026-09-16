## 2026-09-16 (09:58) — #0377 (c): the anti-stasis vetoes yield to a re-strike the subject itself pins

Built direction (c) of #0377. A position is PINNED when it and the position before it are knots
pinned HARD (not softened) to the same pitch level. There the voice has one candidate and every
arriving state already sounds it, so the solo HC1, the pair solve's leader repeat (and the
follower's licence), and the R015 step-down after that repeat all yield. Everywhere else both
vetoes keep full force. `episode/solver_pinning.py` computes the mask per voice from the grid and
the caller's softened knots: `_find_path` from its soft last knot, `solve_episode_pair` from
`_voice_legal`'s anchors. No flag is threaded from a renderer, and nothing is per-genre.

Prediction written into #0377 before composing; one confirming batch against the unchanged base
(d90cf185):
- P1 held: duetto C 1000/1015/1025, invention C 1000 and sinfonia C 1000 are byte-identical in
  .note and .mid (10/10). This is by proof: a hard-pinned re-strike empties its column
  unconditionally, so the exemption fires only inside a solve that returned None.
- The five refusers compose: 1009, 1016, 1018 and 1031 with 0 errors; 1002 with 1 error.
- P3 held: each previously refusing rep is realised by the scheduled transform pair master tried
  first, and the re-struck pitches sound (1018: F4 F4 F4, then E4).
- P2's "0 errors" failed for 1002: literal_repeat at bars 25-26, C5 D5 E5 looped five times by
  transform-realised reps of an unpinned same-key episode that the bar-7 refusal used to hide.
  Filed #0413 (the transform loop gets no prior_notes; the diminishes are no-ops on sixteenths).

Bob (isolated) on 1018: BROKEN, at bars 9-10, 26-27, 28 and 33-34. He lists the rule's own rep
(bar 32, F4 x3) as "marking time, not broken". Chaz: 1018's trace equals master's through the
refusal point, so bars 9-28 are master's own computation. Bars 33-34 are a stamp into a
certified-exchange rep. Two pre-existing classes: exchange-seam register leaps and weak-beat clash
density. Filed #0414.

#0377 left OPEN on the operator's stated criterion: Bob calls one of the five pieces broken, though
not the new material. The refusal mechanism itself is resolved.

Tests: episode_solver_pinned_restrike_test (13: mask units; HOLD solo, three-pin, pair; MUST-REJECT
free-position solo and pair, soft last knot, licensed-suspension step-down). The census fixtures in
episode_solver_infeasibility_test moved to unpinned re-strikes. 266 targeted checks pass, 1
skipped. validate OK; lawcheck --new-only clean. M008: solver_pinning 7; solver_pair.py 295 -> 295;
solver_path.py 457 -> 458 (one hoisted mask read, date-exempt module).
