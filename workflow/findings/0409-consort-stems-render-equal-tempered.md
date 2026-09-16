---
id: 409
slug: consort-stems-render-equal-tempered
severity: high
disposition: open
scope: publisher
rules: []
blocked_by: []
---

## Problem

A consort render can pass `reaper_render`'s temperament check while two of its three voices sound in
EQUAL temperament. The check measures the whole mix; the tempered voices carry the average.

Measured 2026-09-15 on the flute + harpsichord sinfonia (`flute_harpsichord`, Werckmeister III on C,
A4=415), per-voice stems rendered from the same `.human.mid`:

| stem | A4 (Hz) | RMS vs W3 | RMS vs equal | C measured / declared |
|---|---|---|---|---|
| full mix | 414.97 | 2.22 | 2.98 | (passed) |
| flute, VPO `flute-SOLO-PERF-KS-C2.sfz` | 416.66 | 4.02 | 3.21 | -2.04 / +11.73 |
| harpsichord right hand | 414.92 | 2.45 | 4.55 | +10.26 / +11.73 |
| harpsichord left hand (same patch) | 416.13 | 3.56 | 3.25 | +5.99 / +11.73 |

The flute's per-pitch-class offsets do not follow the scale at all (F +3.3 vs +9.8, B -4.3 vs +3.9): the
tempering pitch bends do not appear to reach that patch. The left hand plays the same harpsichord patch as
the right hand, on its own track and MIDI channel, and also reads equal-tempered; whether its bends are
missing or its low register defeats the measurement is not yet known.

## Repro

```
.venv\Scripts\python.exe tools\reaper_render.py --mid output\sinfonia_flute_harpsichord\sinfonia_C_1000.human.mid --consort flute_harpsichord --allow-flat-dynamics --no-normalize --voice 1 --out output\sinfonia_flute_harpsichord\balance\before_v1.flac
```

(`--voice 3` for the left hand.) The render refuses the stem after writing it; `tools\measure_temperament.py
--flac <stem> --mid <that voice's MIDI alone>` prints the per-pitch-class table.

## Coverage

Every consort render with a VPO wind voice (the flute; likely the oboe and bassoon patches too) and any
low-register voice. The operator's `sinfonia_trio` audition used the same flute patch.

## Impact

The audition condition (Werckmeister III) silently fails for part of the ensemble, and the per-render check
certifies it anyway.

## Fix sketch

Two parts, own session: (1) find why the bends do not reach the VPO flute (pitch-bend opcodes or the
keyswitch patch; the left hand's reading) and fix it at the patch or the bend writer; (2) measure temperament
per voice, not on the mix, so a single untempered voice refuses the render.
