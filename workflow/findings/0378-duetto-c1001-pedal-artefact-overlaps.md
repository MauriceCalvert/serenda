---
id: 378
slug: duetto-c1001-pedal-artefact-overlaps
severity: medium
disposition: open
scope: output
rules: [D010]
blocked_by: []
---

## Problem

`duetto` in C at seed 1001 composes but aborts while engraving. The annotation overlay writer refuses an
artefact list whose labels overlap within one voice
(`src/output/annotation_ly.py:109`, `artefact_lyric_lines`):

```
voice 1 artefact 'pedal' starts at 159/16, inside the previous label which runs to 163/16 --
artefacts within a voice must not overlap
```

The guard is correct (D010: guards detect): a voice is a monophonic strand, so two labels cannot
occupy one instant, and clamping would print a label under the wrong note. The defect is the PRODUCER
of the artefact list, which emitted a `pedal` artefact on voice 1 that begins a quarter-beat inside
the preceding artefact's span. The compose aborts before the `.brief` and `.trace` are written.

## Repro

On master `cfd6d3e3`, and identically on `5a93f623` (before the subject-library repair), so it is not
caused by it:

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1001 --out output\duetto_c1001
```

Stack: `driver_outputs._maybe_engrave` -> `output.engrave.engrave_score` ->
`lilypond_writer.write_lilypond` -> `_score_body` -> `_grand_body` ->
`annotation_ly.artefact_lyric_lines` (assertion at line 109).

## Coverage

Found 2026-09-15 with #0377 while composing the Step-2 duetto baseline of the subject-library repair.
Seed 1000 fails earlier, in the episode renderer (#0377). Other seeds and genres are unmeasured;
`--no-annotate` would not reach the writer, but that hides the producer's overlap rather than fixing it.

## Impact

A duetto that composed cleanly is lost at the engraving edge, with no `.brief` or `.trace` to read.

## Fix sketch

Find the artefact producer that emits `pedal` labels (the annotation builder feeding `Annotation.artefacts`)
and the artefact that ends at 163/16 on voice 1. Establish why the two spans overlap: a pedal label
spanning a note another artefact already labels, or an off-by-a-cell end. Fix it where the spans are
built, and add a must-reject fixture there so an overlapping list cannot be produced.
