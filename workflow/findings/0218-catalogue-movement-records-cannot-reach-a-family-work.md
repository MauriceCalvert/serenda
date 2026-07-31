---
id: 218
slug: catalogue-movement-records-cannot-reach-a-family-work
severity: medium
disposition: implemented
scope: corpus/tools/canonical/work_identify
rules: []
blocked_by: []
---

# A catalogue movement record can never reach a D2 family work — 147 movements unreachable

## What

`bach_catalogue.yaml` keys a movement as `<work key>/<ordinal>` — `807/6`, `997.1/5`. The
work key must be one the file itself carries, because that is what the file is *for*.

Where a BWV number's catalogue rows are **all versions** (`997.1`, `997.2` and no bare
`997`), ruling D2 has `work_identify._family_work` mint a **family** `tWork`:
`variant ''`, `catalog_row NULL`, title carried, key/scoring/date NULL. That is right, and
deliberate — "picking a version would be defaulting; the filename says BWV 997, not
BWV 997.1" (`docs/Tier3_Design/canonical_corpus_population.md` D2). **All the music hangs
off the family work.**

The consequence nobody wrote down: the catalogue can only name `997.1`, the movements only
exist under `997`, and **nothing defines the bridge**. A movement record written the only
way the catalogue permits resolves to a `tWork` with zero movements.

This is not a 997 curiosity. Every versioned BWV number that has encoded music is in it:

```sql
SELECT w.catalog_number, COUNT(*) AS movements
FROM tWork w JOIN tMovement m ON m.work = w.ID
WHERE w.catalog = 'BWV' AND w.variant = '' AND w.catalog_row IS NULL
GROUP BY 1 ORDER BY 2 DESC;
```

25 family works, **147 movements** — BWV 245 (30), 244 (18), 205 (15), 1080 (11), 243 (11),
207 (8), 1025 (7), 1006 (5), 1019 (5), 997 (5), … And the mirror check:

```sql
SELECT COUNT(*) FROM tWork w WHERE catalog = 'BWV' AND variant <> ''
  AND EXISTS (SELECT 1 FROM tMovement m WHERE m.work = w.ID);
-- 0, out of 139 versioned works
```

**Not one of the 139 versioned `tWork` rows carries a single movement.** They are the only
rows a catalogue movement key can name, and they are all empty.

## Repro

The five BWV 997 movement records added on 2026-07-30 are the live case. Join them the
obvious way — `(catalog, catalog_number, variant, ordinal)`:

```
MY 166 records: 161 join, 5 do not
NON-JOINING:  997.1/1 Prelude · 997.1/2 Fuga · 997.1/3 Sarabande · 997.1/4 Gigue
              997.1/5 Double
```

```sql
SELECT ID, catalog_number, variant, catalog_row,
       (SELECT COUNT(*) FROM tMovement m WHERE m.work = w.ID) AS movements
FROM tWork w WHERE catalog = 'BWV' AND catalog_number = '997';
-- 1096 | 997 | .1 |  1471 | 0     <- the only key the catalogue can write
-- 1097 | 997 | .2 |  1472 | 0
-- 1397 | 997 |    |  NULL | 5     <- where the music is
```

## Why it matters

No consumer reads movement records yet (`catalogue_parse.parse_catalogue` returns only
`CatalogueWork`), so nothing is broken *today* — which is exactly why this should be
settled before one is written. A title pass built on the obvious join silently drops 147
movements, and silence is the failure mode: the pass reports success, the St John Passion
keeps its filename titles, and the gap reads as "the catalogue had nothing to say".

## Fix direction (not applied)

Resolution is the catalogue reader's job, not `work_identify`'s — D2 is correct and should
not change. Give the movement consumer the inverse of D2:

1. try exact `(catalog_number, variant)`;
2. on a miss, if the versioned work carries **no** movements and exactly one family work
   exists for that number (`variant ''`, `catalog_row NULL`), resolve to it — the same
   "the source identifies the work, not the version" logic D2 already applies, run
   backwards;
3. **assert on anything else.** A number with two candidates carrying movements is a real
   ambiguity and must throw, not pick.

Whatever is chosen, write it into `canonical_corpus_population.md` beside D2 — the rule is
missing from the design, not just from the code.

## Resolution

Dissolved 2026-07-31 on `s/entity-model`, by removing the problem rather than bridging it.

The finding asked for the inverse of D2: try `(catalog_number, variant)`, fall back to the
family work, assert on anything else. That rule is no longer writable, because neither
side of it exists.

**The catalogue has no version keys left.** E12 rules that versions are not a work-level
entity -- where two files genuinely encode different readings they are already two files
with their own movements, and the reading is a property of the transcription. So the 139
dotted-version work rows collapsed onto their number when the file was reshaped, and a
movement record can only ever write `997/5`.

**D2's family work has no work to do**, so `work_identify._family_work` is deleted and
`resolve_work` is a plain lookup. Its two checks in `canonical_rulings_test` went with it
rather than being rewritten: a test that pins retired behaviour argues for restoring it.

The measurement that made this finding urgent is now zero by construction rather than by
policy: no `tWork` row carries a variant, so there is no such thing as a versioned work
holding no movements, and the 147 movements the finding counted as unreachable are
reachable by the only key the catalogue can write.

The finding's own warning was the reason to settle it before writing a consumer -- "a
title pass built on the obvious join silently drops 147 movements, and silence is the
failure mode". The title pass is now being written against a catalogue where the obvious
join is the correct one.
