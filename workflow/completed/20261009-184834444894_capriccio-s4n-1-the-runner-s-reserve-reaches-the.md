## 2026-10-09 (18:48) — capriccio S4n.1: the runner's reserve reaches the tones its heads need; S4o recorded, not landed

toccata_implement.md S4n.1 and S4o.

S4n.1 (the capriccio-s6t session's report): with S4n's one-note reserve, capriccio_work Gm/1005 on the arioso branch
refused at the approach (BWV 916/2), "no runner over the inner parts passes the HARD checks". At its last strike (a
whole bar, four runner heads) the tenor B-flat3 sat in the right hand, so the runner was held at or under B-flat4. The
band 64-70 holds two triad tones, and a runner head must differ from the two before it. S4n reserved the runner's
SPAN but not its HEADS; the old second key had kept the tenor in the left hand by accident. Fix: the reserve (now
planner/support_reserve.py, split at M008) holds one note at the highest of floor, room and the min(heads, 3)-th triad
tone at or above the floor; the heads are counted from the plan before the inner parts
(support_beats.heads_per_strike, the runner's own rule). Exact pruning. Screen: the arioso tip with the fix composes
(tenor back on B-flat2, errors 0); G/1006, C/1002, Dm/1000, D/1004 on master byte-identical (nothing moves). Test with
its must-reject.

S4o (built, NOT landed): C/1002's fugue on the default consort refuses since S4j (bisected to e52104ce1): the joint
exposition seat spreads four parts beyond one player's two hands and the weave vetoes them (reach 26% -> 52% of
blocks). Ranking the hands first in the joint seat composed it, errors 0, every other piece byte-identical, but Bob
named a NEW BLOCKER in the moved bars (b6, struck seconds as the inner part is pulled up to the top). Not landed,
branch deleted, recorded: four parts at Bach's width do not fit two hands, a design question.
