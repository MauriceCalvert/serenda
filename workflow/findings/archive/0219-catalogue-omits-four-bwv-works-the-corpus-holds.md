---
id: 219
slug: catalogue-omits-four-bwv-works-the-corpus-holds
severity: medium
disposition: implemented
scope: docs/Tier6_Reference/bach_catalogue
rules: []
blocked_by: []
---

# The catalogue omits four BWV works the corpus has music for — 8 files, 15,923 notes lost

## What

`bach_catalogue.yaml` is the only thing that creates a `tWork`, so a source whose BWV
number has no catalogue row cannot be identified and is rejected `unidentified`. Four real
Bach works are missing from it, and the corpus holds the only copies:

| BWV | work | files | notes | `tWork` rows today |
| --- | --- | --- | --- | --- |
| 541 | Prelude and Fugue in G major (organ) | 3 | 9,812 | 0 |
| 545 | Prelude and Fugue in C major (organ) | 2 | 3,437 | 0 |
| 706 | *Liebster Jesu, wir sind hier* (chorale prelude) | 1 | 294 | 0 |
| 897 | Prelude and Fugue in A minor | 2 | 2,380 | 0 |

Nothing else in the corpus encodes them, so this is loss, not duplication. BWV 541 and 545
are core organ repertoire.

## Repro

```python
import yaml
d = yaml.safe_load(open('docs/Tier6_Reference/bach_catalogue.yaml', encoding='utf-8'))
keys = {str(r['bwv']).split('.')[0] for r in d if r['kind'] == 'work'}
nums = {int(k) for k in keys if k.isdigit()}
print([n for n in range(1, 1129) if n not in nums])
# [145, 299, 541, 545, 706, 897]
```

145 and 299 are not gaps — they are present as movement and section keys (`145/a`,
`145/1–5`, `299 [1]`, `299 [2]`). The catalogue is otherwise complete over BWV 1–1128, which
is what makes these four look like transcription drops rather than a policy.

The other side of the join:

```sql
SELECT s.path FROM tSegmentReject sr JOIN tSource s ON s.ID = sr.source
WHERE sr.kind = 'unidentified';
```

returns `bwv0541_01.mid`, `bwv0541_02.mid`, `Prelude and Fugue in G_BWV541.mid`,
`bwv0545_01.mid`, `bwv0545_02.mid`, `Liebster Jesu_wir sind hier, BWV706.mid`,
`bwv0897_01.mid`, `bwv0897_02.mid` — every one of them naming its BWV in the filename, with
`detail = "no catalogue work matches the filename"`.

## Why it matters

The rejection is silent in the sense that matters: the build reports 50 unidentified files
as a single count, and nothing distinguishes "this is Handel" from "this is BWV 541 and we
dropped the catalogue row". Of those 50, most are genuinely foreign or redundant anthology
copies; these eight are the only ones that are Bach, unique, and recoverable.

## Fix

Add four `kind: work` records to `docs/Tier6_Reference/bach_catalogue.yaml`, sourced the
same way the rest of the file was (*List of compositions by Johann Sebastian Bach*,
Wikipedia — key, scoring, date). No code changes; the files identify on the next build.

The build should also stop reporting `unidentified` as one number. A rejected source whose
filename carries a BWV that the catalogue lacks is a different event from a rejected source
that names no BWV at all, and only the first is actionable. That check is falsifiable and
would have caught this: *no rejected source may carry a parseable BWV number.*

## Resolution

Fixed 2026-07-31 on `s/entity-model`. The cause is not what this finding assumed.

**These were not transcription drops.** Every one of the four is *in* the file, and was
all along — misfiled. The Wikipedia source's BWV cell for three of them carries a
cross-reference alongside the number, and the markdown→YAML conversion read the whole
cell as a key, which made the row fail the `kind: work` shape and land as a movement:

| row as written | what it means | what it became |
| --- | --- | --- |
| `bwv: 541 528/3` | BWV 541, with BWV 528/3 as a possible middle movement | `kind: movement` |
| `bwv: 545 529/2` | BWV 545, whose middle movement BWV 529/2 was removed after 1722 | `kind: movement` |
| `bwv: 706/1 706/2` | BWV 706, whose two settings are /1 and /2 | `kind: movement` |

The fourth, BWV 897, is a different shape: the list gives `897/1` (Prelude) and `897/2`
(Fugue) and no parent row at all.

So the repair is a reclassification plus one derived parent, not four rows sourced afresh
from Wikipedia — and the key, scoring and date the finding proposed to look up were
already present and correct on the misfiled rows.

**Two more works had the same defect** and are fixed with them, found because the entity
model (E16) requires every movement to nest under a work and the conversion refused to
run with an orphan:

- `bwv: 870b 870/2` — BWV 870b, the version-A reading of WTC II No. 1, written as a
  cross-reference; promoted to the work it names.
- `872a/1` + `872a/2` with no parent — BWV 872a, the early WTC II No. 3; parent derived
  from its own two movement rows, exactly as 897's was.

Deriving a parent from its children is not the invention POP section 1a forbade: the
catalogue is not silent about BWV 897, it names *Prelude in A minor* and *Fugue*, and the
model has nowhere to put a movement whose work does not exist.

`145` and `299` — the two numbers this finding checked and cleared as "not gaps" — are
now works too, for the same structural reason: `145/1–5` is a row that titles the *work*,
and `299 [1]` / `299 [2]` are its two settings.

**Repro is closed.** The finding's own script now returns `[]` rather than
`[145, 299, 541, 545, 706, 897]`: the catalogue is complete over BWV 1–1128.

The falsifiable check this finding asked for — *no rejected source may carry a parseable
BWV number* — is specified as a certify gate over `tFileReject` and lands with the loader
rework, which is where a rejected file first gets a row to gate.
