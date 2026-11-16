## 2026-11-16 (18:22) — Block-path entry/episode seams: 004 duetto composes error-free

plan_execute.md S7.4.1, s/duetto-device (uncommitted). Published duetto 004 (A, seed 12241) no longer republished: 2 unresolved_struck_second ERRORs, both on entry/episode seams owned by neither side.
- (A) the entry grid reads a struck 2nd on its last notes, a voice held up to an unwritten span, as OPEN (unresolved_struck_second open_at; entry_planner_seam.decided_faults), and its baseline no longer excuses a clash the context leaves open at the entry.
- (B)/(D) episode/render_seam_clash.py: the first rep must settle the stamp's open clash, an abutting rep must not strike one the next stamp leaves untreated; hard in the certified carriers and the joint solve, asserted on the finalised episode. New seam input `neighbours`.
- (C) a residual decided ERROR in an entry asserts; an imitative unpinned block-path piece walks subjects on any planner refusal (driver_weave.walks_subjects, plannable, cap 8).
Confirm: 004 keeps prize_C_47_2299, 0 ERRORs (was 2), 22 warnings (was 25), only faults removed; 51/863 notes moved, all in the two episodes. Screen invention C/1002, duetto Dm/1001, invention Gm/1005: 0 ERRORs, byte-identical before/after. Bob on 004: no BLOCKER; FLAWs: bar-24 hand crossing in the (unmoved) stretto, Bm middle over-repeats its figure (22-27), static bars 14-16.
Also fixed: analysis/harmony/_readme.md lacked journey_approach.py (readme_drift red on master); entry_planner.md stale fallback text.
