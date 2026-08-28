---
id: 343
slug: cadence-miner-generates-illegal-cadences
severity: medium
disposition: implemented
scope: tools.extract_bach_finals
rules: [D010]
blocked_by: []
---

# The cadence miner generated illegal 2-voice cadences (unvalidated N-voice reductions)

`tools/extract_bach_finals.py` builds the retrieved-final vocabulary (`data/cadences/bach_finals.json`,
the real-Bach close the cadence writer draws, operator ruling 2026-08-21). It mined every `is_final`
cadence from ALL of Bach's polyphony (`m.actuators >= 2`) and stored the **outer-voice framework**
(lowest + highest sounding line) of the closing window as the 2-voice clausula.

The defect: it stored that framework **without validating it**. The outer-voice reduction of a
3-5-voice final drops the inner voices that EXCUSE a fault, so the reduced pair can be an **illegal
2-voice fragment** the checker rejects: a line plunging **out of range** where the true soprano rests
on an inner voice, an **unplayable internal leap**, or a **literal repeat**. `bach_finals.json`'s very
first entry (`movement_id 251`, BWV 1) is a `voice_count: 5` movement reduced to two lines. These
illegal finals were then RETRIEVED into generated pieces (`cadence_retrieval`), injecting checker
errors at the cadence -- the highest-visibility structural moment.

D010 ("guards detect, generators prevent"): the miner is a generator that did not prevent. It carried
a *fit* filter (distinctness, dyadic timing, an `hi_range` "thick-texture reduction" heuristic) but no
*legality* gate -- it never ran the checker on its own output.

## Repro (measured)

Running the piece checker over the 607 mined finals (`scratchpad/check_finals.py`): **298 of 602 (50%)
carried a checker error** under the pre-2026-08-28 tiering (range 284, voice_unison 329,
parallel_perfect 622, literal_repeat 6). The `range` errors -- 284 of them, concentrated in ~70 finals
-- are the reduction artefacts (an outer line plunging onto where an inner voice sat).

## Impact

A retrieved illegal final makes an otherwise-clean generated piece fail E010 at its close, or (once
the vocabulary is thinned) starves the retrieval and throws L030. Either way the close -- the one
gesture the ear weights most -- is where the corruption lands.

## Resolution (2026-08-28, worktree s/cadence-checker-cleanup)

The miner now runs `check_piece` on each extracted gesture and **drops the illegal ones**
(`extract_bach_finals._is_legal`) -- operator ruling 2026-08-28: *n-voice source, fit filter, delete
illegal results*. "Illegal" = a checker **error** (out-of-range seat / unplayable leap / literal
repeat). It is measured against the **recalibrated** checker where `parallel_perfect` /
`voice_crossing` / `voice_unison` are WARNINGS, not errors (Bach-legal, `docs/Tier3_Design/
checker_bach_calibration.md`), so a REAL 2-voice Bach parallel keeps its final and only the reduction
artefacts are removed. The source stays ALL of Bach (`actuators >= 2`) for a rich vocabulary rather
than the naive `= 2` restriction, which starved it (607 -> 126, some (mode, metre) categories to
2-and-unusable, `L030` on compose).

- **70 of 607 dropped; 537 clean finals retained.** New `bach_finals.json`: **0 finals carry a checker
  error** (by construction). `cadence_retrieval` + `figuration_trading` tests pass on the restored
  vocabulary; the originally-flagged inventions compose at 0-1 errors (the 1 residual on `invention_C_5`
  is the parked 30-st close leap, a separate seating issue, not a cadence-legality fault).

The legality gate is the durable fix: the miner is now self-validating, so a future rebuild cannot
re-introduce an illegal final without the checker catching it.
