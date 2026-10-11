## 2026-10-11 (17:38) — essercizio two tunes: returns carry their sources' topics

Returns carry their sources' two-tune topics (the operator, 2026-10-11: "returns carry topics";
docs/Tier3_Design/scarlatti_two_tunes.md S15). planner.two_tune_plan places a NEW topic only in a span without a
return's bar; a topic on bars a return copies is placed only where every such return takes it whole (inside one of
its spans, before the landing bar, no topic beside it), written there too and counted toward his rates; a return of a
return carries its first source's topic; a topic a return would copy in part is never placed.

Checked by the draw alone on the four pieces' real spans and returns, 300 seeds each: no refusal, 19-20% of bars in
topics, a median 4-8 topic bars in returns. No recompose and no test run (his word); tests written in
tests/two_tune_plan_test.py.
