## 2026-09-20 (11:38) — S4e: the surface WOVEN -- two strands placed, harmony filling the rest; every seed draws

Operator, 2026-09-20: "do the second one" -- S20.5's second way, model the two window strands plus the
mined arpeggiation. Built. Design and outcome: cello_prelude.md S21. Branch s/cello-soprano, UNCOMMITTED.

THE MEASUREMENT THAT MADE IT BUILDABLE. The filler was the unknown -- 417 of BWV 1007's 654 onset groups
are neither their window's lowest nor its highest -- and it turns out to have almost no freedom. Counting
the seats of an inner chord tone's OWN member strictly between the window's two extremes: exactly ONE,
0.79 to 0.99 of the time (1007 0.883, 1009 0.871). Fix the two strands and the harmony and the pitch
follows; where two seats exist Bach takes the upper 0.79/0.83. So no contour model is needed, and the
"rolling chord" is not free material -- it is what is LEFT once the two voices and the chord are fixed.
Added as `filler_seats` to the voices mine.

THE WEAVE WAS ALREADY MEASURED, in strands.yaml harmony_stated.figure_slots: per SLOT of the figure
window, how often it sounds the bass, how often the top, and the chord function of everything else.
1007's bass owns the downbeat 0.524, its top owns slots 4 and 6 (0.524, 0.451), and slot 3's chord-tone
share collapses to 0.487 -- that is where the passing notes go. Promoted as `weave` into both models,
gated by the model test. Not a fixed slot-to-member map (S2.10): a distribution, drawn per window.

OUTCOME, AND THE PREDICTION HELD EXACTLY. 200/200 seeds draw a surface for BOTH models (1007 656 notes,
1009 1044) against no_line_joins refusing 102/200 at master and 111 after S3i. The failure mode is GONE,
not reduced: nothing has to reach anything. S18.1's hole is dissolved and solo_line_top_reach is deleted
-- a roof that is placed never has to be spanned. BWV 1007 in C passes every new gate.

TWO RESIDUALS ON 1009, both measured. (1) Its bass sounds slot 0 0.455 against a band topping at 0.451 --
0.003 over. A first version was 0.627 against 1007's 0.524 because the clock's PIN forced slot 0 and the
share offered it again: the downbeat counted twice, squeezing the top off a slot it owns 0.238 of. Fixed
-- an unpinned carrying window strikes anywhere but slot 0. (2) Its slot 0 states a chord tone 0.800
against a band from 0.848, and the cause is NOT a coding fault: each chord member has one diatonic step
and may have no seat between two close strands, while the non-chord steps are three and almost always do,
so the draw renormalises onto them. The planned GAP is sometimes too narrow to arpeggiate the harmony.
Needs a corpus measurement (how narrow are Bach's own windows, and what does he state in them) before
anything is changed.

OUTSTANDING: S4d's generator path (solo_line_line, cell_chain, cell_pick, cell_realise, move, seam) is now
unread by the Form though still loaded and tested -- S21.5 makes the family's shapes the GATE and that
gate is not written. Whether to keep those modules is the operator's call, not drift's. No audition.

lawcheck --new-only clean, validate 456, 116 passed / 2 failed across the solo-line gates.
