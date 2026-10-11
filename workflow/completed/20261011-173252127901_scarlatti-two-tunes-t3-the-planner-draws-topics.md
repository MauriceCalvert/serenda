## 2026-10-11 (17:32) — scarlatti two tunes T3: the planner draws topics at least at his rates

T3 of the two-tune figure (docs/Tier3_Design/scarlatti_two_tunes.md S12-S14): the planner draws two-tune topics into the
scarlatti right hand, at least Scarlatti's own rates (the operator, 2026-10-11: "two tunes are signature scarlatti, as
are repeats. which must achieve at least his rates, never less").

- tools/mine_two_tunes.py -> data/mined/scarlatti_binary/two_tunes.yaml: his 3/8 sonatas' topic starts (114), topic bars
  (447) and bars (2,706); statements per topic; restatement shifts measured TUNE-ALIGNED
  (analysis.style.two_tune_topics.alignment -- all 20 old +-6 shifts compared one tune's note with the other's); each
  rule's measured rows (analysis.style.two_tune_params).
- planner: two_tune_load (the table), two_tune_shape (the targets -- topics, bars in topics, restated topics, his rates
  rounded up -- and each topic's shape), two_tune_plan (placement in the figuration spans until every target is met;
  trimmed to the room when it still meets its spacing's minimum; an assertion, never a shortfall), phrase_figures (the
  returns, then the draw; one call in periodic).
- fill: a pair sequence's partner on a chord tone; the turns keep the zigzag; every downbeat a chord tone -- the seat
  (a pedal holds a chord tone, his 73 of 88) and a held tune sounding first; restated bars; an arpeggio an octave apart
  refused (his ruling). Bass: beat_bass marks a melody note that leaps on and the gait refuses a literal 2nd under it
  (unresolved_struck_second, an ERROR kind).
- data/genres: body_bars_range [75, 116], his 3/8 sonatas' P25-median (S13).

Confirmed: C/1, G/2, Am/2, Dm/4 0 checker errors; the detector finds 6-8 topics a piece in 22-26% of bars (his median 4,
12%; 0 before); delivered to d:\downloads\serenda\scarlatti_two_tunes (fourth round). Tests: two_tune_plan, two_tune_fill
(pedal and held-tune downbeats, must-reject first), two_tunes, gait (the 2nd under a leap refused).
