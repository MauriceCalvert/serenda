---
id: 493
slug: countersubject-figure-mine-is-4-4-only
severity: medium
disposition: open
scope: counterpoint/cs_build
rules: []
blocked_by: []
---

<!-- filed as #0490 on s/mid-subject-import, renumbered to #0492, and renumbered again to #0493 on the 2026-09-20 rebase: master took 0492 for the solo_line integration finding (CLAUDE.md: cross-branch id collisions are expected; the integrator renumbers). -->

# The countersubject figure mine is 4/4-only, so no imitative piece can be composed in 3/4

`counterpoint.cs_build_rhythm.draw_rhythm` refuses any metre but 4/4:

> the countersubject figure mine records the 4/4 crotchet beat on the 16th grid; a (3, 4) frame has
> no beat patterns -- sweep a 4/4 line frame, or mine that metre's patterns first

The refusal is correct and well-written -- it names its own fix -- but its REACH is wider than "a
line frame". Two separate paths hit it, and the second makes the whole imitative Form 4/4-only:

1. **A LINE frame in any other metre cannot be swept.** `cs_build_pairs.constructed_pairs` builds
   its countersubject from the mined figures, so `--invertible false` refuses outside 4/4.
2. **The imitative Form's INVERSION device** builds the inverted subject's free counter-line
   through the same `cs_build_compose.compose_countersubject` (#0368, "an inverted subject gets FREE
   counterpoint, never the CS"). That path is not optional and not frame-dependent, so it fires for
   every seed.

## Repro

Import the full 4-bar Scarborough Fair phrase (3/4) and compose an invention on it. The INVERTIBLE
frame sweeps fine -- 129 certified rows in `data/counterpoint/imported/3-4_4bar_bar_2v/` -- so the
solver itself has no 4/4 assumption; only the mined figures do.

```
.venv\Scripts\python.exe tools\dcp_subject_import.py --midi d:\downloads\scarborough_subject.mid --key Dm --metre 3/4 --name scarborough4 --head-notes 4
.venv\Scripts\python.exe tools\compose.py output\scarborough\scarborough4.yaml
```

The import writes the invertible frame, then refuses the line frame (path 1). The compose refuses
at path 2, identically for seeds 1000, 1001 and 1007 -- the block is universal, not seed-conditional.

## Why it matters

Every shipped imitative genre declares 4/4, so nothing in the roster hits this today. It bites the
moment a subject arrives in another metre -- which the `.mid` import (2026-09-19) now makes routine,
since an operator's own subject brings its own metre. A 3/4 invention, sarabande-shaped ricercar or
minuet-metre duetto is unreachable for want of a mined table, not for want of counterpoint.

## What the fix needs that a re-mine does not address

Mining 3/4 figures is the obvious move and it is not enough on its own. `draw_rhythm` keys patterns
to the CROTCHET BEAT on a 1/16 grid; a 3/4 bar is three of those, so the table generalises, but a
6/8 or 9/8 bar is not a crotchet beat at all and needs the grid question answered first, not the
table filled in. So the ruling owed is which metres the mine is defined over -- every metre whose
beat is a crotchet, or a beat-unit abstraction -- before any mining runs.

There is also a corpus question: whether Bach's 3/4 countersubject figures are the same population
as his 4/4 ones transposed onto three beats, or a distinct one. Measure that before assuming the
table merely needs more rows.
