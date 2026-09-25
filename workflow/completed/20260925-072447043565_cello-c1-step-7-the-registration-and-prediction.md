## 2026-09-25 (07:24) — Cello C1 step 7: the registration and prediction, before any compose

Commit 7 of the cello rewrite (docs/Tier3_Design/cello_prelude_passage.md S7.15): the registration, run from the
built code before any note of a registered pair exists (no compose, no seeded walk). The predictions were written
first (scratchpad c1/prediction.txt).

- Pre-registration from the L1 Frame draw lines alone (seeds 1000-1039): F minor 1006, F-sharp minor 1002,
  E major 1002, E-flat major 1012; alternates F-sharp major 1002, A-flat major 1012, G-sharp minor 1002. All nine
  combinations' lowest seeds equal S7.13's.
- Placements through the resolved brief and cello_solo scoring (plan_spine's own trace, stopped before
  build_spans): Fm #6 (5 skipped), F#m #1, E #181 (147 skipped), Eb #1; T, D, apex, pins and walkers, root paths,
  walks and realisations all S7.13's / S7.12's.
- Fixed bars by an exact surface DP (every realisation, bar_surface): the set and every note equal S7.13's list
  and the expectation file; the summits spelled by spell_line equal S7.5's emitted bars.
- Landmark lists from the committed tool on the placement's fixed roles: F minor none; F-sharp minor 2 (1012/1);
  E 1 (1012/1 22-29); E-flat 4 (1010/1); the alternates none. Committed as a parseable yaml block with the exact
  CLI lines commit 8 must see.
- One clarification recorded, not a stop: S7.13's Range column is T-apex; in both minor pieces M1's last bar can
  sound a whole tone below T (D#2 at bar 10, E2 at bar 9; 11,130 of 32,648 realisations each), the +12 floor step
  S7.12's probe already measured.
- The prediction (credits a-i, 26-29 of 31, the eleven ranked faults) quoted verbatim, unchanged.
