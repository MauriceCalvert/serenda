## 2026-11-16 (16:17) — The arch's second voice develops; the peer grid reads the figure's levels

The arch's second voice develops; the peer grid reads the figure's levels. s/prelude-arch-harmony, uncommitted.
Design and measurements: docs/Tier3_Design/prelude_voices.md S14.

His ear: C/1002 good, Dm/1003 "keeps repeating the same idea ad nauseum, just changing hands". Measured: the figure
never varies in either; the second voice does -- C/1002's became a counter-melody by a lucky per-piece draw (density
1.48x the median, 4/4); three of four seeds plod. In 2/2 the peer's grid (`spun_peer_grid.figure_grid`) read the
notated levels (minim beat, crotchet subdivision) and dropped every drawn 8th (Dm/1003 bar 17 drew 7 slots, sounded
3), though his 2/2 Andante (half = 32) moves at 4/4's pace.

Built: `grid_levels` -- the grid's beat and subdivision are four and two figure values where finer than the notated
level and dividing it (4/4, 3/4, 6/8 unchanged; 2/2 at 16ths gains the 8th). Shared with prelude (his choice). The
arch floors its peer level at its rising shape's Bach source (`PeerRhythmTable.rising_curves`,
`stamp_peer_grammar(floor_level=True)`); a draw above it is kept. Reading the absolute curve outright would have
tamed C/1002, so the floor.

Earlier this turn (kept, uncommitted): the journey mine now measures how key-area arrivals are approached --
75 of 539 (13.9%) by the incoming applied dominant (`analysis/harmony/journey_approach.py`,
data/mined/preludes and motion_preludes prelude_journey.yaml, `JourneyVocabulary.applied_arrival_share`). The
oblique-arrival draw built on it was reverted: it would have silenced C/1002's only key change.

Confirms, 0 ERRORs: C/1002 unchanged; Dm/1003 spin 8ths 0% -> 43%; Am/1001 floor 0.167 -> 0.5; C/1000 floor
0.571 -> 1.0, second voice 3.1 -> 6.6 a bar. Bob: no BLOCKER on Dm/1003 or C/1000; both name the clockwork three-bar
texture trade (SPIN_SWAP_BARS, his 2026-08-19 tuning) and an unchanging figure as what remains. Renders in
d:\downloads\serenda\prelude_arch_develop\.
Tests: 561 spun/peer/prelude tests pass, new peer_development_test, journey_vocabulary/mine tests; lawcheck clean.
prelude's 2/2 pieces not composed. Full suite not run.
