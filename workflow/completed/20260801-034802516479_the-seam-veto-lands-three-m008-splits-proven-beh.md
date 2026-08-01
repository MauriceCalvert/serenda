## 2026-08-01 (03:48) — The seam veto lands: three M008 splits proven behaviour-neutral first

#0177 CLOSED: the three M008 splits were done first, then the measured seam veto applied.

The splits are proven behaviour-neutral by a THREE-run A/B of the same 60-point sweep in one
checkout: HEAD parallel_perfect 6, after the SPLITS 6, after the VETO 4. The middle run is the
load-bearing one -- the splits moved nothing, so the -2 belongs to the veto and nothing else.
physical_leap 13, exposed_second 24, cross_relation 11, unprepared_dissonance 31 identical
across all three.

figuration_spun_cell 201 -> 53 (+ rosalia 36, vertical 23, support 33, peer 56)
device_schedule_model 167 -> 66 (+ geometry 71, texture 16, tree 15)
figuration_spun_gesture 96 -> 35 (+ seat 34, bar 28)

The seams are the engine's own: cell TILED vs cell MARCHED (the fork _bar_fig_notes already
dispatches on), the HELD drone vs the MOVING counter-line, WHERE the lines sit vs WHICH octave
one bar lands in, the pipeline's seams vs the geometry every seam re-derives.
figuration_spun_vertical is the third module for the names both halves needed, so neither
sibling imports the other.

lawcheck exit 0 over all 32 files, and again under SERENDA_LAWCHECK_NEW so the new modules are
judged on their own merits rather than falling open on a file git cannot date.

The split surfaced three things worth naming: a DEAD import in figuration_spun_cell
(_nearest_chord_tone, with a docstring sentence asserting it was reused) which is what made
the shrunk module a true leaf; _ROTATION_OFFSETS and _SUPPORT_OFFSETS both spelled (0,2,4),
one concept twice, which would have become a cross-file L002 duplicate had they been split
apart; and a build_spans parameter named key_journey that would have shadowed the geometry
function of the same name at its one call site.

Filed #0230: all four checks of fortspinnung_subject_draw_test have been RED on master,
undocumented -- draw_seatable_subject grew two required keyword-only arguments and its battery
did not follow. It fails in 1.6s, so it is a fast test nobody runs. It guards the re-draw
budget, which is exactly what #0229's proposed reach scoring would lean on.
