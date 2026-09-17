---
id: 382
slug: tempered-render-refuses-every-legato-humanised-voice
severity: high
disposition: implemented
scope: publisher.temperament, mix.instrument_mix, mix.consort_balance, data/consorts
rules: [L021]
blocked_by: []
---

## Problem

Since `732eb5f2` (2026-09-15, #0366) every render plays Werckmeister III as a per-note pitch bend,
and `publisher.temperament.temper_track` refuses a channel where a note starts while another still
sounds and the two need different bends ("One pitch wheel serves the whole channel"). Every render
through a sustained consort reached that assert.

**The first diagnosis was wrong, and is kept here so it is not re-raised.** It blamed the
humanisation's `melody_legato` gate (`baroque` 1.32, `cantabile` 1.28;
`src/humanisation/articulation.py`) for making a melody voice overlap itself. That gate cannot reach
the `.human.mid` as an overlap: it multiplies the realised gap to the next attack in the voice
(`articulation._available_time`), and `humanisation/engine.py` runs
`assert_performable(stage="output")`, which refuses ANY same-voice overlap. The table below split by
humanise profile only because the profile travels with the consort.

**The cause is the consort render mix.** `exordium_perf._phrased_note` gives a ducked (non-lead)
note a played length of `balance.duck.default_fill` times its gap to the next onset, and every
sustained consort's duck sat at `1.02` (florence `1.15`). Every ducked note-join therefore held the
note 2% past the next onset in its own voice, so two notes sounded on that voice's channel. Measured
on the three committed sinfonia weaver anchors
(`docs/Tier3_Design/weaver_design/composes/*/*.human.mid`, consort `sinfonia_trio`):

| anchor | overlaps per channel | length / gap of every overlap | median | notes sounding |
|---|---|---|---|---|
| `prize_C_1010_13` | 95, 30, 83 | 1.014 - 1.020 | 4 ticks (~6 ms) | at most 2 |
| `prize_Am_1013_08` | 90, 37, 69 | 1.010 - 1.020 | 4 ticks | at most 2 |
| `prize_C_1022_24` | 88, 32, 59 | 1.014 - 1.020 | 4 ticks | at most 2 |

Every overlap is the 1.02 fill after tick rounding. The trio's lead fills are at most 0.96, and a note
the played-length pass leaves alone keeps humanisation's certified non-overlapping length, so every
overlapping note is a ducked one. The harpsichord consorts read 0 because their duck fill was cut to
1.0 on 2026-08-15 (`render_mix.md` S5.1).

The 1.02 was kept "so a sustained library glides" -- a SINE-era rule of 2026-06-26. The patches loaded
now have nothing to glide with. The VPO fx_sources load `-SOLO-PERF-KS-*` patches (flute, oboe,
violin, viola, trumpet `-KS-C2`; violone `-KS-C5`; cello, bassoon, horn `-KS-C6`) and the recorders
are VCSL sustains. The flute, bassoon, bass-recorder, violin and cello patches were grepped: no
`trigger=legato`, no polyphony, no `sw_previous`, no channel opcodes, only keyswitched layers
(`sw_default` / `sw_last`). The overlap selected nothing.

Exposed, found by grep: every consort whose duck fill exceeded 1 -- `sinfonia_trio`, `violin_cello`,
`flute_cello`, `oboe_violone`, `recorder_alto_bassoon`, `piano`, `harp` (1.02), `florence` (1.15) --
and the `harp` instrument mix (`legato` / `tenuto` 1.15, the fill a LEAD harp note plays).

The original measurement (2026-09-15, composes at C, seed 1000; overlapping onsets per voice channel
in the `.human.mid`, then `tools/reaper_render.py --no-render`, which runs the temperament step):

| piece | humanise profile | overlaps per voice | render |
|---|---|---|---|
| `prelude` | harpsichord | 0, 0 | tempers |
| `invention` | harpsichord | 0, 0 | tempers |
| `canon_third` | violin | 0, 41 | refuses (tick 241, channel 1), forced to harpsichord |
| `sinfonia`, `--subject prize_C_1010_13` | flute_concert | 94, 30, 82 | refuses (tick 2752, channel 0), forced to harpsichord AND through its own `sinfonia_trio` |

(The "forced to harpsichord" rows still refused because a render keeps the `.human.mid`'s note
lengths: the overlap was written at compose time by the consort the piece was composed with.)

## Repro

On a tree before the fix:

```
python tools/compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --out <dir>
python tools/reaper_render.py --mid <dir>/sinfonia_C_1000.human.mid --consort harpsichord --allow-flat-dynamics --no-render --out <dir>/x.flac
```

`AssertionError` in `src/publisher/temperament.py` `temper_track`.

## Why its own session

The assert is right -- one pitch wheel cannot tune two sounding pitches. The routes were design
choices with ear consequences: per-note channels (`performance_render_model.md` S9.3), trimming the
overlap where two bends differ, or removing the overlap at its source. The operator ruled the last
(route C1, 2026-09-15): take the connection fill back to 1.0 in the data, refuse a fill above 1 at
load; no per-note channels, and no trimming at the writer or in `temper_track` (the laws forbid
writer-side trimming, `humanisation/performable.py`).

## Resolution

Route C1 (operator ruling 2026-09-15). **Ear verdict pending; commit pending operator approval.**

- **Data, at the source.** Every consort `balance.duck.default_fill` above 1 is now 1.0:
  `sinfonia_trio`, `violin_cello`, `flute_cello`, `oboe_violone`, `recorder_alto_bassoon`, `piano`,
  `harp` (were 1.02), `florence` (was 1.15). `data/humanisation/mix/harp.yaml` `legato` / `tenuto`
  went from 1.15 to 1.0. No other fill exceeded 1 (`clavichord` 1.0, `organ` 0.7, the harpsichord
  consorts 1.0).
- **Refused at load.** `common.constants_piece.MAX_FILL` is 1.0 (was 2.0).
  `mix.instrument_mix.assert_fill` refuses a fill outside `(0, 1]` with a message citing #0382 and
  the per-channel temperament bend. `fill_field` applies it where the YAML is parsed, so the message
  names the file and key, and the dataclasses apply it on every construction path: `ArticFill.fill`,
  `InstrumentMix.default_fill`, `DuckTreatment.default_fill_override` (unbounded above until now).
  Scope checked: the only reader of these fills is `exordium_perf._phrased_note`, the render
  pass. The humanisation gates above 1 (`melody_legato` 1.32, the harpsichord profile's
  `legato_gate` 1.02) are profile factors on the available time, certified overlap-free by
  `assert_performable`, and are untouched.
- **A dead ceiling removed.** `exordium_perf._connection_fill` / `_REPEAT_MAX_FILL` capped a
  repeated pitch at 1; with every fill at most 1 by construction it was an identity.
  `assert_no_stolen_note` stays on the writer's final event list and `temper_track`'s assert stays
  as the last guard. No note is trimmed anywhere.
- **Tests** (must-reject and hold fixtures): `instrument_mix_test` (a label fill, a default fill and
  an `ArticFill` above 1 refused; 1.0 accepted; every shipped mix loads), `consort_mix_test` (a duck
  default fill, a duck articulation fill and a `DuckTreatment` above 1 refused; 1.0 accepted; every
  shipped consort loads), `perf_render_phrasing_test` (under the shipped `sinfonia_trio` duck a
  ducked pitch change releases exactly at the next onset, which it overlapped until now).
- **Docs:** `render_mix.md` S1.1, S2.2, S5.1 (the 2026-08-15 "sustained consorts keep 1.02" ruling
  recorded as reversed), S7 rows 1, 2 and 12; `render_mix_model.md` S3 and S4;
  `performance_render_model.md` S9.3; a dated correction in #0366; both data readmes; the corrected
  patch notes in `vpo.yaml`, `src/publisher/_readme.md` and `reaper.yaml` (the fx_sources load
  `-SOLO-PERF-KS-*` patches, and none auto-selects legato).

**Confirmed by one compose and one render** (sinfonia C / 1000, `--subject prize_C_1010_13`,
consort `sinfonia_trio`):

| | before | after |
|---|---|---|
| same-channel overlaps in the `.human.mid` | 95, 30, 83 (committed anchor) | 0, 0, 0; at most one note sounding per channel |
| `temper_track` | refuses | tempers |
| temperament of the FLAC, 455 notes | -- | 2.66 cents RMS from Werckmeister III, 3.37 from equal; A4 415.14 Hz: in temperament |
| checker | 0 errors | 0 errors, 0 warnings |

The body (bars 1-26) is byte-identical to the committed anchor. The appended final bar differs:
master drift since the anchor was committed at `31c17bbf` (69 source commits), not this render-only
change. The tempered-versus-equal margin (0.71 cents) is narrower than the harpsichord render's in
#0366 (2.42 cents), presumably the wind samples' own intonation spread; the verdict stands, and
the measurement was not loosened. None of the three patches carries a pitch LFO.

**[Correction 2026-09-16, finding #0409] That in-temperament row does NOT stand, and the reason
the margin was narrow is not what this said.** Three things were wrong with it.

- It is a reading of the **mix**. Read per voice on a fresh compose of the same piece and
  consort, the three voices give 3.74 / 7.16 / 5.69 cents from the declared scale against
  3.30 / 6.98 / 6.18 from equal: not one of them is certified.
- A 0.71-cent margin was never evidence. The two hypotheses sit only 3.97 cents apart on this
  piece's pitch classes, and these readings' own residuals are 3-7 cents — further from the
  winning prediction than the predictions are from each other. The verdict was a coin flip, in
  both directions: the bassoon voice "passed" at 5.69 against 6.18 while its B read 14.02 where
  the scale wants 3.91. A reading must now clear that separation (`is_decisive`) or report
  UNDECIDED.
- "None of the three patches carries a pitch LFO" was read from the wrong opcodes. The flute and
  bassoon are VPO patches and both set `pitch_random=12` at group level — a ±12-cent random
  detune on every note, on `susvib` (sustain-vibrato) sample sets — plus per-region `tune=` of
  ±5-7 cents.

The fill fix itself is untouched by this: the overlaps really were removed and `temper_track`
really does temper. What is withdrawn is the claim that the resulting **audio** was shown to be
in Werckmeister III. It was not shown either way; #0409 shows the bends do reach every voice
(the stem moves with the scale under a paired render, r = 0.79), but the audio of these patches
cannot be certified.

**What this does not cover.** A released note's sampled release tail still sounds under the next
note's bend (at most ~12 cents in Werckmeister III, #0366). An instrument that genuinely needs an
overlap -- a harp's let-ring, a real legato patch -- needs per-note channels (MPE), not a fill.

## Superseded (2026-09-17): the fill cap is lifted

#0469 moved the temperament into each voice's patch, so two notes sounding on one channel are both in
tune. The operator then lifted this finding's cap ("lift the fill cap"): `MAX_FILL` is 2.0 again and
`exordium_perf._connection_fill` (a repeated pitch releases at its re-attack) is restored. The shipped
fills stay at the 1.0 this finding set; restoring a connection is an ear call. The "What this does not
cover" limits above are gone with the pitch bend: a release tail and a let-ring keep their tuning.
