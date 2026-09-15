---
id: 373
slug: full-midi-range-sentinel-duplicated
severity: low
disposition: open
scope: common.constants_piece
rules: [L002]
blocked_by: []
---

# L002: the full-MIDI-range `(0, 127)` sentinel is inlined un-named at ten sites in four packages

## Problem

"The whole MIDI range, i.e. no range constraint" is written as the literal `(0, 127)` ten times in
four packages, with no named constant (`grep -rn "(0, *127)" --include=*.py src/`):

| package | sites |
|---|---|
| counterpoint | `certify.py:55` `_UNBOUNDED_RANGE` (2 voices); `certify.py:212` `_UNBOUNDED_TRIPLE_RANGE` (3 voices) |
| subject_generator | `subject_dcp_statement_gate.py:31` `_UNBOUNDED_RANGE` -- the same line as `certify.py:55` |
| planner | `register_driver_step.py:97` `[(0, 127)] * total_bars` |
| weave | `weaver_tables.py:22`, `weave_displace.py:21` and `:40`, `weave_entry.py:20`, `weave_episode.py:22`, `weave_stretto.py:20` |

plus four in `tests/` (`weave_realizer_test.py:39`, `counterpoint/episode_exchange_test.py:69`,
`register_carrier_thread_test.py:37` and `:139`).

L002 forbids both halves: an inlined magic number, and one constant duplicated across files
(`certify.py:55` and `subject_dcp_statement_gate.py:31`). `MIDI_DATA_MAX: int = 127` already exists
(`src/common/constants_piece.py:300`, re-exported by `common.constants`); nothing names the range
built on it.

## Why it is its own session

It was a `workflow/todo.md` item split from #0336 at three sites in three packages. The six weave sites
arrived after that entry was written, with the weaver landing -- the evidence that an un-named
sentinel is copied into each new subsystem. The fix crosses four packages, outside any open finding's
scope.

## Fix sketch

One named base beside `MIDI_DATA_MAX` -- e.g. `FULL_MIDI_RANGE: tuple[int, int] = (0, MIDI_DATA_MAX)`,
re-exported through `common.constants` -- with the per-voice-count dicts built from it rather than
restated (the 2-voice, 3-voice and `range(8)` variants differ only in their key set). A pure rename at
identical values; confirm with the certify, subject_dcp, register and weave tests.

## Provenance

Promoted from `workflow/todo.md` by its 2026-09-15 triage, filed at today's ten-site scope rather than
the entry's original three.
