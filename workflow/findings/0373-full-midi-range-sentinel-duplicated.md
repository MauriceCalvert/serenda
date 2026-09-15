---
id: 373
slug: full-midi-range-sentinel-duplicated
severity: low
disposition: implemented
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

## Resolution

2026-09-15, branch `s/f0373-full-midi-range`. **Commit pending operator approval.**

- **One home.** `src/common/constants_piece.py` now defines `MIDI_DATA_MIN: int = 0` beside
  `MIDI_DATA_MAX`, and `FULL_MIDI_RANGE: tuple[int, int] = (MIDI_DATA_MIN, MIDI_DATA_MAX)`; both are
  re-exported by `common.constants`. The data-byte floor already existed as a module-private copy
  (`humanisation/target.py` `_MIDI_CC_MIN = 0`, same meaning: "MIDI CC / note numbers occupy
  0..MIDI_DATA_MAX"), so it was hoisted rather than invented; `target.py` imports `MIDI_DATA_MIN`.
- **Every site, re-grepped at today's tree** (the table above plus two it missed): `certify.py` (2),
  `subject_dcp_statement_gate.py`, `register_driver_step.py`, `weaver_tables.py`,
  `weave_displace.py` (2), `weave_entry.py`, `weave_episode.py`, `weave_stretto.py`,
  `tools/weave_demo.py`; tests `weave_realizer_test.py`, `counterpoint/episode_exchange_test.py`,
  `register_carrier_thread_test.py` (2), `driver_weave_test.py`, `weave_displace_test.py`. Each
  compass is now `dict.fromkeys(<its own voice ids>, FULL_MIDI_RANGE)`; the walk-window sentinel is
  `[FULL_MIDI_RANGE] * total_bars`.
- **Key sets kept per site, deliberately.** `check_piece` gives a voice with no `voice_ranges` entry
  `PIECE_DEFAULT_RANGE`, so merging the weave's 3-key compass (`weave_entry`/`episode`/`stretto`)
  with its `range(8)` one (`weave_displace`/`weaver_tables`) would change the verdict on any surface
  with a fourth voice. Only the value is shared; each module still names its own voice domain.
- **Guard.** `tests/theory_constant_single_home_test.py` holds `MIDI_DATA_MIN`, `MIDI_DATA_MAX` and
  `FULL_MIDI_RANGE` to one definition each and rejects a re-typed `(0, 127)` anywhere under `src/`.
  Its self-test must flag a re-typed sentinel (either spacing) and must pass both the named build and
  the theory realisers' bracketed `[0, 127]` message prose.
- **Docs.** `docs/Tier4_Specs/weave_realizer_wiring.md` (status line, §4.1, W3 row) no longer
  describes an inlined literal; the W3 "feed a real compass" loose end itself is unchanged.
  `workflow/todo.md` no longer carried the item (removed at promotion).
- **Prediction, confirmed without a compose:** value-identical, so no piece changes. Every rebuilt
  dict compares equal to its literal with the same key order, the list sentinel holds the same tuple,
  and no memo key reads a band dict. Targeted tests: 112 passed across 16 files (theory constant
  single-home, counterpoint certify/triple/slice/episode_exchange, subject_dcp
  certify/plumbing/alteration/second_entry, register carrier_thread/wiring, weave realizer/displace,
  driver_weave, weaver_search, target). Lawcheck `--new-only` clean; M008 statements
  `constants_piece.py` 35 -> 37, `target.py` 40 -> 39, every other edited module unchanged, all
  under 80.
