## 2026-10-09 (22:07) — Capriccio S6v: the arioso's accompaniment walks

Capriccio S6v (docs/Tier3_Design/toccata.md S6v): the arioso's accompaniment, S6t.1's cause C, taken unattended.

Study: Bach's accompanying parts attack at the half bar's second beat in 0.51-0.67 of part-half-bars (910/1, 913/1, 916/2, 911/1), mostly by step or repeat. Ours: D/1010 0.09, C 0.12, Dm 0.15; Gm 0.47. Cause: the arioso's inner line is its sigh cell's; 911/1's two sigh cells carry inner lines leaping a sixth/seventh/octave (two parts read as one), never walkable, so no inner part ever walked. 916/2's carry playable lines.

Built: planner/arioso_accompaniment.py -- where the sigh's own inner line is none an inner part plays (a move beyond a major third), each stretch draws an inner line from the vocabulary's 17 playable ones (23 by count; a re-strike at the beat commonest) by Bach's counts, never the stretch before's, on its own stream. Composed: accompaniment 0.52-0.54 -> 0.68-0.70 attacks a beat a part on D, C, Dm; Gm byte-identical.

Follow-on fault (hard stop), root-caused: Bob's BLOCKER on C/1000 b10-11, the walker and the quarter appoggiatura falling together in sevenths -- each line admitted alone against the chord (S6s.9's mechanism). Fixed at that cause: planner/chordal_cost_arioso.parallel_seconds, a cost (arioso only) for the walker and the top moving together from a second or seventh into another; the arioso's costs split out of chordal_cost (M008). Recomposed: C's b10-11 gone, pairs back to the BEFORE's level, C's held 2 -> 0; errors 0.

Bob: C no BLOCKER; Gm no BLOCKER (arioso not among his faults); D (first compose) arioso "busy and pleasant, but formulaic". Fugue BLOCKERs/FLAWs inherited (byte-identical to master). Delivered d:/downloads/serenda/capriccio_work_{D_1010,Gm_1005}_s6v. Left: the arioso's shape (register path), a stage of its own.
