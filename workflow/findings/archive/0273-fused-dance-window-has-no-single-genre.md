---
id: 273
slug: fused-dance-window-has-no-single-genre
severity: low
disposition: wontfix
scope: corpus
rules: []
blocked_by: []
---

# BWV 817/5 fuses two dances into one movement window

## Repro

```bash
.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('file:corpus/canonical.db?mode=ro',uri=True); print(*c.execute(\"select catalog_number,ordinal,movement_title from vMovement where catalog_number='817' order by ordinal\"),sep='\n')"
```

Ordinal 5 of BWV 817 (French Suite No. 6, Altnickol version) is titled
`Polonaise and Menuet` and is ONE `tMovement` row. The Polonaise and the Menuet are two
dances and two movements of the suite; the source's marker windows do not separate them, so
the loader plans one window for both.

## Why it surfaced now

The genre vocabulary (`tGenre`, certify invariant 16, 2026-08-03) refuses a compound genre on
a movement: a compound names two forms, so it names the WORK. The catalogue record carried
`genre: polonaise-and-menuet`, which was the only movement-level compound in the corpus and
which the gate now rejects. The genre has been removed from the record — the movement states
no single form because it *has* no single form — but that treats the symptom.

The defect is the SEGMENTATION, not the genre. A movement is the unit (E2), and this row is
two of them. Downstream: the suite reads as 7 movements where the work has 8, `is_complete`
sees a contiguous 1..7 and calls the enumeration whole, and any per-movement measurement
(gait, contour, cadence) averages a polonaise and a menuet together.

## What a fix needs

A split at the seam, which means finding it — the two dances are in different metres, so a
metre change inside the window is the candidate signal (`tMovementMetre` already records
them). Splitting also renumbers ordinals 6 and 7 of BWV 817 and adds a catalogue movement
record, so it is a load-pass change verified by a rebuild, not a patch.

Deliberately NOT fixed alongside the vocabulary: blanking the genre is correct on its own
terms (the window has no single form whatever the segmentation does), and a segmentation
change needs its own rebuild and its own measurement.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: low-value data judgement -- one fused-dance corpus window is a curiosity, not worth its own session now.
