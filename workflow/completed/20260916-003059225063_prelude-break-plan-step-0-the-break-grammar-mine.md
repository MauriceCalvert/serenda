## 2026-09-16 (00:30) — Prelude break plan step 0: the break-grammar mine -- far-point anchor refuted, placement re-based on mined crest position

Step 0 of docs/Tier3_Design/prelude_break_plan.md (§5.2). New: tools/mine_prelude_break.py (IO shell,
M008 opt-out) over a pure core src/analysis/form/break_{windows,events,contract,grammar_report}.py, tests
tests/break_grammar_mine_test.py (18, every classifier with a must-reject fixture); output
data/mined/{motion_preludes,preludes}/break_grammar.yaml (per-piece rows beside pooled rates).

Definitions: 4-bar windows from bar 1, closing window dropped; window currency = fastest duration
class carrying >= 10 % of onsets (the digest's single-shortest-duration made a grace note a 64th
window); events swell (>= 1.25x opening density), migration (treble-led opening, later bass-heavier
window), loosening (homorhythm falls >= 0.25), seam (last body window bass >= 1.6x median), staircase
(a SUSTAINED gear-up); contract from the opening window (treble:bass, bass leap share, bass running
share) in four bins incl. slow_bass (846's rung 0); clock = tHarmony rows/bar, half_bar above 1.5.

PREDICTION (written first): >= 12/16 event pieces crest at the far point; 92-piece ordering = the 20's.
OUTCOME: first half FIRED -- 14 of 20 carry an event, 5 crest at the engine-metric far point (4 by
key-signature distance, 8 at the last excursion before the home return). Second half HELD -- 91 pieces:
swell 49 / migration 45 / staircase 27 / loosening 17 / seam 9 / flat 18 vs the 20's 6/7/1/4/2/6. Full
stop applied to the placement rule; re-analysis: each kind crests at a characteristic span fraction,
stable across both populations (migration median 0.41/0.28 -- FIRST half, refuting A2's "at the far
point"; swell 0.55/0.54; staircase 0.58/0.63; loosening 0.66/0.62; seam 0.87/0.89). §5.1 amended:
placement = the kind's mined crest position snapped to the nearest block seam / phase boundary.

Also measured: 850 fixed_leaping_bass, 865 interlocked, 856/860 swap_dialogue, 846 slow_bass (the
classifier reproduces the dossier); clock half_bar in 17/20 (B3 is the majority case); busy-share
X2/df 5.63 (20) / 7.95 (91) on the lower-busier class -> decision 4's condition MET, the migration
contract is lifted. 856's "32nd climax" is ten notes under the floor: one sustained gear-up, not three.

Next: B1a, the toccata-prelude line (spun_leapbass on spun_gesture's second_voice seam), prelude
byte-identical. Worktree serenda-wt\prelude-break-build (s/prelude-break-build).
