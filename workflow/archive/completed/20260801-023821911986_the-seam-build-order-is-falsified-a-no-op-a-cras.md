## 2026-08-01 (02:38) — The seam build order is falsified: a no-op, a crash, and one real veto

Built the coupled #0175 + #0177 + #0187 seam change, measured it, and the measurement
FALSIFIED two thirds of the settled build order. All three surprises were found BEFORE the
corresponding code was written, so no tweak-and-recompose loop was entered.

#0175's cross-span carry is refuted. At ALL EIGHT voice-0 physical_leap seams the opening
bar's k_range is [0,0] -- the drawn bar spans 17-22 st inside a 36-st compass and the seat
centres it -- so the carry is a provable no-op exactly where the fault is. Where it CAN act
there is no fault, and on 1007/C it would drop the bar-19-21 span's close from 54 to ~42 and
WIDEN the faulting seam from 27 st to ~39. A predicted regression on the flagship seed.
And the root cause the finding never named: on 1007/C and 9/Am the deep close is produced BY
the within-span thread that landed FOR #0175 in July -- it shifts the span's last bar down to
close a 10-st intra-span seam and thereby manufactures the 26-27 st leap at the next boundary.

#0187's draw-time gate is infeasible: enumerating every kopfmotiv candidate over all 60 sweep
points, the specified predicate leaves 14 of 60 with NO passing candidate -- the generator
asserts and the genre stops composing, turning a fault into a crash. Its weakest form still
crashes 4 of 60, and where it passes it accepts a candidate ranked 5th-14th, so it rewrites
the subject of nearly every piece. Not built.

#0177's veto DOES land: parallel_perfect 6 -> 4, everything else identical -- physical_leap 13,
exposed_second 24 warnings (the failure mode that sank the earlier attempt does NOT appear),
worst leap 27 st. Exactly 2 of 60 pieces changed, both strictly improved. A/B run in ONE
checkout with a neutraliser validated against the untouched tree. But its other four faults
are three DIFFERENT defects: two are created by the grid SPELLER after the veto runs (raw
tritone, spelled fifth -- no pre-spelling veto can ever see them), one is draw-time
infeasibility with both candidates parallel, one is outside the spun engine.

The code is reverted, not discarded: it is blocked on three pre-existing M008 violations in
files it must touch (figuration_spun_cell 201, device_schedule_model 169,
figuration_spun_gesture 97), and splitting the live figuration engine was not a trade worth
making here. Preserved whole as a patch under the scratchpad so re-applying is a patch, not a
rebuild.
