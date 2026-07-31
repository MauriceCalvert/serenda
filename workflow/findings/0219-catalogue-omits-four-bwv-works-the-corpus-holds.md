---
id: 219
slug: catalogue-omits-four-bwv-works-the-corpus-holds
severity: medium
disposition: open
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
