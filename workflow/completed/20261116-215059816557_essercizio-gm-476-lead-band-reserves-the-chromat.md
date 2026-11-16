## 2026-11-16 (21:50) — essercizio Gm/476: lead band reserves the chromatic raise per bar

essercizio Gm/476 refused in range_guard: the lead's natural F5 (89, the harpsichord top key) was spelled F#5 = 90 after the band check. build_frame now gives each bar its own ceiling (register.melody_skeleton.bar_ceiling): sounding_high less a semitone only where a slot in the bar raises the top key's pc (#0360's rule, missed here). An unconditional reserve was tried first and refuted: it withheld F6 in F major and gave F/4 a literal_repeat ERROR in bars 92-97.

Same change: the two-tune pedal seat reserves three places beyond the spacing for its moving tune (any three scale steps hold a triad tone), and a topic keeps its bars' lowest ceiling; with two places Gm/16 refused once its top was lowered.

Screen, 16 seeds before/after in the worktree: Gm/476 composes (0 errors, 10 warnings); the other 15 are bit-identical with unchanged checker counts. Engine suite: 13489 passed, 4 failed -- the same 4 fail on the main checkout at 7ad6a533c (compose_brief_output x2, development_ruler fugue4/sinfonia; one is a duetto seed-1000 planner refusal), not caused here.
