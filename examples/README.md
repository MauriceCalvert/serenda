# Examples

Five short two-voice inventions, written by Sérenda on current `main`'s
predecessor batch and verified to carry **zero hard faults** (the
checker's `error` tier -- parallel perfects, unprepared strong-beat
dissonance, range, section-boundary breaks). They still carry
*warnings* (voice crossings, the odd wide spacing), which is the honest
state of the art here -- see the project README for what that means.

Each piece is harpsichord, ~30-33 bars, roughly a minute at the marked
tempo. Drop the `.mid` into any DAW, notation program, or media player.

| File | Affect | Key | Seed | Notes |
|---|---|---|---|---|
| `invention_C_42` | Freude (joy) | C major | 42 | the calibration piece |
| `invention_C_7`  | Freude (joy) | C major | 7  | |
| `invention_C_13` | Freude (joy) | C major | 13 | |
| `invention_Am_99`   | Klage (lament) | A minor | 99   | minor mode, suspensive rhythm |
| `invention_Am_2026` | Klage (lament) | A minor | 2026 | |

## The `.note` format

Alongside each `.mid` is a `.note` file: plain CSV, one row per note,
so you can read the counterpoint without a notation program (and so the
generator's harmonic intent survives into the artifact).

```
offset,midi,duration,track,bar,beat,pitch
0.0625,72,0.0625,0,1,1.25,C5
0.1250,74,0.1250,0,1,1.50,D5
```

- `offset`, `duration` -- in whole notes (a crotchet is 0.25). Exact
  rationals, never quantised.
- `midi` -- concert-pitch MIDI number; `pitch` is its spelling.
- `track` -- voice index (0 = upper, 1 = lower).
- `bar`, `beat` -- 1-based. Bar 1, beat 1 is the downbeat.

## Regenerating these

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --seed 7 --seed 13 --out output/freude
python tools/compose_cli.py briefs/v1_2_klage_am.yaml --seed 99 --seed 2026 --out output/klage
```

Same brief + same seed = byte-identical output, every time. (One
caveat: a fresh compose of seeds 7 and 13 currently differs from these
committed copies by a single fault -- a regression tracked in
`workflow/findings/0023`. The files here are the verified zero-fault
versions.)
