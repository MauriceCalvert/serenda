---
id: 360
slug: raised-seventh-sounds-over-the-submediant
severity: medium
disposition: open
scope: realizer.spun_gesture
rules: [L030, D010]
blocked_by: []
---

## Problem

In a MINOR local key the running figure places the RAISED seventh on a strong beat over a chord
that does not contain it. The raise is right for the dominant and wrong for everything else, and
nothing downstream distinguishes the two: the checker reports the piece **error-clean**.

Surfaced by Bob (isolated perceptual read, 2026-09-05) on an unrelated A/B: *"the note it starts
on is sour: it sits a hair off the note the bar wants, then the very next note corrects it"*, and
his own root -- *"every F-sharp falls on the sawtooth's leap-bottom; that is where the wrong note
is being chosen"* -- which the data confirms.

## Repro

```
compose --genre prelude --home-key Bb --seed 1023
```

Bars 13-19 sit in **G minor**. Reading the planned chord off the `.trace` against the `.note`
(both in the piece's internal sharp spelling, so `D#` is E-flat and `A#` is B-flat -- those are
DIATONIC in G minor and not the issue):

| bar | beat | note | planned chord | verdict |
|---|---|---|---|---|
| 14 | 1.00 | F#5 | `Gm:D#` (E-flat: E-flat/G/B-flat) | **wrong** -- raised 7 over the submediant |
| 16 | 1.00 | F#4 | `Gm:D#` | **wrong** |
| 16 | 2.75 | F#5 | `Gm:D#` | **wrong** |
| 16 | 3.00 | F#5 | `Gm:D#` | **wrong** |
| 19 | 1.00 | F#4 | `Gm:D` (D major -- the dominant) | **correct**, F-sharp is its third |

Four wrong, one right, and the right one proves the raise itself is not the defect: it is the
raise applied without reference to the chord underneath. All four wrong instances land on the
figure's leap-bottom (beats 1.00 and 2.75), which is the structural position Bob identified --
one decision taken four times, not four accidents.

Bar 14 also puts F#5 a beat and a half from F-natural6, and F-natural sounds either side in bars
13 and 15: a direct false relation inside the span.

Not confined to this seed. `--seed 1077` puts `D#5` (E-flat) on beat 1.00 of bar 8 over `Dm:C`,
where neither the D minor scale nor the C chord holds it -- same shape, different pitch, so the
mechanism is not F-sharp-specific.

## Why the checker misses it

`compose` reports `0 error(s), 0 warning(s)` on this piece. A chromatic non-chord-tone struck on
a downbeat and left unresolved is exactly what `R.metricConsonance` exists to catch, so either the
rule does not read the raised degree as chromatic in a minor local key, or the strong-beat test
does not reach the figure's leap-bottom. **Establish which before changing any generator** (D010:
guards detect, generators prevent -- both halves are implicated here and the checker gap is the
one that let it ship).

## What this is NOT

Not `#0359` (the solo carrier) and not caused by it: the A/B that surfaced it differs only inside
the two solo bars, and every bar named above is byte-identical across it. It is pre-existing on
`master` at `ab880463`.

## Fix sketch

Root-cause first, and the honest starting question is whether the raise is decided at all or is a
by-product of the leap-bottom's interval arithmetic landing on the leading tone. Then: the raised
seventh belongs to the dominant function, so the figure's chromatic degree wants to be a function
of the slot's chord (`HarmonicSlot`), not of the local key alone. Do not special-case the four
bars. Bob's own summary is the acceptance test -- one wrong decision, made once, in one place.

## Relation

- Bob flagged, in the same read, that this piece's **close has no root-position dominant** (bar 25
  reaches F only mid-run; the final bass motion is 2-1, with no leading-tone resolution in either
  voice). That is a separate claim in a crowded area -- `#0346`, and
  `two-voice-close-hammers-the-final-tonic` -- and is NOT filed here; it needs checking against
  those before it earns an id of its own.
