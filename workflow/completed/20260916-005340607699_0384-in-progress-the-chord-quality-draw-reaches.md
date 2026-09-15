## 2026-09-16 (00:53) — #0384 in progress: the chord-quality draw reaches the invention behind an opt-in (off everywhere); A minor A/B composed, two predictions failed, two clean pairs wait for the ear

Operator ruling 2026-09-15: extend the mined chord-quality draw genre by genre as an ear A/B, the invention in minor first.

Built: genre key draw_chord_quality (default false, non-boolean refused; brief_resolver._resolve_draw_chord_quality, ResolvedBrief.draw_chord_quality, brief_keys allowlist), read by imitative.py's plan_harmonic_grid(quality=...). No shipped genre sets it; the A/B turns it on by a brief overlay. Stale device_schedule_model comment corrected. Tests: tests/chord_quality_opt_in_test.py + brief_keys_test + invertible_flag_test, 24 passed.

A/B invention Am seeds 1000-1004, measured from result.plan.harmonic_grid (predictions written in #0384 first):
- draw caused no error and no refusal; entries note-identical; 5-10 of ~22 episode bars change.
- FAILED P2: sevenths 5-10% of slots, not >=30% -- MIN_SEVENTH_SPAN (3/4) keeps every shorter slot a triad; the prediction ignored the gate.
- FAILED half of P5: seed 1003 seated MORE certified developments with the draw (4 vs 2).
- the PLAIN invention in A minor fails 3 of 5 seeds on master: 1002/1004 refused in episodes (#0377 class), 1003 two unwarranted_chromatic errors at bar 35 (filed #0406).

Audition: d:\downloads\serenda\f0384_invention_minor_ab (pairs 1000, 1001 only; blind; key in the worktree output\f0384_ab). Bob's isolated read pending. Rulings owed in #0384: the ear; whether the span gate should hold the invention's sevenths to 5-10%; the plain invention's A-minor failures.
