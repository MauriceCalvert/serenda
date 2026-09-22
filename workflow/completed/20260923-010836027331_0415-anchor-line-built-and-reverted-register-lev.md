## 2026-09-23 (01:08) — #0415 anchor line built and reverted -- register lever 5.00 to 3.00, moving peer drops the root under a fifth

#0415, operator ruling 2026-09-22 "re-voice the figure's anchor": designed, predicted in writing, built once, composed once, REVERTED on a hard stop. Build preserved at 30c4174ff.

RULE. Octave unchanged (figure_register_trajectory; the DP never sees the figure). Bass figure and spun_parallel keep the root. An upper figure opens on the third, the fifth below or the fifth above its seated root, never the root, in compass; key = not the previous opening, not the one two bars back, nearest the previous opening, nearest the ear-tuned third.

MEASURED, 14 prelude seeds (C/1 C/2 C/3 Bb/4 G/5 Eb/6, C/11-18), --workers 1, base master 4834937bd. Errors 0 -> 0. Upper-figure bar-opening move median 5.00 -> 3.00 (predicted 3.00). Centre move 3.67 -> 3.17 (Bach 2.46). Literal pairs both voices 74 -> 59 (predicted 40-55, missed). Lowest downbeat voice on the root 0.839 -> 0.567 (predicted 0.82-0.85): HARD STOP. Warnings 40 -> 50 (chord_not_stated +10, one unrooted_arrival). 30.56% of notes moved.

ROOT. The moving peer (spun_dialogue) ranks its pinned downbeat (cons, clear, root, ...): under a figure opening on the fifth the root is a perfect fifth and loses to any imperfect interval, a non-chord tone if need be (Bb/4 bar 4: F5 over A2 under B-flat). Peer on the root 0/88 under a fifth, 133/141 under a third; the held families keep it (7/7, 11/14). The 2026-08-05 mechanism one member over. Bob not asked: the stop fired before the ear gate.

NEXT is a second-voice decision: the pinned root must outrank a PERFECT consonance with the figure (only a dissonance above it). Near byte-identical at master; ear-gated for the bare downbeat fifth it buys.

LANDED: tools/probe_bar_repeats.py (the census, both voices, reproduces f0404base's 16); the false "a marching bar never repeats" corrected in planner_authority.md S12.2 and develop_schedule.py (C/1 bars 1/5 both descend and identical, bars 25/26 both ascend, adjacent, identical); register_authority.md S2 and continue_code_drain.md item 5 record the build; #0415 dated section. No finding filed; #0415 stays open.
