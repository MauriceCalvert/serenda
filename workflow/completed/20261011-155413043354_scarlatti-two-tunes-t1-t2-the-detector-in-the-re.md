## 2026-10-11 (15:54) — scarlatti two tunes T1+T2: the detector in the repo and the right-hand two-tune fill

scarlatti two tunes (docs/Tier3_Design/scarlatti_two_tunes.md), T1 + T2.

The operator heard what makes Scarlatti sound like Scarlatti: one hand playing two interleaved tunes -- a zigzag
whose even and odd notes are two tunes, one above the other, moving together. Rules and thresholds from his ear
(2026-10-11): notes alone in the hand, not a disguised trill, long enough for the spacing (3rd 10 notes ... 6th+ 5),
counted over a topic with its restatements. Validated by a hand-written audition: "instantly scarlatti".

T1 -- the analysis in the repo: src/analysis/style/two_tune_{runs,topics,rules,segments,measures}.py,
common/two_tune_separation.py, tools/scarlatti_two_tunes.py (the study), three new scorecard measures. 294
qualifying right-hand topics in 55 sonatas; his ear 51/63 bars, both rejections out. Ours: 0 on all three, OUT.

T2 -- the fill: common/domain_two_tune.py (TwoTuneBar, two_tune_faults), FigurePlan.two_tunes,
surface/two_tune_{fill,pairs}.py, the hook in melody_fill.fill_line (landing and chord-tone helpers moved out
unchanged to stay under M008). Each rule's notes tested exactly; no topic planned -> C/1, Am/2 byte-identical.

T3 (the draw, the mined table) is written, not yet committed: its miner waits on the machine lock.
