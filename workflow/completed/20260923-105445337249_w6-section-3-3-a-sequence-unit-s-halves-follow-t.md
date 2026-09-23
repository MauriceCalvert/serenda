## 2026-09-23 (10:54) — W6 section 3.3: a sequence unit's halves follow the model's roots; the carriers carry the octave

Section 3's residue, named by Bob, is fixed and landed.

The corpus: tools/probe_sequence_line_step.py gained a within-bar statistic. In the 4/4 run bars
the two halves are different material (unaligned 55 of 84 inventions, 60 of 74 sinfonias), and
there is no exact same-pitch half anywhere. Ours stammered: one half-bar statement said twice per
unit.

A first design exchanged the voices in the second half of each unit. It was refuted at its
compose: invention C/1000 bar 15 still sounded D4 B3 D4 G4 twice, because a certified carrier's
seat is set by register and diminution ranking, not by the nominal leader. It was reverted.

The root is that the model already has two different half-bar roots (max_root_run=1), and the
line ignored them. Now each statement is transposed to its half-bar's model root
(common.episode_transposition.model_offset): the unit is the statement on each chord, moved as a
whole at one step.

Bob also heard a sawtooth ("at every link both voices fall back a ninth"). A transposed opening
degree wraps, and the certified exchange and the arpeggio seated at the planner's opening_octave.
Both now add episode.render_grids_pitch.octave_carry from the rep's transposition
(_RepSlice.trans). It is 0 at t = 0, so nothing off a sequence moves.

Census (seeds 1, 1000-1019): 18/18, 20/21, 21/21, unchanged. Bob approves the panels: "it climbs,
and means it"; "you clearly hear a pattern moved ... not flogged"; "the best ... it goes". The
residue is a three-unit folded-fifth panel, heard as "a plateau of see-sawing". The episode reads
refuse wholly on the LINK episodes, which are W6's next item.
