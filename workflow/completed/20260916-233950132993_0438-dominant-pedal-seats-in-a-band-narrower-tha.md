## 2026-09-16 (23:39) — #0438: dominant pedal seats in a band narrower than an octave; #0464 filed

Unattended drain. Re-ran #0438's three repros on master c0c2787c. A/1252 now composes with 0 errors. E/1126 no longer hits class 1 (crossing) and refuses on class 2 (dominant pedal). Em/1105 refuses on a different invariant, the exposition octave seat.

Root cause of class 2: the episode band is a register target at least a fifth wide, and `render_seams._pedal_anchor` asked it to hold the pedal's pitch class under its own stricter octave rule. Fix: the pedal keeps the lowest in-band octave (unchanged for every piece that composed). A band that omits the pitch class takes the episode octave authority's answer (`episode_planner_octaves.nearest_register_octave`, now bounded by an optional instrument compass). A compass holding no octave still refuses. Three tests: the E/1126 band seats B2, a compass floored at 48 seats B3, a compass without B refuses.

Confirming compose: invention E/1126 has 0 errors and 9 warnings. The pedal sounds at B2 (47), as predicted.

Filed #0464 (Em/1105: no opening octave seats the bar-2 line; the #0408 invariant working, so the defect is upstream: the pair, the answer seat or the draw).
