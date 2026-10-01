## 2026-10-02 (00:18) — BR.1b -- the comma on one seat (cure C), the arch one arc, the six review fixes

BR.1b fixes BR.1 forward. The overnight decisions (2026-10-01, on the session's recommendation; his veto stands) were: fix forward, not revert; the arch is one arc.

1. The comma on one seat (nvoice_parts.md item 219).
   - The first cure moved BR.1's two-seat join to P: W's seat restated in V's coordinates. Bob, reading blind, refused it ("bar 10: the figure trips and falls", Eb5 -> D4 inside one harmony). Chaz found no genuine Bach precedent; his verdict is br1b/chaz/chaz.md.
   - What was built is Chaz's cure (C). The plan admits an upper runner's comma only where the comma walk's opening at V's planned seat IS the leading tone at W's (planner/phrase_breath_one_seat.py). The opening is the first non-root anchor of the rotation onto V's third. Otherwise the phrase end breathes plain, and the plan line prints "(no comma: ...)".
   - It is never a comma on the voice-led texture.
   - fill 1's upper_into asserts the one seat.
   - assert_seated refuses an upper runner's approach that leaps an octave its cell never writes.
   - Effect: prelude_drawn_7 b11 becomes plain, bar 10 is back to its pre-BR notes, and commas go from 5 to 4.

2. The arch breathes nowhere (item 220). arch_phrase_ends and the head / seam / spin_end kinds are deleted. Every arch .note is byte-identical to pre-BR.1.

3. The six review fixes (item 221):
   - trace facts (D003): BreathTouch.slowed / opening and the breath:carry mark
   - the parallel shadow keeps its own octave only (L025)
   - the thinning settle lands on the third
   - a held upper family steps into its strike at source
   - spun_lines_test reads the genre roster (M010)
   - admitting: the leading tone is ranked by the family's ranker

Gate:
- 2960 targeted tests pass. lawcheck --new-only is clean, M008 is within caps, validate is OK.
- Mirror (58 jobs): moves exactly as predicted (br1b/prediction.md revision 2). Only prelude_drawn_7 moves (b10-11). The 25 arches equal pre-BR.1.
- Q1 D:\q1\br1b_after (all sets, --performed) vs D:\q1\br1_before: br1b_diff has 0 hard stops, and br1b_seven (prelude_drawn_7) has 0. The failing sets are the same pre-existing 11. D/23 organ is identical to BR.1.
- Bob spot checks:
  - prelude_drawn_7 (final): FIT. He credits both breaths: "subtle, not a full stop".
  - prelude_drawn_2: FIT. He credits the b15 breath.
  - praeludium_drawn_2: NOT FIT, on inherited faults only.
- Chaz: every fault named is INHERITED, RULED or BACH-PRECEDENT. The gate passes.

The record is in serenda-wt\nvoice-parts\output\nvoice_parts\br\br1b\.
