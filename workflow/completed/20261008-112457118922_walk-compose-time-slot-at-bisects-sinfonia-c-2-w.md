## 2026-10-08 (11:24) — walk compose time: slot_at bisects (sinfonia C 2 walk 142 -> 103 s, every note unchanged); pre-select and symmetries measured

His ask: a vastly more efficient walk. Measured read-only on fugue4 C 1 and sinfonia C 2 (design_fortspinnung.md S8.14.14): a pre-select of the runs (refused: changes nearly every episode for ~2x, saves none of pass 0), bass-blind-first (already the engine; the AND is a fraction of pass 1), a model bar copied (Bach copies two laps, not more), the run tables' octave/transposition symmetries (octave 8.2x / 2.8x, partly harvested already; transposition 0% / 35%, dropped).

Built: theory.grid_harmony.slot_at bisects HarmonicGrid.starts (the grid's ascending, non-overlapping slots now asserted at construction). It was a front-to-back Fraction scan, 727k calls from the spelling, 68% of sinfonia C 2's pass 0. Fixture tests/grid_slot_at_test.py (8 checks, refusals included). Proof: 104/104 episode digests identical to dry5 on the twelve captures, four confirming composes' .note byte-identical to compose5, 0 errors. sinfonia C 2's walk 142 -> 103 s (compose 321 -> 289 s); summed episode time 1012 -> 843 s.

Next: Fraction is 55% of the walk after the cure (own time 39-41%, isinstance 15-17%); hottest site the checker's timeline. Handed to the ticks session (ticks_duration.md): raw tick ints in the hot loops, profile-led.
