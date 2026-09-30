## 2026-09-30 (23:19) — N-voice parts K12c: the checker holds no instrument (sweep guard green)

K12c, a defect of the parts core's K12a (item 159). The subject-quality session reported it on 2026-09-30.
`checker/pair_scope.py` read PAIR_DEFAULT's default range through `driver_capability.part_instrument`. That put an
instrument builder in the DCP subject sweep's import closure, so master's `tests/sweep_no_instrument_test.py` (the
sec 20 guard, "no instrument in subject generation", which predates K12a) went red. K12's targeted test selection
missed the guard.

The sweep never READ the range, because every sweep check passes explicit unbounded ranges. So no subject was ever
sized by an instrument.

His answer: "Checker has no default". The checker now holds no range. `PairScope.default_range` is deleted, and
`range_of` refuses a voice its caller leaves unbounded. The compass moves to
`driver_capability.default_voice_ranges(notes)`, which the callers that relied on it now read: the corpus proof,
four tools, and the tests (19 checker partials, through `tests/scoring_free_faults.py`). The exchange lift and the
register-abstract slice certification bound their voices by FULL_MIDI_RANGE; `slice_faults` / `is_clean` lose a
range parameter that no production caller passed. Every other engine caller already bounded every voice. It was
built in its own worktree (`serenda-wt/checker-default`), because M1 runs in `nvoice-parts`.

Gate:
- the guard is green;
- targeted tests: 124 files, 0 failed;
- lawcheck, pyflakes-vs-HEAD, M008 and validate are clean;
- the plan mirror and the chromatic probe are identical;
- Q1 (his, D:\q1\k12c against D:\q1\ws2): 1633 files identical, and 007's 3 refusal logs differ only by the
  checkout path, as predicted. The published .note files are identical.

Also fixed: `driver_capability`'s two pre-existing pyflakes findings.
