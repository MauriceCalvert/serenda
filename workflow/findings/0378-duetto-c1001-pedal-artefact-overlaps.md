---
id: 378
slug: duetto-c1001-pedal-artefact-overlaps
severity: medium
disposition: implemented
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
the preceding artefact's span. The compose aborts before the `.brief` and `.trace` are written. (Corrected
2026-09-15, #0377: the `.brief` is now written at the subject draw, and a refused compose writes its `.trace`
closed by the refusal, so this abort leaves both.)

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

A duetto that composed cleanly is lost at the engraving edge, with no `.trace` to read (its `.brief`, written
at the draw since #0377, names the subject).

## Fix sketch

Find the artefact producer that emits `pedal` labels (the annotation builder feeding `Annotation.artefacts`)
and the artefact that ends at 163/16 on voice 1. Establish why the two spans overlap: a pedal label
spanning a note another artefact already labels, or an off-by-a-cell end. Fix it where the spans are
built, and add a must-reject fixture there so an overlapping list cannot be produced.

## Resolution

**Root (2026-09-15).** The producer is the detector, `theory.artefact_detect.detect`, and the cause is not
an off-by-a-cell end. The detector read each voice as a plain onset-sorted list of notes. The engine's voice
model admits exactly ONE same-voice simultaneity: an equal-duration co-onset double-stop, the duetto's
pseudo-third (Device D, bicinium_genre.md S3.3a). Its lowest member is the line, as the piece checker
(`_split_by_voice`) and the engraver (`output.chord_group`) read it. The detector read the chord as
successive notes instead, which did two things:

1. Each member had its chord PARTNER as a neighbour. Adjacency failed, the step geometry fell silent, and a
   member foreign across a slot change fell through to `pedal`, whatever its real resolution.
2. Every member got a label of its own, so one instant of one strand carried two labels.

A 1/4-long double-stop at 159/16 whose two members both turn foreign at the barline gives exactly the
reported "'pedal' starts at 159/16, inside the previous label which runs to 163/16". The two labels share an
onset; the error did not come from a label starting a quarter-beat late. No other same-voice overlap can
reach the writer: the checker and `output.rest_fill` both refuse a partial overlap first.

**Repro.** The original command no longer fails on `5bf772b7`, because the subject changed. Duetto C and G
at seeds 1000-1006 composed and engraved without the abort: 11 pieces, 14 double-stops, none labelled.
C/1002, G/1002 and G/1005 raise earlier, in generation, which is separate. The repro is therefore
unit-level: `check_a_double_stop_is_read_as_its_head_line` (a head A4 with upper C6 held from IV into V,
the head stepping down). On the unfixed detector it produced two `pedal` labels at 3/8 in voice 0, and
`check_the_labels_of_a_double_stop_engrave` failed at `annotation_ly.py:109` with the finding's own message
("starts at 3/8, inside the previous label which runs to 5/8").

**Fix, at the producer.** The line reading moved out of the checker into `src/theory/voice_line.py`
(`voice_lines`), since `theory` may not import `checker` (A009).
`checker.piece_checker_timeline._split_by_voice` now delegates to it with the same verdicts, and `detect`
reads it too, so one statement of the rule serves both (L017). A double-stop now carries at most ONE
label, its head's, named by the head's real neighbours. A partial overlap, or a co-onset pair of unequal
duration, is refused at the detector (D008), so the producer can no longer emit an overlapping list. The
writer guard is unchanged. Docs updated: bicinium_genre.md S9.2, continuo_realization.md S2.2,
`src/theory/_readme.md`, and the `pseudo_third` / `piece_checker_timeline` docstrings.

**Tests.** Four new checks in `tests/artefact_detect_test.py`:

- the repro;
- the end-to-end engrave through `artefact_lyric_lines`;
- two must-reject fixtures at the producer: a partial overlap in one voice, and an unequal-duration
  co-onset pair.

All four failed on the unfixed code. Targeted gate: `artefact_detect`, `duetto_devices`,
`masked_resolution`, `piece_checker_walk`, `annotation_sink`, `annotation_build`, `annotation_engrave`,
79 passed. Lawcheck clean. M008 counted directly: `voice_line` 21 SLOC, largest function 11;
`artefact_detect` 57, largest function 18.

**Confirming compose** (duetto C/1001, prediction written first; all of it held):

- `.note`, `.mid` and `.human.mid` are byte-identical with and without the change.
- The checker verdict is unchanged: 0 errors, 1 warning.
- Engraving completes.
- `.artefacts` changes by exactly `FREE (38)` -> `FREE (39)` plus `bar 49 beat 2.50 voice 1`. That new label
  is the head E2 of the bar-49 double-stop {E2, G3}, which leaps from G2 and back to G2 under V. Before the
  fix its partner hid it.

**Open for the operator (additive, not blocking).** An UPPER double-stop member is never labelled, by the
same convention that makes it invisible to the checker. Naming a dissonant upper member as well would
need a policy for two kinds at one instant on one strand. That is his call.

Commit pending operator approval.
