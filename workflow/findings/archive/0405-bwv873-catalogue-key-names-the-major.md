---
id: 405
slug: bwv873-catalogue-key-names-the-major
severity: low
disposition: implemented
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

## Resolution

Closed by the from-scratch corpus rebuild this finding's own ruling ordered (2026-09-21).
`canonical.db` was deleted and rebuilt with `tools/corpus/canonical_build.py --sources
E:\Music\midi\Bach`, and `canonical_certify` -- the mandatory final gate -- returned
**GREEN (0 violations)**.

Measured against the previous DB, kept aside as `corpus/canonical.db.prerebuild`:

| | OLD | NEW |
|---|---|---|
| `tWork.work_key` for BWV 873 | `C# major` | `C# minor` |

The catalogue had already been corrected at source; the DB was the stale half, and the
rebuild closed the gap. Every reader that falls back from a movement key to the work key
now reads the fugue in the minor.

### What the rebuild did NOT change, and why that matters

The ruling expected the rebuild to take in 17 added sources and drop 8 arrangements. It
did neither, because **it had nothing to do**: the cello-suite splits are stamped
2026-09-17 15:17 and the previous build ran at 15:36, nineteen minutes later. Measured
old-vs-new: 1823 files, **0 added, 0 removed, 0 differing by sha256**; 1976 movements,
1507 works, 3,516,907 notes, all identical. BWV 873's mode is the rebuild's entire musical
payload.

**A second premise of the ruling is refuted by measurement**: "movement ids do not survive
a rebuild" is false for a rebuild from an unchanged roster -- all **1976 ids are stable, 0
repointed**. Ids are deterministic given the same sources. What shifted them was the
2026-09-17 cello split itself, which this rebuild reproduced rather than repaired. So
#0523's "select by catalogue, never by stored movement id" rule stands, but for a different
reason than it states, and the staleness it describes is relative to the split, not to any
rebuild.

Co-resolved with #0475, which the ruling names as the same question.

### How BWV 873 actually propagated, measured by the #0523 re-mine

The rebuild changes **36 movement rows**, not the 5 first reported. Five are BWV 873's
work_key flip (1616 and 1225 being the preferred prelude and fugue). The other **31 are
solo-violin movement rows of BWV 1001-1006 taking their catalogue key** -- #0475's fix,
landing in the same rebuild. Twenty change VALUE (1002 `D major` to `B minor`, 1004
`F major` to `D minor`, 1001 `F major` to `G minor` and `B-flat major`, 1003 `C major` to
`A minor`); the other 11 change only `key_authority` from `midi` to `catalogue`.

Re-running the analysis engine on the same 102-movement prelude population against the
rebuilt DB changes **only movement 1616's six per-id files** and the aggregates that count
it -- the other 101 movements are byte-identical and `gesture_grammar.yaml` does not move
at all. Worked instance: `preludes/interior_cadence.yaml` re-cases BWV 873's home-relative
romans `I` to `i`, `bIII` to `III`, `bVII` to `VII`, and `detected_raw.json` drops a
`D.modulate` from its device path -- #0232's mechanism exactly.

**Residue, tracked by #0523 and not by this finding.** The key-transposing `_corpus`
tables are still on the old reading: `_corpus/countersubject_figures.yaml` and
`_corpus/countersubject_span.yaml` both hold BWV 873's fugue and both carry a header
stating in prose the catalogue defect this finding fixed, so both need re-mining and both
headers need rewriting. Neither was re-mined, because the #0523 re-mine hit its ruled hard
stop on `register_frame.yaml` and stopped there. `countersubject_span.yaml`'s `span_draw`
section is the counterpoint solver's live data contract, so re-mining it is a change to be
judged, not a refresh.

This finding stays CLOSED: its own scope is the catalogue/DB key disagreement, which is
fixed and verified. The propagation is #0523's open work.

### The caveat on the certify run these closures rest on

Both this finding and #0475 are closed on a `canonical_certify` run that returned GREEN -- and a
GREEN certify is weaker evidence than it looks, which a near-miss in the same session proved.

The FIRST from-scratch rebuild attempt was run with forward-slash sources
(`--sources E:/Music/midi/Bach`). It stored every one of the 1823 `tFile.path` values in a mixed
form, `E:/Music/midi/Bach` followed by a backslash and the filename, instead of the canonical
all-backslash spelling the build's own default produces. **Certify passed it GREEN, 0 violations.**
Nothing downstream would have noticed until someone re-ran `build_canonical.cmd` with its default
and saw all 1823 inputs appear to have changed at once -- and `tFileReject` is keyed by PATH, so a
refused file would not have matched its own record either.

It was caught by diffing the new DB against the parked `corpus/canonical.db.prerebuild`, by hand,
not by any gate. The DB that these closures certify is the SECOND build, run with
`--sources E:\Music\midi\Bach`, verified to contain 1823 backslash paths and zero forward-slash
paths.

This is the same blind spot #0473 was filed for -- the build stamps CODE versions, so no INPUT
change is visible to them -- and it is now recorded there as evidence. #0473 has since closed, and
the input fingerprint it added (`tBuildInput`) is what would catch this class in future.
