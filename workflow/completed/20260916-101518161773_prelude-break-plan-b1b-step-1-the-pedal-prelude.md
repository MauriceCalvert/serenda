## 2026-09-16 (10:15) — Prelude break plan B1b step 1: the pedal-prelude line opens on its figure over a held tonic

Built B1b step 1 of docs/Tier3_Design/prelude_break_plan.md (the pedal-prelude line), after re-analysing
the design's "D.pedal as-is" wording against the corpus before any code. The motion slice's five
tonic-pedal openings (BWV 846, 860, 861, 872, 865, read from data/mined/motion_preludes/decorated) all
run the piece's OWN figure over the tonic from bar 1, the tonic held 2-4 bars, every bar-level chord
keeping it. The engine's D.pedal is a VM gather: generic F.arpeggio (not the figure), a holder drawn
walk 93%, a close-funnel on its last bar, unconstrained roots, swell-eligible; forcing the walk to start
on it also inherits a successor row that skips the ground 2 seeds in 5.

Built: data/genres/pedal_prelude.yaml (prelude.yaml + contract interlocked_bass_engine); base recipe
D.pedal.tonic (state spin of F.subject over {op: pedal, degree: 1}, spun_pedal, span 3 read from the five
openings); device_schedule_contract.with_opening_pedal prepends it after the walk and the gather decide
as the prelude seed does; realizer/spun_pedal.py (one pitch struck per strong beat, own side of the
figure, refuses a slot without the pedal pc); planner held-degree walk + close filter
(harmonic_grammar.roots_without, phrase_plan `held`); composition_model/device_schedule_pedal.py
(held bars, pedal blocks); swell_block exempts pedal blocks; applied-dominant/pivot skip spun_pedal;
SELF_CARRYING_CONTRACTS so the pedal line (body = swap dialogue) is never flat. Tests for every guard
with reject fixtures; guide, readmes, design doc.

Confirming compose (re-gated after rebasing onto master da1806fe): prelude seeds 1-5 byte-identical
(.note/.mid/.trace) with and without the change; pedal_prelude Bb/1 F/2 Bb/3 Bb/4 Eb/5 at 0 errors,
every written prediction held (walk = prelude walk with D.pedal.tonic first; bars 1-3 one tonic bass
pitch on strong beats; roots only I/IV/vi; swap from bar 4; no swell on the pedal). Targeted tests 132
green; lawcheck --new-only clean. Delivered d:\downloads\serenda\pedal_preludes.

Bob blind panel 0/5 FIT. Carriers shared with prelude (peer smearing, no interior arrival #0404, the
close #0407/#0399, parallel-sixth sequence, bass shadowing). On the opening: Bb/4 "established
convincingly over the pedal", F/2 "opens cleanly"; Bb/1, Bb/3, Eb/5 "bar 3 is a copy of bar 1".
Chaz: the I-x-I walk over the pedal re-seats the state figure identically; measured, prelude itself
replays whole bars 1-3 times a piece, so the cause is the spun engine's returning-root replay. Filed
#0415 (distinct chords inside the pedal cannot fill 4 bars; the corpus's answer is a figure that
travels across bars). Residue in workflow/todo.md. Noted: master's #0346 moved prelude seeds 1/2/3/5
in their last two bars since the operator's preludes2 audition.
