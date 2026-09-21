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


## Corrected AT SOURCE, and the audit this finding asked for (2026-09-20 drain)

`bach_catalogue.yaml` gave BWV 873 the key `C♯ major` -- BWV 872's. It is WTC II No. 4, so it is
now `C♯ minor`. The fugue movement still carries no key of its own, which is how the wrong work
key reached it; correcting the work key corrects both readings.

**"Check whether other WTC work keys were loaded from a neighbouring work the same way" -- done, and
873 is the only one.** All 48 WTC work keys were read off the catalogue and compared with the
chromatic order of the two books. Three rows differ from a naive expectation and only one is a
defect:

| work | catalogue | verdict |
|---|---|---|
| BWV 853 (I/8) | `E♭ minor / D♯ minor` | **correct** -- Bach writes the prelude in E♭ minor and the fugue in D♯ minor, and the compound label says so |
| BWV 877 (II/8) | `D♯ minor` | **correct** -- WTC II's eighth pair is D♯ minor, not E♭ minor |
| BWV 873 (II/4) | `C♯ major` | **the defect**, fixed here |

BWV 853's compound label is accurate but is not a single key string; whether every downstream reader
parses it is a separate question this drain did not test.

**Left `open` for the same reason as #0475** (same commit): the stored key only changes on a corpus
rebuild, which needs the DB deleted (#0473), would pull in a roster that has moved underneath it, and
waits on the operator's corpus-freeze ruling. The countersubject figure mine's 7 affected windows
re-mine with it.

## Operator ruling 2026-09-21

**REBUILD THE CORPUS NOW, ROSTER AND ALL.** This is the CORPUS FREEZE ruling that has been owed
since 2026-09-17, and it settles #0405 and #0475 together -- they are one question.

Delete `canonical.db` and rebuild from scratch with `tools\corpus\build_canonical.cmd`. The
rebuild TAKES IN the 17 source files added since the last build (the cello suites, the solo
violin) and DROPS the 8 arrangements the operator moved out. Those sources enter without a
separate review, deliberately: they are exactly the material the cello and partita direction will
mine, and `canonical_certify` -- the mandatory final gate -- refuses the build if anything is off.

Then: every mined table that transposes by key is re-mined, and the staged slices are regenerated
(#0523, which is ruled and stamped). Movement ids do not survive a rebuild, so nothing may be
repointed -- artefacts are regenerated, never edited.

BWV 873's key is corrected at source in the catalogue already; this closes the gap between the
catalogue and the DB.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
