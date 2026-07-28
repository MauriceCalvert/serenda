---
id: 0203
slug: durationdoubt-null-is-an-unnamed-third-state
severity: medium
disposition: open
scope: gestures/tools/bach_clean, docs/Tier3_Design
rules: [D003, E007]
blocked_by: []
---

# `tNote.durationDoubt` is tri-state, and its NULL — a quarter of the corpus — is unnamed

## Repro

```sql
SELECT durationDoubt, COUNT(*) FROM tNote GROUP BY 1;
-- NULL  257181     <- 24.7% of the corpus
-- 0     777422
-- 1       5470
```

`durationDoubt` reads as a boolean "is this duration a guess?". It is not. Three states:

| value | notes | meaning |
|---|---|---|
| `0` | 777,422 | D8 recovery ran and checked out |
| `1` | 5,470 | D8 recovery ran and was a guess |
| `NULL` | **257,181** | **recovery never ran — `Duration` is the original binary-ladder value** |

The NULL state is the one that matters, and it is the one nothing names. `durations.py:55`
only ever `UPDATE`s the notes of a piece it rewrites, so every note of a piece skipped by
`SKIP_META` or refused by `DOUBT_BUDGET` keeps the column's `ALTER TABLE` default. NULL is
a *side effect of not writing*, never an authored value.

That side effect is load-bearing: `p7_certify.py:91` uses `durationDoubt IS NOT NULL` as its
definition of "rewritten piece" to scope the `Duration <= IOI` gate. So the meaning exists and
is already depended upon — it is simply undeclared.

**The trap.** The obvious consumer filter is `durationDoubt = 0`, or `IS NOT 1`, or
`COALESCE(durationDoubt, 0) = 0`. All three admit the NULL block:

```sql
SELECT SUM(durationDoubt IS NULL OR durationDoubt = 0), COUNT(*) FROM tNote;
-- 1034603 / 1040073   -> 99.5% "clean"
```

A consumer is told 99.5% of the corpus has trustworthy durations. **74.7% does.** The other
24.7% is exactly the population §2.2 of the spec condemned: quantised to the binary ladder,
100% of dotted notes distorted, no tuplet recoverable. `NULL` is not "probably fine, unchecked";
it is "known to be the damaged encoding we built this project to repair".

Scale of the affected slice — 196 of 882 pieces, whole-piece uniform (D9 holds, no piece is
part-old and part-new):

| cause | pieces | notes |
|---|---|---|
| over `DOUBT_BUDGET` (2%) | 185 | 223,328 |
| `SKIP_META` (`timing_unreliable`, `bar_unreliable`) | 11 | 33,853 |

Affected pieces are not marginal — `BWV0803 Duetto in F Major`, `BWV0804 Duetto in G Major`,
`BWV1048 Allegro in G Major`, and the `BWV0812` French Suite movements are all in the block.

## Why this is a defect and not a documentation gap

The D9 *ruling* is documented (`requantisation_spec.md` §295–297: over-budget pieces "left
untouched on the binary ladder"). What is nowhere written is that this ruling **surfaces in the
schema as a NULL**. The spec describes the policy; the DB expresses it through an absence.
Nothing connects them, so the honesty the spec claims — "declared rather than hidden"
(§811–813) — does not survive into the artefact a consumer actually reads. A quarter of the
corpus is distinguishable from repaired data only by a reader who already knows to test
`IS NULL` and already knows what that implies.

D003 requires the trace to debug without the source. Here the DB cannot even be *read*
correctly without the source.

## Proposed resolution

Not a data fix — the data is correct, and re-running recovery on the over-budget pieces is
precisely what D9 forbids. The fix is to make the third state legible:

1. **Name it.** Give the state an explicit value rather than an absence — e.g. a `2`
   ("not recovered"), or a sibling `durationSource` column (`recovered` / `ladder`), written
   for every note including the skipped pieces, so no meaning rides on NULL.
2. **Certify it.** Add a gate asserting `durationDoubt IS NOT NULL` for every note once (1)
   lands, and a gate asserting the whole-piece uniformity D9 promises (currently true but
   unchecked — it is the invariant that makes the flag interpretable at all).
   Per E007 both ship with fixtures they must reject: a part-old/part-new piece, and a note
   left unmarked.
3. **Document it** in `requantisation_spec.md` §D9 and in
   [`gestures/corpus/bach_clean.md`](../../gestures/corpus/bach_clean.md), stating the
   consumer rule plainly: *durations are trustworthy only where the flag says recovered;
   an unmarked note is the unrepaired binary-ladder value, not a clean one.*

Until (1) lands, any consumer reading `Duration` must filter on `durationDoubt IS NOT NULL`,
not on `= 0`.

## Context

Found while documenting the schema in `gestures/corpus/bach_clean.md` (@07a3872): the column
was gone through field by field and the NULL block did not match the column's name. Successor
to the requantise project (#0194, #0201).
