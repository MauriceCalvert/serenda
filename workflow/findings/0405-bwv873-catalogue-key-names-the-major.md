---
id: 405
slug: bwv873-catalogue-key-names-the-major
severity: low
disposition: open
scope: corpus.canonical
rules: []
blocked_by: []
---

## Problem

`canonical.db` names the wrong key for WTC II's C-sharp minor pair, BWV 873. `tWork.work_key` is `C♯ major` (the
key of BWV 872), and the fugue movement carries no `tMovement.key`, so every reader that falls back from the
movement key to the work key reads the fugue as C-sharp MAJOR. The prelude's own movement key is right.

Found measuring Bach's countersubjects (sg_engaging_subjects_solution.md 4.7; worktree
`output\step4_line_ab\measure_bach_countersubjects.py`): transposing BWV 873's fugue to C by the work key spells its
7 countersubject attacks three accidentals off; a Krumhansl-Kessler estimate over the movement flags the label. The
measurement did not correct it (fix at source), and the countersubject figure mine
(`tools/mine_countersubject_figures.py`) reads the same label, so 7 of its 54 windows' diatonic sizes carry the error.

## Repro

```
python -c "import sqlite3; c=sqlite3.connect('file:corpus/canonical.db?mode=ro', uri=True); print(list(c.execute(\"SELECT w.catalog_number, m.ordinal, m.genre, m.key, w.work_key FROM tMovement m JOIN tFile f ON f.ID=m.file JOIN tWork w ON w.ID=f.work WHERE w.catalog='BWV' AND w.catalog_number='873' AND m.preferred=1\")))"
```

Returns `('873', 1, 'prelude', 'C♯ minor', 'C♯ major')` and `('873', 2, 'fugue', None, 'C♯ major')`.

## Fix sketch

Correct the catalogue row BWV 873 to C-sharp minor at its source in the canonical build (the catalogue input that
`src/corpus/tools/canonical/` loads), rebuild with `tools\corpus\build_canonical.cmd`, let `canonical_certify` gate
it, and re-mine the corpus-wide tables that transpose by key (the countersubject figure mine among them). Check
whether other WTC work keys were loaded from a neighbouring work the same way.
