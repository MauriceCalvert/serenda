---
id: 0311
slug: cell-mine-drops-the-leading-rest
severity: high
disposition: implemented
scope: src/analysis/device/extract_cell_vocab.py, data/grammars/device_schedule/preludes_cells.yaml
rules: [E007]
blocked_by: []
---

# The cell mine measures from the first NOTE, not the bar line — so BWV 846's own figure is unreachable

> Authored as #0306 on `s/prelude-arch`; renumbered to **#0311** here after rebasing onto `master`,
> which already carries different findings at #0306 (idiom-axis), #0309 (engine-suite-uncollectable)
> and #0310 (cadence-grid). The `s/prelude-arch` copy is now superseded by this one.

## Repro

`data/grammars/device_schedule/preludes_cells.yaml` held BWV 846's cell as twelve notes:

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

## Resolution (2026-08-16)

**The last duration is measured from the bar line, not the first note.** In
`extract_cell_vocab._bar_group_cell` the final IOI now wraps to the next statement's first onset by
adding the leading rest back in:

```python
lead_rest = onsets[0] - bar_start
durations = ([b - a for a, b in zip(onsets, onsets[1:])]
             + [bar_end - onsets[-1] + lead_rest])
```

The bar cell's total span is now exactly the bar length for every cell, so `_reduce_statement`
sees k identical statements wherever the source stated one. Cells whose voice opens on the bar line
(`lead_rest == 0`) are byte-unchanged; only the leading-rest cells move.

**Re-mined and re-promoted** via `tools/analyse.cmd --genre prelude --max-actuators 4 --name
preludes` (ENGINE GREEN, 96 movements, 46 cells) → `data/mined/preludes/cell_vocabulary.yaml`,
promoted to `data/grammars/device_schedule/preludes_cells.yaml`. Exactly seven cells changed shape,
all in-family; admission unchanged at 46:

| cell | metre | before | after |
|---|---|---|---|
| 846, 846a | 4/4 | span 7/8, 12-note blob | **span 1/2, `(2,3,-5,2,3)`, `[1/16 ×5, 3/16]`** — tiles 4/4 twice |
| 922 | 4/4 | span 15/16 | span 1/2 `(-7,7,-7)` — reduces to a sub-bar statement |
| 872, 924a | 4/4 | span 15/16 | span 1 (whole bar) |
| 818a | 2/2 | span 15/16 | span 1 (whole bar) |
| 876 | 9/8 | span 1 (spuriously tiled a 4/4 bar) | span 9/8 (its true bar) — correctly leaves the 4/4 pool |

BWV 846's figure is now in the drawable pool. The `_fits_metre`-admitted pool at 4/4 rose 18 → 23,
and the drawable pool (also past `no_repeat`) 15 → 20 (12 whole-bar, 8 rotate), carrying 14 distinct
rhythms. 846 sits at 12 notes/bar — below the density floor, so reachable but not preferred; the
half-bar arpeggio is genuinely sparser than a wall-to-wall toccata, which is a true property of 846,
not a defect. The default-drawn cell for existing prelude seeds is unchanged (dense-first ranking
untouched), so this is a pool *widening*, ear-gated at the first piece that draws a newly-admitted
cell — not a silent surface swap.

**Verification.** New must-reject fixture
`check_a_voice_that_rests_at_the_bar_line_yields_a_bar_dividing_statement` in
`tests/analysis/cell_vocab_mine_test.py` (14/14 green): a bar whose voice enters on slot 3 now
yields a span-1/2 statement that divides the 4/4 bar; the pre-fix mine emitted the 7/8 blob it
rejects. Pipeline confirmed: `compose --genre prelude --home-key C` seeds 1000–1003 all compose to
full artefacts (`chord_not_stated` errors are the known VM instrument, not a regression).

**Docs corrected in the same commit.** `device_schedule_cells._fits_metre`'s false "846 exclusion is
deliberate and costed" claim; the module docstring's stale drawable-pool count; and
`planner_authority.md` (the `_rejected` "do not admit 846" entry marked superseded — the 38.9%
unmoored figure was measured on the mis-mined 7/8 blob, never on 846's real span-1/2 figure — plus
the two stale 4/4-pool count passages). `harmonic_grammar_campaign.md` is left intact as the frozen
measurement log.
