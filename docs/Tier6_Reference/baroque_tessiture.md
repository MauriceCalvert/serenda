# Baroque instrument tessiture

*A visual reference of the playable compass of every instrument in the
Sérenda library, derived from `data/instruments/*.yaml`. Snapshot as of
2026-06-27.*

![Tessitura chart: 29 baroque instruments as horizontal range bars on a MIDI
0–127 axis, sorted highest to lowest, coloured by family — blue wind, red
string, green keyboard.](baroque_tessiture.svg)

---

## What this shows

Each bar is one instrument's full playable range, plotted on a MIDI pitch
axis (ticks at every C, with the MIDI number beneath). Instruments are sorted
by their lowest note, highest first, so the chart reads treble-to-bass top to
bottom. Bars are coloured by family:

- **wind** (blue) — every aerophone: recorders, flute, the oboe family,
  bassoon, cornett, natural horn, natural trumpet, sackbuts.
- **string** (red) — bowed (violin family, viols) and plucked (lute, theorbo,
  baroque guitar).
- **keyboard** (green) — harpsichord, clavichord, organ.

## Source of truth

Ranges come straight from the `range: [low, high]` of each instrument's
primary actuator in `data/instruments/*.yaml`. For the three keyboards the bar
is the **union of both hands** (right- and left-hand actuators), i.e. the full
manual compass:

- harpsichord `F1–F6` (left hand `F1`, right hand to `F6`)
- clavichord / organ `C2–C6`

The schema and the meaning of every field are defined in
[`../Tier2_Architecture/playability.md`](../Tier2_Architecture/playability.md);
this chart is a derived snapshot, not a second source. If a YAML range changes,
regenerate the SVG rather than hand-editing it. The modern `keyboard`
(`piano.yaml`) is excluded — it is not a Baroque instrument.

## A note on the bottom of the chart

Sorted strictly by lowest note, the **sopranino recorder** is first as
expected, but the **organ is not last**: by the project data, three continuo
instruments descend below the organ's manual-only compass (`C2`) — theorbo
(`G1`), harpsichord (`F1`) and violone (`D1`, the 16′ floor). The organ's
pedals are deliberately omitted from the model (operator ruling, see
`playability.md` and `data/instruments/organ.yaml`); were a pedalboard added it
would extend the organ to the true bottom of the ensemble.

## The data

| instrument | family | low | midi | high | midi |
|---|---|---|---:|---|---:|
| sopranino recorder | wind | F5 | 77 | D7 | 98 |
| soprano recorder | wind | C5 | 72 | B6 | 95 |
| alto recorder | wind | F4 | 65 | E6 | 88 |
| natural trumpet | wind | D4 | 62 | D6 | 86 |
| concert flute | wind | C4 | 60 | G6 | 91 |
| oboe | wind | C4 | 60 | C6 | 84 |
| tenor recorder | wind | C4 | 60 | B5 | 83 |
| cornett | wind | A3 | 57 | C6 | 84 |
| oboe d'amore | wind | A3 | 57 | A5 | 81 |
| violin | string | G3 | 55 | C6 | 84 |
| oboe da caccia | wind | F3 | 53 | F5 | 77 |
| bass recorder | wind | F3 | 53 | E5 | 76 |
| treble viol | string | D3 | 50 | C6 | 84 |
| natural horn | wind | D3 | 50 | D6 | 86 |
| baroque guitar | string | C3 | 48 | C6 | 84 |
| viola | string | C3 | 48 | A5 | 81 |
| alto sackbut | wind | A2 | 45 | D5 | 74 |
| tenor viol | string | G2 | 43 | G5 | 79 |
| tenor sackbut | wind | E2 | 40 | C5 | 72 |
| bass viol | string | D2 | 38 | C5 | 72 |
| clavichord | keyboard | C2 | 36 | C6 | 84 |
| organ | keyboard | C2 | 36 | C6 | 84 |
| lute | string | C2 | 36 | A5 | 81 |
| cello | string | C2 | 36 | D5 | 74 |
| bassoon | wind | Bb1 | 34 | A4 | 69 |
| bass sackbut | wind | Bb1 | 34 | F4 | 65 |
| theorbo | string | G1 | 31 | C5 | 72 |
| harpsichord | keyboard | F1 | 29 | F6 | 89 |
| violone | string | D1 | 26 | C4 | 60 |
