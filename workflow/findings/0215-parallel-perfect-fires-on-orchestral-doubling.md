---
id: 215
slug: parallel-perfect-fires-on-orchestral-doubling
severity: medium
disposition: implemented
scope: corpus/tools/canonical/decorate_verticals
rules: [D010]
blocked_by: []
---

# `parallel_perfect` counts orchestral doubling as a counterpoint fault (406,166 hits, ~99% unisons)

## What

`decorate_verticals.motion` flags `parallel_perfect` when two streams move similarly from
one perfect interval into the same perfect interval -- consecutive 5ths/8ves. Over the
retired `bach_clean.db` that meant what it says: the corpus was keyboard, voice-separated,
and two voices in parallel octaves really was a fault.

Over `canonical.db` it does not. The read unit is the `(track, channel)` STREAM, and the
corpus includes cantatas, concertos and orchestral works in which streams **double each
other by design** -- continuo doubling the bass, oboes doubling violins, ripieno doubling
concertino. Two doubling streams produce a parallel unison at every single motion event.

## Measured (full decoration pass over the built corpus, 2026-07-30)

406,166 `parallel_perfect` rows across 864 of 1226 movements. Their actual vertical
interval:

| semitones | rows | reading |
|---|---|---|
| 0 | 269,052 | unison -- literal doubling |
| 12 | 42,982 | octave doubling |
| 24 | 4,348 | double-octave doubling |
| 7 | 1,823 | a real fifth |
| 19 | 1,293 | a real twelfth |

~99% are unison/octave doublings. Fewer than 3,200 rows are fifths at all, and even those
may lie between two streams that double elsewhere.

The rate tracks ensemble size, not compositional quality:

```
streams | movements | parallel-perfects
      2 |       267 |             617
      3 |       347 |           2,050
      6 |       102 |          71,614
     13 |         8 |          35,243
```

BWV 846 Prelude (3 streams, keyboard) reports **0** -- correct, and evidence the detector
itself is sound.

## Repro

```
python -m corpus.tools.canonical.canonical_decorate --db <clone>.db --ran-at <ts>
sqlite3 <clone>.db "SELECT COUNT(*) FROM tMotion WHERE parallel_perfect = 1"   -- 406166
```

Clone the corpus with SQLite's backup API, never `shutil.copyfile` (#0200).

## Why it matters

`tMotion` is a Tier-1 substrate that Tier 2 reads. A fault count dominated by
orchestration would poison any rule mined from it -- "Bach writes consecutive octaves
constantly" is the conclusion a naive consumer would draw, and `roleBraid`-style rules
about independent lines would be learned from doubled ones.

It also silently inverts the measure's usefulness: the movements with the MOST flags are
the ones with the most doubling, i.e. the largest ensembles, not the least careful writing.

## Fix (needs an operator ruling on the musical semantics)

The mechanical part is clear: a stream PAIR that doubles is a different relationship from
a stream pair that is contrapuntally independent, and the corpus can tell them apart --
two streams at a constant unison/octave over a sustained span are doubling.

What is not mine to decide is what the flag should then say. Three candidates:

1. **Mark the relationship, keep the flag** (consistent with the melodic-doubt ruling of
   2026-07-30: flag it, make consumers decide). Add a per-pair `doubling` fact, so a
   consumer must choose whether a fault between doubled streams counts.
2. **Scope the flag to independent pairs**, leaving doubled pairs unflagged. Cleaner
   downstream, but it is a judgement baked into Tier 1, where judgements do not belong.
3. **Leave as-is and document**, treating `parallel_perfect` as "consecutive perfect
   intervals between streams" with no fault claim, and let Tier 2 interpret.

Option 1 matches the standing pattern and keeps Tier 1 free of interpretation. Recommended,
but not applied without a ruling -- the same reasoning applies to `hidden`, which is
measured the same way.

## Resolution

The operator rejected all three options and the premise under them (2026-07-30):

> *"if bach wrote parallel perfects, he knew what he was doing. why are we checking them
> here? on music that we compose it makes sense, not on bach."*

Right, and it dissolves the finding rather than fixing it. `parallel_perfect` and `hidden`
are **verdicts on whether writing is correct**. A corpus layer describes what Bach did; it
does not grade him. The doubling measurement above is then not a defect to be corrected
but evidence the measure never belonged here -- the "fault" rate tracks orchestration,
because there was no fault to find in the first place.

It was also a duplicate: counterpoint faults are checked on the music we GENERATE, by
`src/checker/piece_checker_parallels.py` (`is_parallel_perfect_pair`, `find_pair_parallels`,
`_check_parallel_perfects`). Two implementations of one rule, one of them pointed at a
corpus that is not bound by it (A007).

**Both fields are removed** -- from `decorate_verticals.Motion` and from the `tMotion`
schema. What remains is descriptive: the motion classification (parallel / contrary /
oblique / similar), which characterises texture, and `into_perfect`, which records that a
pair ARRIVED at a perfect consonance -- a fact about repose and cadential arrival,
carrying no claim that it was wrong.

`decorate_passes_test.check_motion_carries_no_fault_verdict` drives consecutive perfect
fifths through the pass and asserts they are recorded as similar motion into a perfect
interval and nothing more, failing if any field whose name contains `parallel` or `hidden`
reappears on the record. That keeps the category error from being reintroduced quietly.

Related standing constraint recorded the same day: nothing above **4 actuators** will ever
be used compositionally. Everything is still analysed, but corpus measurements are to be
read on that slice -- the 406,166 figure above was dominated by works outside it.
