## 2026-09-18 (00:55) — N-voice prelude: design on one path, S0 corpus measurement, and two fixes

The operator asked to extend preludes to 3 and 4 voices. A first attempt layered a middle voice over the
finished two-voice render and was rejected ("the register planner is not 3 & 4 voice ready; bolting on a
3rd voice afterwards is a hack and it'll be worse with 4 voices; you haven't thought through the design
first"). That attempt was reverted, never committed.

DESIGN (docs/Tier3_Design/prelude_voices.md, revision 6). Built by workflows: an understanding pass (five
code readers, two corpus measurers, a verifying critic), a design panel (four competing architectures,
three lens judges, a synthesis, three adversarial critiques), then two revisions under the operator's
rulings. The architecture: the texture is a PLAN OBJECT over seats -- per span each voice is runner,
companion, held or tacet, with the runner's owner schedule planned for every N; the register authority
frames per RANK and solves every companion jointly per chord window (pitch-class allocation, articulation,
contour arcs); the realizer renders all voices in one window loop, the runner frozen, companions placed by
a prioritised conflict-directed search. The operator ruled ONE PATH NOW: no regime forks, N=2 is the
degenerate case with N=2 data, and the two-voice genres move onto it and are re-auditioned (overturning
"prelude.yaml output must not change"). Rulings taken: R9(a) prioritised search; R13 four voices only after
three pass the ear, prelude4 {4/4}; R16(b) arcs + hold exchange + quotes with a stop condition; R7(b)
Bach's measured floor for the middle (the principal keeps #0264's 8 st); R10(a) prelude3 {4/4};
close playability (i) draw only closes two hands can hold; P3 old folders audio-only + a prelude baseline
hearing as S1's referent; R15(a) and R11(iv) keep-the-tiers adopted as defaults.

S0 CORPUS MEASUREMENT (tools/nvoice_corpus.py + 11 miners, data/mined/nvoice/). Populations select by
(catalog, number, ordinal), never by movement id (#0484). Every N=2 band held; at N=3 all but one held.
Two predictions FAILED and were re-read, not tuned: the held-middle downbeat-attack band was BWV 846's
texture alone (fig13 .688 vs fig3 .220), and the seat census refuted "8 st forces k=2" -- under a top
runner the median outer span is 12 and a k=1 principal seats in .750 of windows, while a bass runner does
force k=2 and 8 st seats only .349 of pedal windows. The pre-registered quote test is INCONCLUSIVE (best
attainable p .346), so there is no quote class and the first three-voice audition carries arcs and the hold
exchange only. Also settled: no late halving (turn ratio 1.60), the non-trading class fixed once, no
reversal veto, per-device secondary role tables refused (28 of 37 cells back off), and the finals census
replacing the old tables. Every tool was independently verified; the verifiers' defects were fixed and
re-verified, moving no measured value except one that was wrong (BWV 1011.1, a movement that changes metre
mid-piece, had been read at a single bar length).

FIXES. #0480 was misdiagnosed as a gather defect: the real root is realize_degree.degree_in_key testing
"natural or raised" per degree in one loop, so a raised lower degree won (F in C read as E#, and in a
sharp-named key area the speller refused outright). One definition now, theory.grid_harmony.degree_of_pc,
natural first, asserting instead of defaulting; register.skeleton._root_degree_in_frame reads it too.
Confirmed: the refusing seed composes and engraves with every MIDI note identical, and a clean seed is
byte-identical. Findings #0484 (staged mined slices address pre-rebuild movement ids), #0482 (a retrieved
close too wide for the compass is drawn anyway and loses the seed -- surfaced by the toccata baseline) and
#0483 (six committed bach_finals entries extracted at one bar length from metre-changing movements) filed.

BASELINES for P4 in d:\downloads\serenda\baseline_2026-09-17: prelude 1-5, toccata_prelude 2-5,
prelude_arch 1004/1007/1000/1021, all error-clean, rendered on master.

GATE: 295 targeted tests pass; lawcheck --new-only clean over all 31 branch files; validate.py 448
findings valid; M008 measured directly. NOT YET COMMITTED. Open for the operator: the M008 opt-out marker
on tools/nvoice_corpus.py (a shared library, not a flat statistics script) is a named review gate (E007).
