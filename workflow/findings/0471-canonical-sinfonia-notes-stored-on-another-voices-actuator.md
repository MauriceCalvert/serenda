---
id: 471
slug: canonical-sinfonia-notes-stored-on-another-voices-actuator
severity: medium
disposition: open
scope: corpus.tools.canonical
rules: []
blocked_by: []
---

# canonical.db stores some sinfonia notes on another voice's actuator, so actuator-based analysis misreads the entries

## Problem

The countersubject span mine (`tools/mine_countersubject_span.py`, 2026-09-17) locates exposition entries by
imitation, per actuator. In four of the fifteen sinfonias an entry's first note, or a note in unison with another
voice, sits on the WRONG actuator in `corpus/canonical.db`:

- **BWV 788** (Sinfonia 2): the alto's first note at bar 3 is stored on the bass's actuator.
- **BWV 789** (Sinfonia 3): the alto enters at 3+5/8, but its unison notes (E5 at 3+3/4, D5 at 4+1/4) are stored on
  the soprano's actuator, so no actuator carries the alto's head and no leader is found at all.
- **BWV 792** (Sinfonia 6): the alto's first note (E4) is stored on the bass, so the entries are located an eighth
  late.
- **BWV 801** (Sinfonia 15): the bass entry's first note at bar 4 is stored on the soprano, so the bass statement is
  located a bar early (L = 2 bars instead of 3) and the soprano's window-2 countersubject span reads 14, which
  includes that stray bass note.

The pattern (a unison, or a voice's first note coinciding with another voice's note) suggests the loader's
note-to-actuator split resolves shared or coincident notes by track order, not by the voice that owns them.
That is an inference from four cases, not yet read in the loader.

## Repro

`python tools/mine_countersubject_span.py --db corpus/canonical.db` from the main checkout, then read the
`imitation_located.movements` rows for BWV 788, 789, 792 and 801 in `data/mined/_corpus/countersubject_span.yaml`
(`meta.no_leader` lists 789). The mine's readme section *Known corpus defect* records the notes and onsets. Confirm
against the source MIDI of each movement (`tFile` path) that the note belongs to the other voice.

## Coverage

Four sinfonias found by one analysis that needs a voice's head intact. Not yet surveyed: the other sinfonias, the
inventions, the WTC fugues, any file whose voices share notes in unison.

## Impact

Every actuator-based reading of those movements: entry detection, per-voice spans and contours, the per-actuator
gesture and figure mines. The span law's data carries one polluted line (BWV 801, span 14, in the 2-bar class of
77); it sets no ceiling (BWV 795's 15 does) and moves the draw by one line in 77, so the span law is not blocked.

## Fix sketch

Read `src/corpus/tools/canonical/`'s note-to-actuator assignment for a type-0 / type-1 file where two voices meet
in unison, find where a coincident note is attributed, fix it at source, rebuild with
`tools\corpus\build_canonical.cmd` (certify is its final gate), and re-mine `countersubject_span.yaml` and the other
actuator-based mines.
