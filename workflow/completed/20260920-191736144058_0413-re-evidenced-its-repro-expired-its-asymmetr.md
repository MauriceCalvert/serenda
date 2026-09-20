## 2026-09-20 (19:17) — 0413 re-evidenced -- its repro expired, its asymmetry did not

`duetto C/1002` composes clean on master 4942bf69: 49 bars, 0 errors, 1 warning. The
`literal_repeat` #0413 was filed on is gone, and the `chord_not_stated` pair beside it with it.

I did NOT take that as a fix. The finding's mechanism was re-read on the tip instead:
`render_repetition_solve._run_transform_loop` still takes no `prior_notes` -- its parameters are
`ctx, r, frame, sl, boundary, figure_history, tracer, declines` -- while the certified paths still
do (`render_certified_arpeggio` computes `base_cross_rep = cross_rep_fault_count(notes=prior_notes)`
and threads it through its gate; `render_certified_chord` builds `context = prior_notes + cand`).
So a rep realised by the transform loop still cannot see the loop it closes, and a rep realised by a
carrier still can. Point 1 of the finding's mechanism stands verbatim; only its evidence expired.

What is now the whole of the work is the finding's own "Not measured": how many composing pieces
carry a transform-realised literal_repeat. Without that number, choosing among its three fix
directions is a guess -- direction (a), the accumulating-context gate, raises the refusal rate by
an unknown amount, and the duetto is the genre that already refuses 8 of 40 after #0505.

THE PATTERN IS WORTH MORE THAN THE FINDING. Three findings opened this drain and none of their
recorded repros still fires: #0472's invention Dm 2-bar seed 1000 composes clean, #0413's duetto
C/1002 composes clean, and #0426's C/1000 prep zone no longer mismatches -- that last one came back
BYTE-IDENTICAL across my fix and would have shipped as a silent no-op if I had trusted it. In every
case the defect was still real: #0426's was fixed after a 40-seed sweep found two other seeds that
reach it, and #0472's and #0413's mechanisms were re-read and stand.

So a dead repro is not evidence of a fix, and a finding's seed-and-bar evidence has a short shelf
life whenever the entry grid, the episode layout or the walk moves -- four such changes landed
between 2026-09-17 and today (#0481, #0490, W1/W2, #0505). Recorded in workflow/todo.md with the two
consequences: a finding filed on a composed piece should say what makes the repro reproduce (the
plan line it depends on, not the seed alone), and any episode- or entry-shaped finding should be
swept for a live case before it is worked.
