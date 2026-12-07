# Baroque instrument tessiture

*A visual reference of the playable compass of every instrument in the
Sérenda library, derived from `data/instruments/*.yaml` by
`tools/tessiture_chart.py`. Chart regenerated 2026-07-12; the data table below
re-read from the YAMLs 2026-12-07.*

![Tessitura chart: baroque instruments as horizontal range bars on a MIDI
0–127 axis, sorted highest to lowest, coloured by family — blue wind, red
string, green keyboard.](baroque_tessiture.svg)

The chart above shows the 20 instruments of its 2026-07-12 render; the table
below is the current library of 22. The chart takes the 22 at its next
regeneration, once `tools/tessiture_chart.py` classes the three-actuator
`organ_two_manual` (two manuals and a pedalboard) as a keyboard.

---

## What this shows

Each bar is one instrument's full playable range, plotted on a MIDI pitch
axis (ticks at every C, with the MIDI number beneath). Instruments are sorted
by their lowest note, highest first, so the chart reads treble-to-bass top to
bottom. Bars are coloured by family:

- **wind** (blue) — the aerophones: recorders, flute, oboe, bassoon, natural
  horn, natural trumpet.
- **string** (red) — the bowed violin family and viols, and the plucked harp.
- **keyboard** (green) — harpsichord, clavichord, organ, two-manual organ.

## Source of truth

Ranges come straight from the `range: [low, high]` of each instrument's
actuators in `data/instruments/*.yaml`. For the keyboards the bar is the
**union of the actuators** (both hands, or manuals and pedalboard), i.e. the
full compass:

- harpsichord `F1–F6` (left hand `F1`, right hand to `F6`)
- clavichord `C2–C6`; organ `C2–C7` (a true 8′ manual, operator ruling 2026-08-24)
- two-manual organ `C2–C6` (two manuals `C2–C6`, pedalboard `C2–D4`,
  `organ_two_manual.yaml`)

The schema and the meaning of every field are defined in
[`../Tier2_Architecture/playability.md`](../Tier2_Architecture/playability.md);
this chart is a derived snapshot, not a second source. If a YAML range changes,
regenerate the SVG with `tools/tessiture_chart.py` rather than hand-editing it
(`--check` fails when the committed SVG is stale). The modern `keyboard`
(`piano.yaml`) is excluded — it is not a Baroque instrument.

## A note on the bottom of the chart

Sorted strictly by lowest note, the **soprano recorder** is first, but the
**organ is not last**: by the project data, three continuo instruments descend
below the organ's manual-only compass (`C2`) — harp (`G1`), harpsichord (`F1`)
and violone (`D1`, the 16′ floor). The one-manual `organ.yaml` models the
manuals only (operator ruling, see `playability.md` and
`data/instruments/organ.yaml`). The pedal lives in `organ_two_manual.yaml`,
whose pedalboard is Bach's `C`–`d′` board written at 8′ pitch (`[36, 62]`), so
it shares the manuals' floor of `C2`.

## The data

| instrument | family | low | midi | high | midi |
|---|---|---|---:|---|---:|
| soprano recorder | wind | C5 | 72 | B6 | 95 |
| alto recorder | wind | F4 | 65 | G6 | 91 |
| concert flute | wind | C4 | 60 | G6 | 91 |
| oboe | wind | C4 | 60 | C6 | 84 |
| tenor recorder | wind | C4 | 60 | B5 | 83 |
| natural trumpet | wind | A3 | 57 | C6 | 84 |
| violin | string | G3 | 55 | C7 | 96 |
| bass recorder | wind | F3 | 53 | E5 | 76 |
| treble viol | string | D3 | 50 | C6 | 84 |
| natural horn | wind | D3 | 50 | F5 | 77 |
| viola | string | C3 | 48 | A5 | 81 |
| great bass recorder | wind | C3 | 48 | B4 | 71 |
| tenor viol | string | G2 | 43 | G5 | 79 |
| bass viol | string | D2 | 38 | C5 | 72 |
| organ | keyboard | C2 | 36 | C7 | 96 |
| clavichord | keyboard | C2 | 36 | C6 | 84 |
| two-manual organ | keyboard | C2 | 36 | C6 | 84 |
| cello | string | C2 | 36 | D5 | 74 |
| bassoon | wind | Bb1 | 34 | A4 | 69 |
| harp | string | G1 | 31 | G6 | 91 |
| harpsichord | keyboard | F1 | 29 | F6 | 89 |
| violone | string | D1 | 26 | C4 | 60 |
