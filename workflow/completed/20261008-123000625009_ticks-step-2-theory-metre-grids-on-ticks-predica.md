## 2026-10-08 (12:30) — Ticks step 2: theory.metre grids on Ticks, predicates on int divmod; byte-identical

Step 2 of the profile-led Ticks migration (ticks_duration.md S6): theory.metre and theory.metre_beats return Ticks (bar, beat, subdivision, every grid point; grid_onsets_in_range is a range over raw ticks); the pulse and accent predicates read one int divmod (_beat_position); common.ticks.time_ticks is the one seam for a Fraction onset still handed in, replacing the timeline's _position_ticks. metre.py unchanged at 89 statements (grandfathered cap).

Two more isinstance(x, Fraction) gates widened: counterpoint.subject_endings (close values off the bar grid), planner.woven_plan_contract (Ticks(0) would have read as unset).

E011 screen, the same four seeds (fugue4 C 1, sinfonia C 2, invention C 1000, duetto D 1000), patch recipe: every output bit-identical. Gates: metre + walk + identity 943, the 25 metre-importing test files green after the two gates, lawcheck green.
