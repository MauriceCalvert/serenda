## 2026-09-16 (22:45) — Checker: cross_relation reads the melodic-minor 6th and both voice orders; #0463 filed

Continuation item 2 (continue_sg.md): the rub between a raised 6th and a natural 6th that blind Bob heard in the #0462 §3.2 build, which the checker never reported.

Root cause, two gaps in `_check_cross_relations`: (1) it asked `natural_form`, which returns only a raise the slot declares, while `pitch_is_licit` also licenses the melodic-minor 6th; (2) it walked only the lower-index voice's raises, so a raise in the bass was invisible. The §3.2 Dm output had six such rubs (bars 3, 6, 12, 15, 30, 33, found by a voice-symmetric .note scan) and the checker reported none of them.

Fix: `theory.grid_harmony_warrant.licit_raise_of`, one warrant read by `pitch_is_licit` (behaviour unchanged) and by the false-relation test, and the test now reads every ordered voice pair. Two new fixtures, both shown to FAIL on the old code, plus one that must stay silent. Targeted tests are green (checker 59, warrant/planner readers 63).

Confirming compose: invention Dm 1000. Predicted note-identical with 0 errors and one cross_relation (bar 29). Observed exactly that. It's a checker-only change, so there's nothing new to audition.

Library side: finding #0463 (stored subject/CS spellings are never judged against each other; subject_Am_2_206 sounds F against F# at beat 3.5; in the three 1-bar frames' listed minor rows about 35% carry a cross relation within the bar and 23 sound it at the same moment; prizes 0). Its fix needs a Bach measurement, a speller/gate change and a re-sweep, so it gets its own session.
