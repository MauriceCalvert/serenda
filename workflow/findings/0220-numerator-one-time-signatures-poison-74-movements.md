---
id: 220
slug: numerator-one-time-signatures-poison-74-movements
severity: medium
disposition: open
scope: corpus/canonical.db
rules: []
blocked_by: []
---

# 294 time-signature events have numerator 1, and 74 movements report one as their metre

## What

`tTimeSignature` holds 294 events (4.9% of 5,977) whose numerator is **1**: `1/4` (133),
`1/8` (99), `1/16` (30), `1/2` (32). Those are not metres. No baroque movement is in `1/16`.

The damage is not confined to the raw table. **74 of 1226 canonical movements report a
numerator-1 value as `vMovement.time_sig`** — 6% of the corpus is serving a nonsense metre
to anything that asks. It is why an English Suite dump reads:

```
 2 ts=1/16  quarters=255.85  n=1734   English Suite No.1 in A_BWV806 - 2.Allemande.mid
 3 ts=1/8   quarters=240.70  n=858    English Suite No.1 in A_BWV806 - 3.Courante.mid
 8 ts=1/4   quarters=383.80  n=1179   English Suite No.1 in A_BWV806 - 8.Bourree.mid
```

An Allemande in 1/16, a Courante in 1/8, a Bourrée in 1/4.

It also inflates the count of movements whose metre changes: 135 by the raw data, **89**
once numerator-1 events are excluded. Every metre-dependent measurement — gait above all —
reads this.

## Repro

```sql
SELECT num, den, COUNT(*) FROM tTimeSignature GROUP BY 1,2 ORDER BY 3 DESC;
-- 4/4 2562 | 3/4 1197 | 3/8 728 | 2/2 219 | 3/2 215 | 12/8 199 | 2/4 184 | 1/4 133 | ...

SELECT COUNT(*) FROM tTimeSignature WHERE num = 1;          -- 294, over 128 sources
SELECT COUNT(*) FROM tTimeSignature WHERE num = 1 AND at_tick = 0;  -- 115
SELECT COUNT(*) FROM vMovement WHERE time_num = 1;          -- 74 of 1226
```

## Cause — not established

Two candidates, and the DB alone cannot separate them:

1. **The files say it.** 128 distinct sources are affected, which points at a family of
   sloppily written MIDI rather than at code, and 4/4 parses correctly in 42.9% of events so
   the parser is not broadly wrong.
2. **The loader mis-reads the denominator.** MIDI stores the time-signature denominator as a
   power of two (byte 4 → 16). A numerator of 1 alongside a plausible denominator is the
   shape a partial mis-parse would produce.

Settling it needs one affected file re-read outside the loader — `Allein Gott in der Hoh sei
Ehr_BWV711.mid` carries `1/4 @0` and is small. That check is the first step of any fix, and
it decides whether the repair is in the loader or in a data filter.

## Why it matters now

The entity-model rework (ENT E13) makes the MIDI the interim source of a movement's metre
wherever the catalogue is silent — which is 1202 of 1226 movements. Whatever the cause, the
filter has to exist before that lands, or the rework inherits the defect and gives it a
`metre_authority = 'midi'` stamp that reads as provenance rather than as doubt.

## Fix direction

If the files say it: reject numerator-1 time signatures at load with a named reason, and
fall back to the next stated signature (or leave the movement's metre unset — an unknown
metre is a better answer than `1/16`).

If the loader says it: fix the parse and re-read; the 294 events become correct metres and
nothing needs filtering.

Either way the check is falsifiable and belongs in certify: *no `tMovement` carries a metre
whose numerator is 1.*
