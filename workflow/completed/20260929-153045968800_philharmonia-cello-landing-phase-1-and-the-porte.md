## 2026-09-29 (15:30) — Philharmonia cello landing, phase 1 -- and the ported #0486-#0488 are not master's

Phase 1 of landing the Philharmonia cello (operator 2026-09-28: "OURS_cello_philharmonia is VERY
convincing, land it"; every cello-bearing consort -- `cello_solo`, `flute_cello`, `violin_cello`,
`violin_solo`'s placeholder -- plays it). Branch `s/cello-philharmonia`, render chain and docs only:
no composed note moves.

What the commit carries: the port of `s/cello-bow` 624812bf3 (the Philharmonia cello builder
`tools/prepare_philharmonia_cello.py` + `tools/build_philharmonia_cello_patch.py` over
`publisher.sample_note_name` / `sample_pitch` / `sfz_build`, the string ring
`mix.mix_string_ring`, the `cello` mix and fx_source, the `cello_solo` certificate, and its seven
log entries of 2026-09-18/19, which stay verbatim); the Iowa slicing pipeline it superseded
deleted (`sample_slice` became `sample_pitch`, `sample_run_name` became `sample_note_name` -- the
run files it was named for went with Iowa); and the doc sweep that says the cello is the
Philharmonia one. The phase-1 review's eight defects are applied.

**The finding ids those seven entries cite are NOT master's.** The entries of 2026-09-18
21:53 and 22:04 cite #0486, #0487 and #0488 for three findings `s/cello-bow` wrote: #0486 a render
with no `--target` silently skips the dynamics guard, #0487 a humanised gate read as "a rest
follows" skips the consort phrasing, #0488 a consort render plays four note lengths. None of the
three was ever filed on master: the ids were taken there meanwhile by different findings, now
archived (#0486 tempo density per bar, #0487 the cello 1009 clock, #0488 publish not wiring the
render target), and they are unrelated to these. The three ported files were deleted on
2026-09-28, never filed (operator: "fix them here, now"). Their substance is carried by the later
phases of this landing: the dynamics guard by the render-edge phase (B), the gate-as-rest and the
four lengths by the note-length phase (A). Read the ids in those two entries as the branch's own,
never as master's.
