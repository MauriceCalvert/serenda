## 2026-09-25 (22:11) — C3 step 1: the walk's unheld roots and pedal_holds, inert

C3 step 1 (output/c3/design/SYNTHESIS.md S10 commit 1), on s/cello-c2: the walk's unheld roots and the frame record
pedal_holds, inert. BarRule.unheld, bar_rules(unheld=), draw_walk(unheld=) and FrameWalkView.unheld are required;
step refuses a hold on an unheld root. frame.yaml pedal_holds is mandatory, one rule per pedals record (once, never,
never_on_root), read by solo_line_frame_keys.walk_guards, the one definition the placement search and the placed plan
read. Both slices state once on every pedal (V1's guard; door provisional, goal-2026-09-25).

Screens: violin 24/24 files 0 differ vs master; cello probes 48/48 0 differ vs a9acc802f; the cello 24-tonic census
equals C2's line for line (204 placed, 12 refused, 54 on #1, 12,510 skipped, 615,246 walks = realisations, 0 errors,
102 warnings) but the three alternates' sampled-line counts (6 -> 5: their compose streams are now kept back).
Gate: all green, 0 ids gone or changed; new ids: frame rules +8, walk inputs +2, walk +1, pedal holds 60 (new file).
M008: domain_frame 70 -> 72, domain_frame_rules 69 -> 71, solo_line_frame_rules 68 -> 71, solo_line_frame_keys
48 -> 59, solo_line_frame 30 -> 31, solo_line_walk_rules 17 -> 21, solo_line_walk 78. lawcheck clean.
Build log: output/c3/build/build_log.md.
