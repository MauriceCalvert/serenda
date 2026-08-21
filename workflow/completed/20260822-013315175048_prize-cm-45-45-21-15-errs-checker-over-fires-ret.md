## 2026-08-22 (01:33) — prize_Cm_45_45 21->15 errs: checker over-fires retired + follower chord-completion

Task: drive invention --home-key C --seed 1000 --bars 30 --tempo 80 --subject prize_Cm_45_45 (21 err + 1 warn) toward zero, elegant/canonical, variety of seeds. Unattended overnight; full authority; Bob authoritative.

Understanding: a 6-agent workflow traced all 21 faults to 5 families; I verified every checker predicate and corpus-measured the disputed ones myself. TWO agent diagnoses were WRONG on code path and I corrected them: diag_1's bar-21 seating fix is REFUTED by corpus; diag_5's literal_repeat _tile_gap path is NEVER called (0 calls) -- the real cause is transposition_interval=0 rep repetition.

Landed (seed 1000 21->15, monotone-safe across the seed sweep, Bob "fit to audition"):
 - B: key-change arrival retired. canonical.db BWV772-786 -> structural modulation onsets plant the tonic in the bass 2/26=8%; finals 15/15=100%. _arrival_onsets = piece-start + cadences only. Corpus revision of the 2026-08-07 "each key arrival" clause.
 - A: retrieved-final span exemption. chord_not_stated + unrooted_arrival scope out verbatim retrieved-gesture bars (D010: a transplanted real-Bach cadence is not generated harmony to police). Kills bars 34-35 cadence chord x3 + unrooted.
 - C: follower chord-completion (new module render_knots_complete). Breach-only retarget of one follower knot onto a slot's missing root/third, REGARDLESS of the #0017 contour lock (the lock gate was too narrow). Sweep: 1000 16->15, 1002 26->25, 1003 17->16, 1007 25->24; 1001/2000 byte-identical; none regress, no new rejections.

Residual 15 (chord_not_stated x8, masked x4, literal_repeat x2, exposed x1) share ONE deep root: episode reps play a fixed cell against a moving half-bar harmony with no joint per-slot chord-statement in either the follower path (C is partial) or the certified path. Filed finding 0314 with the real seams. All are ear-gated texture redesigns -> operator. Bob confirms family-1 (the literal tetrachord ostinato at bars 7 / 32-33 / 34) is the audible defect; he did NOT hear the weak-beat masked/exposed faults.

Verify: 50 targeted tests pass, lawcheck clean, prelude smoke composes (the plain-invention rejection is pre-existing #0054/L030, not caused by these changes).
