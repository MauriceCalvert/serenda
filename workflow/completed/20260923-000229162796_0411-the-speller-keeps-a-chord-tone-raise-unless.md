## 2026-09-23 (00:02) — #0411: the speller keeps a chord-tone raise unless it is a leading tone that does not lead

The speller change carried from the drain handoff is settled and lands (#0411). `_revert_augmented_seconds` keeps a raise that is a CHORD TONE of its slot unless it is that chord's LEADING TONE (a dominant triad's major third, a diminished triad's root) and does not LEAD -- its line's next pitch is not the semitone above. `spell_lines` runs suppression and cascade to a FIXPOINT; the repeat passes read the other voices only.

It took three builds, each against a fault Bob or the checker named:
- v1, every chord tone exempt: Bob refused sinfonia Am/1000 bar 16's unresolved D#5 ("points at E and is then dropped").
- v2, the ascent only, plus a fixpoint: reverted G/1005 bar 36's D5, the ROOT of V/bIII (a lowered 7th in the sharp-only encoding, B-D a third, not an augmented second), so the chord's root went unstated.
- v3, and v3.1 with repeat passes cross-voice only: the fixpoint had deleted C/1000 bar 21's resolving C#3, and bar 16's D#5 still escaped across a span boundary.
- v3.2: a leading tone must lead.

Against master over sinfonia C/1000, C/1002, Am/1000 and duetto G/1005, G/1007, C/1000: 4 of 4,068 notes move, each a named repair:
- Am/1000 bar 10's D#5 (Bob: "convincing");
- G/1005 bar 36's V/bIII root (its cross_relation gone, 2 warnings -> 1);
- duetto C/1000 bar 32's C5 (a cross_relation gone, 4 -> 3). Bob, blind, on bars 31-33: PASS, "the C has to be natural because the bass C4 is tied across the barline".

All six pieces 0 errors. E011's listener exception applies. Seven speller fixtures, each failing on master or on v1. The dead `_naturals_by_slot` is deleted. #0411 records the builds, the station-plan diagnosis and the freeze/collision root, both previously only in a chat log. continue_code_drain.md section 6 marks the G/1005 cross_relation and the G/1007 error resolved.
