## 2026-08-22 (16:13) — Episode #0054 reject = leader tail-knot repeat, not register seat; fixed via chord-resolving tail

The episode L030 reject blamed on a register-blind seat (#0054/_compute_octaves) is a LEADER TAIL-KNOT REPEAT: an extended grid's mandatory last knot was padded by _build_knots repeating the last skeleton pitch (pitch_levels[-1] fallback), a forbidden cantus repeat that failed the strict leader solo solve for every transform. Octave-invariant; verified by debug (bar 27.5 struct pl(0,-1), tail pl -1 duplicate, leader_result=None) and A/B.

Fix: _build_knots deletes the repeat-fallback (asserts instead, L030); chord_resolving_tail (render_knots_context) resolves the extended-grid tail onto an actual chord tone of its slot (natural or warranted-raised, never the spurious leading-tone degree, never a repeat); leader (_leader_tail_knot) and follower (_prepare_follower) supply it; a genuine sequence keeps its directional tail. Reject message + archived #0054 note corrected (register misattribution).

Validation: C-sweep rejects 3/16 -> 0; G/D seed-1004 also render; seed 1000 unchanged (15 err); seeds 1003/1010/1013/1015 improved, none regress. tests/episode_tail_knot_test.py (3) + 103 episode/knot/solver tests pass. validate.py OK. Committed s/0314-episode-planner 1cbf9c08 (not yet integrated).

Prerequisite for finding 0314; the 15 chord_not_stated faults (episode figure redesign) remain outstanding. Known/PAUSED (operator): the fix un-masks a separate pre-existing crash on Am seed 1004 -- a 1/64-duration note off the 1/32 grid (D008, bar 29), a distinct diminution/grid defect the reject was masking, not caused by the tail fix.
