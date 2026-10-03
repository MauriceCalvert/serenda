## 2026-10-03 (17:11) — woven episodes draw their sequence step, the march follows the plan (ON MASTER 32a30361b; Bob 0/3 name the ladder)

Woven episodes each DRAW their sequence step, and the weave's march FOLLOWS the plan (plan step 3 of
nvoice_remaining; Bob: "every episode is the same downhill ladder" organ C 5, "the see-saw episode figure" fugue4,
"goes round in circles" trio G 1). Design + record: output\episodes\design_episode_types.md (worktree nvoice-remaining).

Root: the weave never read the plan's episodes -- every gap was marched a diatonic step per half bar, the direction the
half bar's parity (`weaver_search`), over a grid planned for another progression whose raises the weave then sounds.

Corpus (tools/mine_episode_sequences.py -> data/mined/nvoice/episode_sequences, canonical.db tHarmony): sequence runs
in the WTC four-voice fugues / organ trios / trio sonatas: the falling fifth is the commonest half-bar run (37-50%),
and a run's step repeats in the next run 15-29% of the time at the bar.

Built (genre key `episode_sequences`: fugue4 wtc4, organ_trio organ_trios, trio_sonata trio_sonatas; sinfonia none):
`planner.episode_sequence_draw` -- every same-key episode a SEQUENCE, its step one of four register-safe types (folded
fifth or step, each way; thirds not drawn), weighted by the slice's bar runs, never the previous episode's, a step
only within the drift cap; `progression_planner` builds it with `sequence_progression` (a delivering link keeps its
dominant close); `weave.weave_march_plan` -- a march chunk inside a sequenced episode takes its copy levels from the
grid's planned roots (folded register-neutrally), the model table certified at those levels (`sequence_models_at`,
memoised), the parity table RANKED after as the backstop; `WovenBody.marches` records which, logged per piece. One
critique round (no FATAL; majors folded: one walker -- the type drawn into the plan's progression, the weave
following it; a ranked backstop, never strict; thirds dropped).

Measured (built tree): every seed 0 errors (fugue4 C 1-2, Dm 3; organ trio C 5, C 3; trio sonata G 1, F 5, C 2);
78-93% of march chunks take the plan's levels (the rest the parity backstop); notes moved fugue4 C 1 38%, trio G 1
37%, organ C 5 53%; each piece's episodes differ step to step (fugue4 C 1: -3 +3 -3 -1 +3 +1 -3). Sinfonia C 1 and
Am 2 byte-identical (.note/.mid/.human.mid) to HEAD. ON MASTER 32a30361b.

Bob (blind, bob3: H6 fugue4 C 1, N9 trio G 1, L4 organ C 5), all NOT FIT on inherited faults; the ladder / see-saw /
circles fault named in 0 of 3 (prediction: not in >= 2 of 3 -- MET); no new march-born fault class: N9 "the episodes
work ... bars 5-7 a rising stepwise sequence ... correct and both carry the piece"; H6 "not fit, but only narrowly"
(the stuck middle, bar 32-33 octaves, the bass flickering between players 3 and 4 -- inherited, 25 flips before vs 23
after); L4's top fault, the pedal's neighbour-note rock against a treble scale in the episodes, is the same cell pair
the baseline marched (bars 5, 6, 19, 20, 32 rock before too) -- the march's material, not its levels. Carried for the
episode material's owner: an episode cell pair whose bass cell rocks a step under a running scale is dissonant at
every level; the dominant_prep episode now drawn as a sequence (trio G 1 bars 31-32 "tread water", medium).
