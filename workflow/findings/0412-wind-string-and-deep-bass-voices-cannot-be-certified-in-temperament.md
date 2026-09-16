---
id: 412
slug: wind-string-and-deep-bass-voices-cannot-be-certified-in-temperament
severity: high
disposition: open
scope: publisher.temperament_measure, data/consorts, src/publisher/fx_sources
rules: [L021]
blocked_by: []
---

# Wind, string and deep-bass voices cannot be certified in temperament, so those consorts now refuse

## Problem

Since #0409 every render must show that EVERY voice is in Werckmeister III, and a voice whose
audio cannot separate the two hypotheses is refused as UNDECIDED rather than passed. Several
shipped consorts cannot clear that bar, so they no longer render:

| consort | voice that cannot be certified | measured (declared vs equal, on hypotheses 3.5–4.0 cents apart) |
|---|---|---|
| `sinfonia_trio` | all three (flute, recorder_bass, bassoon) | 3.74 vs 3.30; 7.16 vs 6.98; 5.69 vs 6.18 |
| `harpsichord3` | voice 3, the deep left-hand bass | 6.22 vs 6.02 |
| `flute_harpsichord` | the flute; probably the left hand | 4.02 vs 3.21 and 3.56 vs 3.25 on the #0409 stems (read under the old gate) |
| `violin_cello`, `flute_cello`, `oboe_violone`, `recorder_alto_bassoon`, `violin_duo`, `violin_solo`, `florence` | every VPO voice | not individually measured; same patches |

The two-hand `harpsichord` consort (the keyboard genres) is unaffected and certifies cleanly at
2.10 and 2.72 cents.

**This is not a render defect.** #0409 established that the tempering bends reach every voice:
the generated project carries exact wheel events on every channel; three cloned harpsichord
instances on channels 0/1/2 read as tempered; and rendering a stem twice — once with Werckmeister,
once with an equal scale — moves its per-pitch-class readings along the declared offsets
(harpsichord bass r = 0.73, slope 0.82; VPO flute r = 0.79, slope 0.42), where "no bend arrives"
predicts r = 0. The audio is very probably in temperament. It simply cannot be shown.

## Cause

The samples carry tuning of their own, of the same size as the temperament (Werckmeister III's
deviations span about ±12 cents):

- **Every VPO patch** — `flute`, `oboe`, `bassoon`, `1st-violin`, `viola`, `cello`, `bass`,
  `french-horn`, `trumpet` — sets **`pitch_random=12`** at `<group>` level, so it governs every
  region: a fresh ±12-cent random detune on every note ("randomize like a real player"). Each
  also carries per-region `tune=` corrections of ±5–7 cents, on `susvib` (sustain-vibrato)
  sample sets whose pitch is modulated across the measurement's whole search band.
- **The VCSL harpsichord's deep bass** is a real instrument's bass, tuned by hand and recorded.
  That per-note tuning is baked into the samples. The same patch's treble and middle registers
  certify at 1.21 and 2.39 cents, so this is register-specific, not patch-wide.
- No VCSL patch (harpsichord ×2, harp, piano, organ, the four recorders) declares
  `pitch_random`; the split is exactly VPO versus VCSL.

The measurement's own arithmetic is not at fault: a synthetic recording built at Werckmeister two
octaves below the test melody reads Werckmeister to under 0.1 cents
(`tests/temperament_measure_test.py::check_the_bass_register_is_read_as_well_as_the_treble`).

Note also that `pitch_random` puts an RNG in the sounding result of a render, which the
determinism rule (CLAUDE.md *Coding*) otherwise forbids through the engraved music — worth the
operator's attention independently of the tuning question.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 ^
    --subject prize_C_1010_13 --out output\f0413
.venv\Scripts\python.exe tools\reaper_render.py ^
    --mid output\f0413\sinfonia_C_1000.human.mid --consort sinfonia_trio ^
    --allow-flat-dynamics --out output\f0413\mix.flac
```

The FLAC is written, then the gate refuses it naming each voice. `tools\measure_temperament.py
--flac ... --mid ...` prints the per-pitch-class table for every voice; `--voice N` reads a stem
written by `reaper_render.py --voice N`.

## Why its own session

It needs an operator ruling, and the three routes have different costs and different ear
consequences. None is a code tweak:

- **(A) Certify with a purpose-made probe instead of a piece.** Render a chromatic probe — many
  notes per pitch class, long, one register at a time — through each consort once, certify the
  PATCH rather than the piece, and let pieces inherit that certificate. Beats the randomisation
  by note count (±12 cents over hundreds of notes per pitch class gives a stable median) and
  beats the bass by measuring each register separately. Most work; the only route that actually
  proves the audition condition for winds and strings.
- **(B) Replace or de-randomise the patches.** A copy of each VPO patch with `pitch_random`
  removed would certify — but it deletes the vendor's intended performance humanisation from
  every wind and string voice, which is an **ear** change and therefore the operator's call, and
  it puts a derived copy of a third-party library outside the repo on every machine.
- **(C) Accept these consorts as uncertifiable** and say so explicitly rather than silently: the
  render would state that the voice is untestable and pass it on the strength of #0409's paired
  A/B. This is the cheapest and it is what was effectively happening before #0409 — the
  difference being that it would now be a recorded decision rather than a false certificate.

Until then the keyboard genres render normally through `harpsichord`; sinfonia, canon and the
string/wind consorts do not render at all.
