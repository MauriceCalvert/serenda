## 2026-08-28 (14:44) — #0338 item 2 stamp-side carrier fixtures + carrier doc-drift

R0.2 (nvoice_readiness.md) drain, #0338 item 2 STAMP side. The S2 carrier thread
(walk_targets/walk_window) had zero functional coverage -- verified only by the
unrepeatable manual Bb battery (E008 bars a golden replay).

Landed tests/register_carrier_thread_test.py (4 deterministic units, no draw/solve/gate):
- _walk_targets reads the solved script per SPUN bar, leaves TACET/non-spun/off-span bars
  at the (0, whole-compass) sentinel the spun seat never reads (2 fixtures).
- _stamp_walk writes the dedicated walk pair and leaves register_targets + gait bass_targets
  untouched (the Chaz S2 review's "NOT bass_targets"); refuses a no-gait_variant spec (L021).
run_register_plan itself stays covered by register_ladder_test + register_wiring_test.

Carrier doc-drift riders fixed same session: driver.py:249 (said the walk seat stamps onto
bass_targets -- the vetoed overload -- and omitted the close-handover stamp; now names the
dedicated walk_targets/walk_window pair + S4.5 close handover, and corrected re #0340 canon)
and register_wiring_test.py docstrings (x2, retired bass_targets/bass_window -> walk pair).

#0338 stays OPEN: item 2 READ side (spun_seat._bar_bases never-seat-at-0, needs full seat
instrumentation), item 1 rung-3, Smaller test items, remaining doc-drift. Tests green;
validate 335; lawcheck m006/m008 green. No rendered-music change (comment/docstring/tests).
