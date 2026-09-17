---
id: 481
slug: episode-figuration-sounds-above-the-voices-compass
severity: medium
disposition: open
scope: episode (the figure realiser and its register seat), planner.register (the apex the frame plans)
rules: [L003, E010]
blocked_by: []
---

# An episode's figuration sounds above the voice's compass, so the piece carries range errors

## Problem

An invention's closing episode realises its figure above the voice's own compass. `check_piece` reports `range`
(a hard error, E010), so the piece is unfit for audition. L003 makes compass a HARD bound at realisation
("born-in-compass"); the episode figure is not held to it, and it also overshoots the register frame's own planned
apex.

Measured over a 200-piece set (invention 1- and 2-bar, duetto, sinfonia, canon; keys C, G, Am, Dm; seeds 1000-1009)
on master `764aad69` with the re-swept subject library: **122 range errors in 16 pieces, 108 of them soprano, 14
bass.** In 15 of those 16 pieces `range` is the ONLY error -- they would otherwise be clean.

Worked case, `invention --home-key G --seed 1002` (1-bar subject, drawn `subject_C_7_339`):
- bars 36-38, the closing episode, voice 0 sounds a stream of G6/F#6 against its range F1-F6, 8 errors.
- The register frame plans `apex v0=85` (the trace's `R1 Register frame` line); the realised line reaches **91**.
- The same seed on the pre-re-sweep library composed clean: soprano 55-86, bass 47-71. After: soprano 62-91, bass
  38-67. The subject, the entry-octave plan (`L2d Entry ... octaves=`) and the register frame are IDENTICAL in both;
  only the drawn countersubject changed (10 notes spanning 5 steps -> 6 notes spanning 2), and with it the episode's
  chosen figure (`broken_fifth_up` -> `filled_third_up`).

So the countersubject's shape reaches the episode's figure choice and its register, and nothing clamps the result to
the compass. The class is older than the re-sweep (the same 200 seeds gave 6 range errors on the previous library);
the narrower countersubjects the span law produces (counterpoint_solver_legal_set.md sec 20) make it fire far more.

## Repro

From the checkout root (PowerShell), on master at or after `764aad69` with the re-swept library:
```
.venv\Scripts\python.exe tools\compose.py <brief: genre invention, home_key G, subject_length_bars 1> --seed 1002 --no-pdf --out output\f0481
```
The `.trace` ends with `Faults: 8 error(s)` and lists each `range` error with its bar and pitch; `R1 Register frame`
gives the planned apex it also exceeds. The whole 200-piece set is in `output\sgreg_after` (summary in
`summary.txt`), the pre-re-sweep set in `output\pruned_worktrees\sg-register-neutral\compose_before_master_76961d91`.

## Coverage

16 of 200 pieces (8%): invention 1-bar, invention 2-bar and duetto in several keys, and the sinfonia's 14 bass
errors. Canon is unaffected (it deploys no episode figuration of this kind).

## Impact

E010: a piece with any error is not fit for audition, so 15 otherwise-clean pieces are lost to one defect. Fixing it
would leave the re-swept library ahead of the old one on error-clean pieces rather than behind.

## Fix sketch

Find where the episode figure's octave is chosen (`episode.episode_planner_octaves` and the figure realiser that
seats the chosen figure) and hold it to the voice's compass AND to the register frame's planned apex, at source --
never by transposing the result afterwards (D008), and never by dropping the figure (L030: refuse rather than
degrade). Distinct from #0466 (the hands' spacing lurches between entries and episodes, same neighbourhood) and from
#0439 (the operator's ear on invention episodes); both may share the seat this one exposes.
