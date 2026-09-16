---
id: 409
slug: consort-stems-render-equal-tempered
severity: high
disposition: implemented
scope: publisher.temperament_measure, publisher.recording_pitch, tools.reaper_render, tools.measure_temperament
rules: [L021, E007]
blocked_by: []
---

> **[2026-09-16] The premise of this finding is overturned, and the defect is in the GATE.** The
> stems do NOT render equal-tempered: the tempering bends reach every voice, the flute and the left
> hand included (§ *Root cause*). What was wrong is that the render's check read the MIX, and that
> it decided on a bare comparison — so it certified voices it had not measured, and reported voices
> it could not read as "equal". Both are fixed below. The "fix sketch" part (1), *find why the bends
> do not reach the VPO flute and fix it at the patch or the bend writer*, is withdrawn: nothing
> needed fixing there. What the patches do instead — detune themselves past what a measurement
> can see — is its own open question for the operator, **#0412**. The id is this finding's own; a
> parallel copy filed on the fixing branch was folded in here at integration.

> **[2026-09-16, #0412] The per-voice audio gate this finding built is retired as the render
> gate.** The operator ruled for certification by probe, and #0412 built it: each consort's
> voices are certified once, on a probe rendered with and without the bends so their samples' own
> tuning cancels, and a render refuses before REAPER runs unless its consort holds a current
> certificate and every note is sent its bend on its own channel. The probe settles two numbers
> this finding left open. The VPO flute's piece A/B slope of **0.42 was noise**: on the probe the
> flute's bands read 1.020 / 1.039 / 0.966 +/- 0.035. And `is_decisive` did not only abstain, it
> misled: sinfonia_trio's flute, "EQUAL" in the table below on 3.74 vs 3.30 against a 3.97
> separation, follows the bends at full size. The per-voice reading survives as the diagnostic
> `tools/measure_temperament.py`; the Resolution below records what it was built as.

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

## The second fault the problem statement did not name

The gate did not only average. `is_tempered` was `rms_vs_temperament < rms_vs_equal` with no margin,
and on this repertoire's pitch classes Werckmeister III and equal temperament sit only **3.97 cents
apart**. A reading whose own residual is 5–7 cents is further from the winning prediction than the
two predictions are from each other, and it decides nothing — yet the old gate handed it a verdict
in both directions. The left-hand reading in the table above (3.56 vs 3.25) is one such coin flip. On
the confirming renders below it gave a harpsichord bass voice "EQUAL" on 5.04 against 4.55, and a
bassoon voice a PASS on 5.69 against 6.18 while its B read +14.02 where the scale wants +3.91. The
0.71-cent margin #0382 accepted as confirmation was the same thing.

## Root cause

**Both faults are in the falsifier. The render itself is correct: the tempering bends reach
every voice.** Established three ways, none of them assumed:

- **Statically.** The generated project for a three-voice consort carries pitch-wheel events on
  every channel — 220 / 91 / 218 of them for 241 / 108 / 228 note-ons on channels 0 / 1 / 2 —
  and their values are exact: `e0 60 43` is +11.72 cents, the declared C; `e0 00 40` is 0, the
  A-anchor; `e0 50 40` is +1.95, the declared E.
- **By a working control.** Three *cloned* harpsichord instances on channels 0, 1 and 2 read
  1.21 and 2.39 cents from the declared scale against 3.18 and 3.04 from equal. So neither a
  non-zero channel nor a cloned `fx_source` loses the wheel.
- **By a paired A/B that cancels each patch's own tuning.** The same stem rendered twice — once
  with Werckmeister, once with an equal-tempered `.scl` through `--reaper-config`, so no bend is
  written — and the per-pitch-class *difference* correlated against the declared offsets:

  | stem | correlation | slope |
  |---|---|---|
  | harpsichord bass (VCSL) | r = 0.73 | 0.82 |
  | flute (VPO `susvib`) | r = 0.79 | 0.42 |

  Under "no bend reaches this voice" the two renders differ only by the sampler's own per-note
  RNG, which is independent of pitch class, so the expected correlation is 0.

**What defeats the READING is the samples' own tuning**, which is the size of the temperament:

| patch family | what it carries | reading |
|---|---|---|
| VCSL harpsichord, treble and middle | nothing | certifies at 1.2–2.7 cents |
| VCSL harpsichord, deep bass | a real instrument's hand-tuned bass strings, as recorded | UNDECIDED (5.0 vs 4.6) |
| every VPO patch (flute, oboe, bassoon, violin, viola, cello, bass, horn, trumpet) | `pitch_random=12` at group level — a ±12-cent random detune on every note — plus per-region `tune=` of ±5–7 cents, on `susvib` sample sets | UNDECIDED |

The synthetic control rules the measurement's arithmetic out: a recording built at Werckmeister
two octaves below the test melody still reads Werckmeister to under 0.1 cents
(`check_the_bass_register_is_read_as_well_as_the_treble`). It is the *recorded instrument*, not
the bass register and not the FFT, that carries the ambiguity.

## Repro on a shipped consort

On a tree before this fix, a `sinfonia_trio` render passes while no voice inside it is certified:

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 ^
    --subject prize_C_1010_13 --out output\f0412
.venv\Scripts\python.exe tools\reaper_render.py ^
    --mid output\f0412\sinfonia_C_1000.human.mid --consort sinfonia_trio ^
    --allow-flat-dynamics --no-normalize --out output\f0412\mix.flac
```

The mix reads 3.03 cents from Werckmeister against 3.26 from equal and the render is certified;
`tools\measure_temperament.py --flac ... --mid ...` now prints voice 1 EQUAL and voices 2 and 3
UNDECIDED behind it.

## Resolution

Both faults closed in the falsifier; **no change to the render, the bends, or any composed
artefact** — the diff touches only the falsifier (`publisher.temperament_measure`, and
`publisher.recording_pitch` split out of it), the two render-edge tools and their tests, so `.note`,
`.mid` and `.human.mid` cannot move.

- **`publisher.recording_pitch`** — the per-note FFT (window, reference search, peak
  interpolation) moved out unchanged, along the seam between measuring a pitch and judging one,
  when the per-voice reading took the module past M008's cap (now 57 and 54 statements of 80).
- **`publisher.temperament_measure.voice_notes` / `measure_voices`** — one reading per sounding
  voice, each read from the SAME recording against only that voice's notes, through the file's
  own tempo map. No second render, no stems required. `measure_render` gained a `label` so a
  refusal names the voice that could not be read.
- **`TemperamentReading.separation_cents` + `is_decisive`** — how far the two hypotheses sit
  apart on the pitch classes actually measured (the quantity the test file already computed as
  `_separation`, promoted out of the test into the reading), and the requirement that the data
  sit closer to the winner than that. `is_tempered` keeps its old meaning — which hypothesis
  fits better — and is evidence only when `is_decisive`. `verdict` reports IN TEMPERAMENT /
  EQUAL TEMPERAMENT / UNDECIDED.
- **`reaper_render._assert_in_temperament`** refuses unless EVERY rendered voice is both decisive
  and tempered, naming each refused voice, its two residuals, the separation they had to beat,
  and which of the two failures it was. `_played_midi` now returns the voice NUMBERS too, so a
  `--voice 3` stem's refusal says voice 3 rather than voice 1.
- **`tools/measure_temperament.py`** prints the mix for context and then every voice, exits 0
  only when every voice is certified, and gained `--voice N` for reading a single stem (the
  repro above needed a hand-built single-voice MIDI before).
- **Fixtures** (`tests/temperament_measure_test.py`), must-reject and hold:
  `check_an_untempered_voice_is_caught_though_the_mix_reads_tempered` — a two-voice recording
  whose second voice carries no bend at all, whose MIX reads IN TEMPERAMENT, and which only the
  per-voice reading refuses; `check_a_reading_noisier_than_the_hypotheses_are_apart_decides_
  nothing` — a recording detuned by twice the separation, where the tempered hypothesis still
  fits better and the reading must nonetheless say UNDECIDED; `check_every_tempered_voice_is_
  held` and `check_a_werckmeister_recording_reads_werckmeister` — the holds, so the margin never
  refuses a render that is genuinely in temperament;
  `check_the_bass_register_is_read_as_well_as_the_treble` — the control that rules the
  measurement out before the render is blamed; plus `voice_notes` splitting and the voice-number
  correspondence guard. 28 targeted tests green.
- **Docs:** `performance_render_model.md` §9 item 3 (Sforzando's per-channel wheel behaviour is
  now verified; the open constraint is the samples), `render_mix.md` §3, `runbook.md` §3,
  `src/publisher/_readme.md` §5 and its troubleshooting table, and dated corrections in #0366
  (its confirming render was a mix reading; its wind/vibrato caveat, now measured) and #0382 (its
  in-temperament row is withdrawn — the margin was never evidence, and "none of the three patches
  carries a pitch LFO" was wrong).

**Confirmed by one render per consort** (sinfonia C/1000 `--subject prize_C_1010_13`, 0 errors;
invention C/1000, 0 errors). Before = the old mix-only gate; after = per voice with the margin.

| render | before (mix) | after, per voice (declared vs equal, separation) | gate |
|---|---|---|---|
| invention C/1000, `harpsichord` | 1.94 vs 4.51 → passed (#0366) | v1 **2.10 vs 3.63**, sep 4.15; v2 **2.72 vs 3.74**, sep 3.97 | **PASSES, every voice certified** |
| sinfonia C/1000, `harpsichord3` | 1.49 vs 3.16 → passed | v1 **1.21 vs 3.18** ✓; v2 **2.39 vs 3.04** ✓; v3 6.22 vs 6.02 → UNDECIDED | refuses (correctly) |
| sinfonia C/1000, `sinfonia_trio` | 3.03 vs 3.26 → passed | v1 3.74 vs 3.30 → EQUAL; v2 7.16 vs 6.98 → UNDECIDED; v3 5.69 vs 6.18 → UNDECIDED | refuses (correctly) |

## Consequence, for the operator

The two-hand `harpsichord` consort — the keyboard genres — certifies cleanly and is unaffected.
**`sinfonia_trio`, `harpsichord3` and every string/wind consort now refuse at the gate**, because
their audio cannot be certified either way. That is a truthful refusal, not a regression: the
evidence above says those renders are very probably in temperament, but nothing measured on a
piece can show it. Whether to accept them uncertified, probe them with a purpose-made signal, or
replace the patches that detune themselves is an operator ruling — filed as **#0412**.
