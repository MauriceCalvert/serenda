## 2026-10-07 (16:28) — toccata T2: S6i.5 wrong-note rules, E012 recompose -- C/1000, Dm/1002, Gm/1005 released; D/1004 refused (inner parts wall); greedy by whole cost

Toccata T2 (docs/Tier3_Design/toccata.md S6i.5-S6i.6), worktree serenda-wt\toccata-t2, uncommitted.

S6i.5 written: Bob's two BLOCKERs on the S6i pieces (Dm/1002 b18 a dissonance entered and left by skip; D/1004 b12-13
a bass seventh left by a tritone) share one cause -- a cell line realised by exact intervals over a harmony it was not
written on -- and are hard by S6f.2's passing-tone ruling: chordal_figure.unresolved / resolvable,
chordal_suspend._resolves, chordal_bass._lands. The top's stammer (re-striking its line's last note) is a cost.

E012 recompose (one process a seed): D/1004 + C/1000 (--affect Majestaet), Dm/1002, Gm/1005. 0 errors on all four;
the S6i.5 BLOCKER kinds do not recur. Rhythm in Bach's bands except D/1004 TOGETHER 0.40 (5 half bars fall back to
the held chord). Bob: C/1000, Dm/1002, Gm/1005 no BLOCKER; D/1004 BLOCKER b22-23 (the top line sinks under the
alto's re-struck D5, both strike it for a bar).

One attempt at it: past its budget the search took the FIRST passing choice by its own cost, never the checker's
warnings (against S6i.3's "cheapest choice that passes" and the best-ranked ruling). Fixed (chordal_search._priced:
greedy keeps the cheapest by whole cost of the first BRANCH that pass; the trace names the greedy strike and the half
bars held; test added). Prediction refuted for D/1004: it never goes greedy and is byte-identical (so is C/1000);
Dm/1002 moves 7.5%, Gm/1005 9.9% -- Bob re-read both, no BLOCKER. D/1004's wall is the inner parts holding heads the
cell lines were never planned around: recorded, NOT released, the next round.

Released + rendered to d:\downloads\serenda\toccata_{C_1000,Dm_1002,Gm_1005}_t2i (notes byte-identical to the reads).

Recurring FLAW causes (next round): (1) the middle treads water 3/3 -- idea_plan._draw counts an idea NEW by its
(top, bass) onsets and prefers the other figured line, but the cycle already plays the answer (lines swapped), so
idea 2 is heard as idea 1's answer (Gm/1005 literally); (2) inner parts are filler 3/3; (3) two parts on one key 4/4,
same root as (2). Gate: toccata_* 92 green; lawcheck clean; M008 measured; validate OK.
