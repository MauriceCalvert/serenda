---
id: 220
slug: numerator-one-time-signatures-poison-74-movements
severity: medium
disposition: implemented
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

## Cause — ESTABLISHED 2026-07-31

**The files say it, and a numerator-1 time signature is an ANACRUSIS marker, not a metre.**

The check this finding specified was run: `Allein Gott in der Hoh sei Ehr_BWV711.mid`
re-read outside the loader, from the raw SMF bytes (MThd, then each MTrk's delta-time /
status stream, extracting only `FF 58`):

```
E:/Music/midi/Bach/Allein Gott in der Hoh sei Ehr_BWV711.mid  format=1 ppq=192
   trk=0 tick=0    raw=01 02 24 08  -> 1/4
   trk=0 tick=192  raw=03 02 24 08  -> 3/4
```

`01 02 24 08` is numerator 1, denominator 2^2, 36 clocks per click, 8 demisemiquavers
per crotchet — a well-formed event that says 1/4. The loader's parse is correct and
must not change. What it means is visible in the second event: the metre becomes 3/4 at
tick 192, which at ppq=192 is exactly one crotchet later. The chorale prelude opens with
a one-crotchet upbeat and the sequencer wrote that pickup as its own short bar.

That generalises across the corpus. Of the 285 numerator-1 events that have a successor,
**269 (94.4%) are followed by a real metre exactly one such "bar" later** — the pickup
span computed as `ppq * 4 * num / den`:

```
numerator-1 events: 294   at_tick=0: 115   successor: 285   last-in-track: 9
successor EXACTLY one bar later: 269 (94.4%)
```

The 16 residue are the same species with a longer pickup (`1/4` restored two crotchets
later, `1/2` restored two minims later — the Gavotte/Bourrée II section breaks in
`bwv808f`, `bwv808g`, `bwv811f`, `bwv811g`), and 9 are trailing events with no successor.

So neither branch of the finding's two candidates is right as stated: it is not sloppy
MIDI and it is not a mis-parse — it is a **correct encoding of a pickup bar** that only
becomes a defect when something reads it as the movement's metre.

## Fix — where it lands

Not a data filter over `tTimeSignature`, and not a parser change. The events are given
data and are read faithfully; the defect is in the *metre reading*, so that is where the
repair goes (fix at source):

- `canonical_constants.METRE_MIN_NUMERATOR = 2`, with the measurement above as its
  rationale;
- `tMovement` CHECKs `time_num IS NULL OR time_num > 1`, and `tMovementMetre` CHECKs
  `num > 1`, so a numerator-1 metre cannot be written at all;
- the movement's metre is the first stated signature at or before its start whose
  numerator is not 1, and `metre_authority` records whether the catalogue or the MIDI
  supplied it (E13);
- certify gates it — *no movement carries a metre whose numerator is 1* — with a reject
  fixture, per E008.

The schema half of that is written (`canonical_schema.py`, `canonical_constants.py`); the
reading half lands with the loader rework, which is what computes a movement's metre.
Disposition stays `open` until that lands and certify runs green over it.

## Resolution

Implemented 2026-07-31 on `s/entity-model`, in the metre READING rather than in the data
or the parser -- the events are given and are still read faithfully.

- `canonical_constants.METRE_MIN_NUMERATOR = 2`, carrying the measurement as its rationale.
- `tMovement` CHECKs `time_num IS NULL OR time_num > 1`; `tMovementMetre` CHECKs `num > 1`.
  A numerator-1 metre cannot be written at all.
- `plan_metre` takes the first stated signature at or before the movement's start whose
  numerator is not 1, and `metre_authority` records whether the catalogue or the MIDI
  supplied it. Where neither does, the metre is unset and the authority is `none` -- an
  unknown metre is a better answer than 1/16.
- certify inv 4 gates it, with two reject fixtures (a numerator-1 metre on a movement, and
  one on a metre change).

Measured over the rebuilt corpus: **0 movements carry a numerator-1 metre**, against 74 of
1226 before. Metre authority over 1,976 movements is midi 1,816 / none 138 / catalogue 22.
The English Suite dump that opened this finding now reads 4/4, 3/4 and 2/2 where it read
1/16, 1/8 and 1/4.
