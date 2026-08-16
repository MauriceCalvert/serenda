---
id: 0306
slug: cell-mine-drops-the-leading-rest
severity: high
disposition: open
scope: src/analysis/device/extract_cell_vocab.py, data/grammars/device_schedule/preludes_cells.yaml
rules: [E007]
blocked_by: []
---

# The cell mine measures from the first NOTE, not the bar line — so BWV 846's own figure is unreachable

## Repro

`data/grammars/device_schedule/preludes_cells.yaml` holds BWV 846's cell as twelve notes:

```yaml
intervals: [2, 3, -5, 2, 3, -5, 2, 3, -5, 2, 3]
durations: [1/16, 1/16, 1/16, 1/16, 1/16, 3/16, 1/16, 1/16, 1/16, 1/16, 1/16, 1/16]
```

Span = 11 x 1/16 + 3/16 = **7/8**. `device_schedule_cells._fits_metre` requires the statement to
divide the composing bar, and 7/8 does not divide 4/4 — so **the canonical C-major prelude figure
can never be drawn at 4/4**, in any genre, at any seed.

The intervals are correct: `(2, 3, -5)` repeating is a root-position triad arpeggiated over a sixth
— G–C–E, G–C–E, the figure everyone knows. Only the DURATIONS are wrong, and only the last one.

## Root cause — one omission, two symptoms

`analysis/device/extract_cell_vocab._bar_group_cell`:

```python
durations = [b - a for a, b in zip(onsets, onsets[1:])] + [bar_end - onsets[-1]]
```

The interior durations are inter-onset intervals; the final one runs to `bar_end`. Both are
measured from **`onsets[0]`, the voice's first NOTE** — not from the bar line.

BWV 846's soprano rests for the first two semiquavers of every half-bar (the bass states its minim
and the inner voice its dotted crotchet there; the figure enters on slot 3). So the extractor:

1. **drops the leading rest, 2/16**, from the span — 14/16 where the true period is 16/16; and
2. gives the final note `bar_end - onsets[-1]` = **1/16**, where its real interval to the next
   statement's first onset is **3/16** (1/16 to the bar line, then 2/16 of rest).

Both are the same omission seen from either end.

**The second symptom is what destroys the reduction.** `_reduce_statement` looks for k identical
duration groups. With the mined durations the two half-bar groups are `[1,1,1,1,1,3]/16` and
`[1,1,1,1,1,1]/16` — they differ in the last element, so no period is found and a 12-note blob is
emitted instead of the real statement.

## Proof, run against the shipped reducer

```
AS MINED       span 7/8  -> (2,3,-5,2,3,-5,2,3,-5,2,3)   12 notes, no reduction, REJECTED
REST COUNTED   span 1    -> (2, 3, -5, 2, 3)              6 notes
                            durations [1/16 x5, 3/16], span 1/2 -> tiles 4/4 exactly twice, DRAWABLE
```

Counting the rest fixes both at once: the groups become identical, `_reduce_statement` finds k=2,
and the emitted statement is the six-note figure at a span that divides the bar.

## Scale

Every cell whose voice rests at the bar line is short by exactly the rest. In
`preludes_cells.yaml`, the signature is a span just under a round value:

| cell | mined span | short by |
|---|---|---|
| 846, 846a | 7/8 | 2/16 |
| 818a, 872, 922, 924a | 15/16 | 1/16 |

Six cells, including **both readings of the canonical prelude figure**. The gate admits 15 of 46
cells at 4/4 today; these are wrongly outside it.

An accompanied figure resting at the barline is not an edge case — it is the normal shape of the
texture this slice is mined from, so the loss is biased toward exactly the cells a prelude wants.

## Not the gate's fault

`_fits_metre` is correct and must stay: a statement that does not divide the bar cannot tile it.
Its docstring calls the 846 exclusion "deliberate and costed" — that describes a symptom as a
decision. The gate is right; its INPUT is wrong.

## What a fix must address

- **Measure the statement's period from the bar line**, or equivalently make the last duration the
  IOI to the next statement's first onset (wrapping into the following bar) rather than to
  `bar_end`. The two are the same change stated from opposite ends; pick one and say which.
- **A leading rest is part of the cell's rhythm, not padding.** 846's figure is 6 notes in an 8-slot
  period. Whatever the fix emits must preserve that — a 6-note statement of span 1/2 — because a
  cell tiled contiguously into 8 slots would fill the two slots the bass and inner voice need.
  Check what `spun_gesture` does with a statement whose durations do not sum to its note count's
  worth of grid before assuming the drawn cell will render as mined.
- **Re-mine and re-promote.** The artefact is data; the code fix alone changes nothing until
  `tools/analyse.cmd` re-emits `cell_vocabulary.yaml` and it is promoted. That widens the pool for
  every genre with `cell_source: mined`, so the prelude and invention surfaces both move — an ear
  gate, not a silent swap.
- **Must-reject fixture:** a synthetic bar whose voice enters on slot 3 must produce a statement
  whose span divides the bar; the current extractor fails it.

## Why it matters

Found while restoring the WTC 846 phase-bank Form to compose against BWV 846 and measure the
difference (`docs/Tier3_Design/vm_migration.md` § 5.6). The composed piece drew BWV 855's stepwise
running figure and the operator's verdict was immediate: the bass matched Bach, the soprano had "no
resemblance whatsoever". It could not have resembled it — the figure it was imitating is not
drawable.
