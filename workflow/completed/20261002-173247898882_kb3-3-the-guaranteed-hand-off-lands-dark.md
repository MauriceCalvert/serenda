## 2026-10-02 (17:32) — KB3.3 -- the guaranteed hand-off lands dark

KB3.3 (dark): the guaranteed hand-off on keyboard_3 -- yield where the texture can hold, the rest counted.

His ruling (a), decided by the summary session under his delegation (his veto stands; consistent with his trio-marks
ruling): NP S4.3 relaxed to "every hand-off the texture can HOLD is marked"; the rest are planned unmarked and
counted, KB3.4's census measuring the share.

- A hand-off policy PER MARK (`handoffs.marks.modes`): yield `hard` only, echo `report` only, entry refused; a policy
  with a hard mark covers the new formations (keyboard_3), an all-report one the pre-core formations. The three 2v
  presets restate `modes: {echo: report}`.
- The yield SEAT at plan_texture's end (`planner.texture_yield`): the outgoing part of each hand-off takes
  `SeatRole.first_bar_hold` in the incoming turn's first span -- as its secondary (keeping its drawn role), or as a
  principal whose family can hold one note (dialogue peer, held, suspension, drone pedal); a walk pedal, shadow,
  leaping bass, co-run or a resting part (solo) leaves it unmarked. `mark_handoffs` replaces the Forms' stamp_echo:
  echo, then the yield mark read off the seat fact, then the hard check, its unmarked count traced.
- Docs: nvoice_parts.md S4.3, figure_memory.md S5, grammar.md / definitions.md (Tier-1), the device_schedule readme.

Gate: targeted tests green (handoffs 25, preset load 99, yield 6, texture plan 28, stamps 24, ...); lawcheck clean;
Q1 byte-identical (AA,P 297 identical; the main set recomposed after a memory hang marked the first run INVALID).
Chaz: LAND WITH FIXES (0 FATAL, 2 MAJOR: a solo hand-off crashed; the role override covered the whole span) --
fixed with his minors. Owed to KB3.8: the surface refusal covers fill 2's principal hold too.
Design: m1w\output\nvoice_parts\kb3\design_kb33.md.

Note: B_007 (published sinfonia) hangs past the Q1 watchdog on ANY tree since its published .brief was switched from consort sinfonia_trio to wind_trio mid-session (it used to fail fast at the missing consort); not this change. Its weave search exceeds 300 s.
