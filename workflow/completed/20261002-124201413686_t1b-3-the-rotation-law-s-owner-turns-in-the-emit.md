## 2026-10-02 (12:42) — T1b.3: the rotation law's owner turns in the emitter; trio census 24/24

Lane C, T1 (nvoice_parts.md S4.2; design output/nvoice_parts/t1/design.md S15). Dark.

Under `lead_strategy: rotation` the imitative owner-turn emitter (`planner/entry_rotation_turns.py`) now emits the
rotation LAW's turns instead of one per entry: an exposition entry closer than two bars to its predecessor is an
answer inside the turn (`rotation_law.exposition_turns`), an episode keeps the current owner (a one-bar exchange is
an answer; woven episodes are labels, F13), and the hard every-part guarantee replaces the entry-turn coverage
check. Off `rotation` the emission is unchanged. `tools/nvoice_plan_read.plan_read` gains a `scoring_hook` seam (a
census on a formation no consort binds yet); new `tools/t1_trio_census.py`.

Tests: the guarantee fixture rewritten (exposition entries carry cause `exposition`, a starving development refuses
parts [1, 2]); new fixture for the answer rule + episode-keeps-owner; `a_entry_spec` takes `cause`. Targeted tests
141 passed.

Q1 N2,I,X,DA,CN,B,CS,SD (master src vs branch src, same checkout): 518 identical, none differ; the 11 refusals
identical before and after (inherited, same as T1b.2's base).

Census, 24 trio seeds (sinfonia + rotation, trio_sonata in memory, wind_trio instruments): 24 planned, 0 refused
(predicted <= 2), every part a 2+ bar turn in 24/24, no 1-bar turn, 1.5 lead changes / 10 bars (Bach 4.0), lead
share p0 .37 p1 .29 p2 .34, an exact A-B-C cycle in every seed (O7, his). Record:
output/nvoice_parts/t1/census.md.
