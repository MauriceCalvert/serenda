## 2026-10-07 (19:13) — toccata T2: S6l -- the 903 recitative as a sixth kind; walker doubling, tritone suspension, split stammer fixed; the search bounded

Toccata T2 (docs/Tier3_Design/toccata.md S6l), worktree serenda-wt\toccata-t2. His word: "commit it, then do the
903 recitative"; then /goal unattended, Bob as the ear.

Study (`toccata_t2_study.py recit`): 903/1's Recitativ (b49-62, 69-75; a played file read on the 32nd grid, rolled
chords as strikes) is a lone line (0.66 single notes) with a thick 5-8-note chord every two bars, moving by step 0.60,
renewing its rhythm in 40 of 51 half bars.

Built: RECIT, a sixth kind -- its own vocabulary (`recit_cells` in t2.yaml, 903's half bars; a lone declamation read
as the line over its held chord; 15 cells), speed FREE, a fresh cell every half bar (no cycle, no fragment), a return
replaying its first half bars. Fixes found on the way, each by its cause:
- the walker doubling the top line in octaves (C/1000 BLOCKER b12; D/1004 alto shadowing): `chordal_cost._doubling`;
- the search ran over an hour: one budget for the body, and past it a dead end ends the attempt
  (`chordal_search._search`); where the dead strike is held already, the nearest earlier cell falls back;
- a 9-8 suspension a tritone from the top (C/1000 BLOCKER b14-15): `chordal_cost._tritone_held` (a cost);
- SPLIT's 32nd landed on the next note and re-struck it (Bob's stammer, 3/3): toward a step it turns away.

Composes (output/toccata/t2s6l5, compose+render in one pass): 0 errors on all four. Bob: no BLOCKER on D/1004,
Dm/1002, Gm/1005 -- released `_t2l` to downloads; C/1000 two BLOCKERs (b8 false relation, b14-15 tritone), its last
attempt greedy from strike 1 -- recorded, not released (one failed attempt at the wall: the bounded search's quality).
Carried: inner-part collisions, held-fallback stalls, the top's mined re-strikes, consecutive perfects. Gate: toccata_*
+ cell_derivations green; lawcheck clean; M008 measured; validate OK.
