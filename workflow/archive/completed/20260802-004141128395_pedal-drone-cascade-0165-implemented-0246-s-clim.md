## 2026-08-02 (00:41) — Pedal drone cascade: #0165 implemented, #0246's climb measured and refused at this layer

#0165 IMPLEMENTED. The pedal renderer realised the arpeggio family only, so every gather bar
spun the same three chord tones -- _figure_tones returns exactly [close, mid, peak] and the
role wave cycles those three. A drone bar drawn into the span's pedal_scale_bars now runs a
stepwise diatonic CASCADE instead: the run from the bar's peak down to its anchor, restarting
on the peak whenever it reaches the bottom, tiled across the SAME attack budget the arpeggio
would have taken. wtc_prelude G seed 1000 bar 33 went from "G5 B4 G5 B5 G5 B4" to
"A5 G5 F#5 E5 D5 C5 B4".

Drone bars only, and that is the design rather than a restriction. Over a held pedal the bass
is oblique and is_parallel_perfect_pair excludes oblique motion outright, so the run cannot
make a parallel perfect; over a walking bass it is the classic generator. Both halves ship as
fixtures -- one asserts the cascade against a bass moving with it DOES parallel, the other
that the same cascade over a drone does not. Either alone proves nothing.

The finding's 2026-07-19 skip note predicted "build -> compose -> hit a parallel_perfect, the
first follow-on fault, a way_of_working hard stop". Measured over 54 pieces (three genres,
six keys, three seeds): hard faults unchanged, 23 for prelude_fortspinnung + wtc_prelude and
27 for the pedal genre, exactly the baseline in both. The re-diagnosis was right.

D.pedal.expands is NOT restored to the mined distribution, and the blocker is not the one the
finding records: a DEVICE pedal span is not rendered by figuration_pedal at all --
realize_plan.vm_figure_bars routes every figure_family=="pedal" span to the recipe-driven VM,
which realises F.arpeggio only. base_recipes.yaml now says that instead of its stale claim
that "the shipped pedal renderer realises the arpeggio family only".

#0246: the SURFACE half is what the cascade fixes -- its sharpest complaint, "the last five
bars reduce to three pitches per two-bar unit", was literal. The CLIMB half was built and
reverted the same day, and the reason is worth keeping: letting the drone bars' peak walk UP
the peak menu is a NO-OP on the repro. _seam_safe_open_peak advances the opening peak to the
first rung imperfect against the drone, and over a DOMINANT pedal the 5th is a perfect fifth
and the octave an octave, so the search runs to the 10th -- the menu's top -- and the span
opens at its ceiling. Bars 26-28 measure identical before and after.

So the pedal phase's flatness is not a threading bug: the figure is pinned at the top of a
three-rung ladder by a D013 seam guard that is itself correct. A climb needs a register
vocabulary wider than the ladder, which is a per-bar register TRAJECTORY -- the same absent
planner output #0229 is down to its last route on and #0207's phase 2 needs. Three findings,
three symptoms, one missing mechanism. That convergence is the session's most useful finding.

Ear-gated: the cascade changes notes in every pedal-bearing piece.
