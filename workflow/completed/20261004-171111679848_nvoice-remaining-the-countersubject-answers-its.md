## 2026-10-04 (17:11) — nvoice-remaining: the countersubject answers its subject (landed)

Landed on master 4c69e2964 (session nvoice-remaining, 2026-10-04), from his ear: "if i play the 2nd voice
solo, there's no melody, no rhythm" -> after the fix "vast improvement, i now hear each voice, we're on the
right track".

What: the library countersubject (CS1 solve_complex, CS2 solve_layered) draws its rhythm by ANSWERING the
subject beat by beat from Bach's mined countersubject figures (counterpoint.rhythm_answer over
cs_build_rhythm.draw_rhythm; never the subject's 16th pattern, CS2 never CS1's; off the crotchet beat the old
pooled draw), and takes its own pitch profile (W_CS_STEP 35 / W_CS_LEAP 15, peak inside 60, range past a third
60). The survivor tie-break change was measured inert and not built. Diagnostic: weave_role_census + one INFO
line in weave_realise (log only).

Measured (short 16-seed sweep): CS1/CS2 rhythm changes per step 0.50/0.56 (old 0.71, Bach 0.22 -- residue),
recurring beats 0.50 (old 0.00, Bach 0.50), stepwise 0.78/0.80 (old 0.60-0.67, Bach 0.79), peak inside 0.84/0.85
(old 0.52, Bach 0.86), lockstep 0. Composes 0 errors (organ_trio C 1/2/5/6, fugue4 C 1-3 Dm 3 Dm 5,
trio_sonata C 2, sinfonia C 1).

Gate: lawcheck clean; targeted tests 72 passed (rhythm_answer, solve_layered, solve_complex, cs_build,
objective_attack, objective_realised, rhythm_draw).

NOT landed: the short-sweep library (data/counterpoint/subjects/4-4_1bar_bar_2v, _3v) stays in the worktree for
the refinement composes; the full 100-seed re-sweep of the 1-bar frames lands the data at the end of the
refinement. Until then master composes on its old countersubjects.

Design + results: output/countersubject/design_cs_character.md. Next: the noodling cure (Fortspinnung + free
material, his ruling 2026-10-04), starting with a measurement of Bach's episodes.
