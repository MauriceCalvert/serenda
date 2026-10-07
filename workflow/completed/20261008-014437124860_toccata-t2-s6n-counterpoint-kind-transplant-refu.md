## 2026-10-08 (01:44) — Toccata T2 S6n: counterpoint kind, transplant refused, dissonance and resolution fixes; _t2n released

Toccata T2, S6l.20 + S6n (docs/Tier3_Design/toccata.md), on his "too many sedate sections ... the majority must be intense, intricate counterpoint", "intricate is the key idea", "hard to play".

- S6l.20: parallels into a strike visible to the ranking (chordal_cost._joins); body parallels 20 -> 16 over four seeds.
- S6n study (toccata_t2_study intricate): 2+ figured places a half bar -- Bach's fast 4/4 sections 0.52-0.92, ours 0.31-0.43.
- S6n: COUNTER kind from 529 fast cells (IMIT/FUGUE/CONCERTO half bars, 2+ lines figured); one sedate idea a body; sprints one bar.
- S6n.4: the transplant (one-chord, role-bound, triad-only cells) REFUSED at the wall: 7 cells, 12 holds; the chordal search cannot carry fugal half bars whole (Bach's chord a beat, sevenths). Kept: the why-trace (planner/chordal_why), the greedy one-strike lookahead, a fresh COUNTER variant.
- S6n.5: a cell whose top cannot be played yields to its kind's next (sectional_chordal._playable); _resolves reads the first SOUNDED note; dissonant() reads the slot's own chord -- a tritone over a major root had passed as a diminished fifth (Bob's BLOCKER on C/1000 b17-18, an S6i.4 error).

t2s6l26: errors 0; intricacy D 0.60, C 0.38, Dm 0.56, Gm 0.44 (mean 0.37 -> 0.50); Bob no BLOCKER on all four; released _t2n. Bob still hears a third intense, two-fifths sedate: the body is an Adagio at heart. The lever is the toccata's FUGUE (T3) or COUNTER on the counterpoint engine -- his call.
