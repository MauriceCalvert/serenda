---
id: 412
slug: wind-string-and-deep-bass-voices-cannot-be-certified-in-temperament
severity: high
disposition: implemented
scope: publisher.temperament_measure, data/consorts, src/publisher/fx_sources
rules: [L021]
blocked_by: []
---

# Wind, string and deep-bass voices cannot be certified in temperament, so those consorts now refuse

> **[2026-09-16] Implemented by operator ruling (A); three premises below were wrong** -- see the
> Resolution. Not every VPO patch randomises its pitch (the bassoon and oboe do not, in the layer
> they play); `pitch_random` is unipolar in Sforzando (0..+12, not +/-12); and the deep bass
> defeated the per-piece MEASUREMENT (its fundamentals are too weak to read) as well as carrying
> hand-tuned samples.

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

## Resolution

**Operator ruling, 2026-09-16: route (A).** Certify each consort once, by probe, measured "as a
Werckmeister-minus-equal difference so the samples' own tuning cancels"; pieces inherit the
certificate. (B), removing `pitch_random`, and (C), accepting uncertified consorts, were rejected.
No patch, note, duck or level was touched.

### What the measurement corrected in this finding

- **Which patches randomise their pitch.** Not "every VPO patch". The bassoon and the oboe have
  `pitch_random` commented out -- "removed to prevent phasing (PB)" -- in the Performance layer
  they play by default (bassoon lines 79, 252, 557; oboe 79, 232); only their staccato keyswitch
  layers set it (bassoon E6, lines 860 and 1161; oboe E2, line 398), which no render selects
  without a keyswitch target. The certificates show the split in each band's slope standard
  error: **0.036-0.042 for the patches that do randomise -- flute, violin, cello (and `viol_bass`,
  which loads the cello patch) and bass (`violone`) -- against 0.0004 or less for the bassoon, the
  oboe and every VCSL patch.**
- **`pitch_random` is unipolar in Sforzando** (ARIA: 0..+12 cents per note, not +/-12), so two
  draws differ by a triangular +/-12, SD 4.90; its +6-cent mean shows in the randomising voices'
  A4, 415.4-416.5 Hz, against 414.4-415.4 for the rest.
- **The deep bass defeated the measurement, not only the samples.** In the VCSL Flemish samples
  F#0, G#0, A#0, D1 and A#1 the fundamental is 0.5-4 % of the spectrum's peak, under the 5 % the
  per-piece reading requires: those notes were rejected or read as noise. On the probe the
  harpsichord's deep band (keys 29-40) reads 0.998, standard error under 0.0001.
- **#0409's piece A/B slopes were noise**: the VPO flute's 0.42 reads 1.020 / 1.039 / 0.966
  +/- 0.035 on the probe. And `is_decisive` misled rather than abstained: it read that flute
  decisively EQUAL on a render whose bends reach it at full size.

### The probe and its size (stated before any render)

`publisher.temperament_probe`: each voice's **sounding compass** -- its instrument's compass cut to
the keys its patch has samples for (`publisher.sfz_keys`) -- tiled by octave bands of 12 keys from
the bottom, the last anchored at the top; **40 notes a key**, back to back so a sounding tail
always carries the measured note's bend; 0.5 s each, velocity 80, no controllers; voices in turn,
each on its consort index's channel. Rendered dry through the consort's own tracks twice: with the
declared bends, and with the equal temperament's zero bends through the same transport.

Sizing: the paired noise is VPO's detune, SD 4.90 cents; the mean of 40 pairs is good to 0.775; a
band's through-origin slope on the 12 declared offsets (sum of squares 443 cents^2) to 0.037. Per
key the hypotheses sit 6.08 cents RMS apart for full size against no bend (7.8 standard errors of
a key's mean) and 3.04 for full against half size; on the slope, 1 and 0.5 lie 13.6 standard
errors apart. Measured on the randomising voices: slope standard errors 0.034-0.042.

`publisher.probe_shift` reads each pair by cross-correlating the two windows' log-frequency
magnitude spectra over nine partials -- a resampled note moves its whole spectrum by the same
cents -- so what the samples do on their own (hand tuning, `tune=`, vibrato, round robins) cancels.
Checked before building on the real deep-bass harpsichord and VPO flute samples: known shifts
recovered to 0.01 cents; 5 ms of window jitter moves them 0.01 cents.

### The rule, the key and the gate

- **Rule** (`publisher.temperament_certificate`, re-applied to the stored measurements wherever a
  verdict is needed): a band certifies when |slope - 1| + 3 standard errors < 0.25 (half the gap
  to a wheel spanning half the assumed range) and its per-key means sit within 0.25 x the offsets'
  RMS (1.52 cents) of the fitted line; a voice certifies when every band does and its declared
  render sounds A4 within 50 cents of `reaper.yaml` `tuning.reference_hz` (new, 415). **The A4
  check is new**: #0409's gate logged A4 and never refused on it.
- **Key** (`publisher.certificate_key`): per voice its index (channel), mix, fx_source path and
  hash (the Sforzando state holds the patch, `globalTuning` and `pb_range`), the hash of every SFZ
  file its patch loads, and its sounding compass; per consort the scale's hash, tonic,
  `reference_hz`, `bend_range_cents` and the 12 wheel values sent. Not keyed: pan, send,
  `level_db`, `duck`, `profile` (none moves a pitch), nor the REAPER / Sforzando binaries and the
  sample WAVs -- re-certify by hand after updating those.
- **Gate** (`tools/reaper_render.py`, before REAPER runs; one authority per question):
  `publisher.bend_delivery` -- this piece sends every note its bend, on its voice's channel, read
  off the project's event lines (the transport #0409 verified by hand) -- and the consort's
  certificate: missing or stale refuses naming `tools\certify_temperament.py --consort <name>`;
  failing refuses as a render defect. Every render names a consort (below).
- **Retired as the gate**: #0409's post-render per-voice audio reading, kept as the diagnostic
  `tools/measure_temperament.py`. It is not kept as a tripwire: its decisiveness test called a
  full-size flute EQUAL, so as a tripwire it would refuse this finding's own repro, and its
  fundamental-peak reading cannot see the deep bass.

### Certificates (`data/tuning/certificates/`, 16 of 17 consorts)

| consort | voices (sounding compass) | band slopes | largest slope SE | largest fit | A4 (Hz) |
|---|---|---|---|---|---|
| `harpsichord`, `harpsichord3`, `harpsichord4` | harpsichord x2 / x3 / x4 (29-84) | 0.998-1.003 | 0.0001 | 0.05 c | 414.67 |
| `flute_harpsichord` | flute (60-91); harpsichord x2 (29-84) | 0.977-1.000; 0.998-1.004 | 0.038; 0.0001 | 0.69; 0.05 c | 415.44; 414.66 |
| `sinfonia_trio` | flute; recorder_bass (53-76); bassoon (34-69) | 0.965-1.039; 0.999-1.004; 0.987-1.004 | 0.036; 0.0000; 0.0001 | 0.74; 0.02; 0.11 c | 415.65; 414.70; 414.43 |
| `clavichord` | clavichord x2 (36-84) | 0.998-0.999 | 0.0000 | 0.01 c | 414.58 |
| `organ` | organ x2 (36-89) | 0.997-1.002 | 0.0000 | 0.02 c | 414.99 |
| `piano` | piano x2 (36-96) | 0.998-1.001 | 0.0000 | 0.02 c | 414.49 |
| `baroque_recorder_duo` | recorder_alto (65-91); recorder_bass | 1.001-1.007; 0.999-1.004 | 0.0000 | 0.05; 0.02 c | 415.43; 414.70 |
| `recorder_alto_bassoon` | recorder_alto; bassoon | 1.001-1.007; 0.987-1.003 | 0.0000; 0.0001 | 0.05; 0.11 c | 415.43; 414.43 |
| `florence` | recorder_alto; viol_bass (38-72) | 1.001-1.007; 0.973-1.046 | 0.0000; 0.039 | 0.05; 0.75 c | 415.43; 416.49 |
| `flute_cello` | flute; cello (36-74) | 0.971-1.074; 0.959-1.035 | 0.040; 0.038 | 0.77; 0.76 c | 415.37; 416.46 |
| `oboe_violone` | oboe (60-84); violone (26-60) | 0.983-0.997; 0.940-1.003 | 0.0004; 0.042 | 0.13; 0.95 c | 415.81; 414.94 |
| `violin_cello` | violin (55-96); cello | 0.958-0.989; 0.957-1.048 | 0.039; 0.039 | 0.89; 0.66 c | 416.13; 416.44 |
| `violin_duo` | violin x2 | 0.964-0.999; 0.991-1.048 | 0.039; 0.038 | 0.95; 0.84 c | 415.87; 416.05 |
| `violin_solo` | violin; cello | 0.945-1.002; 0.994-1.048 | 0.039; 0.040 | 0.69; 0.92 c | 415.93; 416.45 |

Slope anomaly, examined: the deterministic voices sit up to 1.7 % off 1 (bassoon 0.987, oboe
0.983) at standard errors near 0.0001. Per key that is a floor of 0.1-0.25 cents -- in the bassoon
every key within +/-0.26 cents of its offset, the zero-offset A and F# keys at exactly 0.00, the
first pass within 0.11 of the rest -- the precision of the paired reading on a real render, not a
bend defect. The standard error there reflects only the absent random detune, which is why the
rule judges the slope against 0.25 and the fit, not against its standard error alone.

**`harp` is not certified -- a hard stop, filed as #0421.** Its undamped strings
(`ampeg_release=30`) pile up under 40 repeated plucks, so the two renders stop being spectral
translates: each key's first pluck reads its bend exactly (key 31 +7.82 against +7.82, key 60
+11.82 against +11.73), later plucks drift, and two at key 36 land on the search edge. No genre
binds `harp`; its renders refuse.

Two keyboards' compasses reach keys their patches have no samples for -- harpsichord 85-89, organ
90-96, silent in every render -- so those certificates cover the sounding part, and
`certify_temperament.py` prints the silent keys: filed as **#0420**.

Probe audio and disk: 21.9 h of FLAC across all 17 consorts' two renders, 4.41 GiB, under
`output\temperament_probe\<consort>\` (gitignored); certifying took 24 minutes of wall clock
(REAPER renders a dry probe at roughly 50 times real time).

### Operator rulings on this Resolution (2026-09-16)

- **The constraint-4 decisions stand as built**: no per-piece audio tripwire (the old reading stays
  as the diagnostic `measure_temperament.py`); pan / send / `level_db` / `duck` / `profile` not
  keyed; the certificate covers the sounding compass; and updates to REAPER, Sforzando or the
  sample libraries are re-certified BY HAND -- documented in runbook §3.
- **"Delete it": the `--template` route is deleted.** `tools/reaper_render.py` loses `--template`,
  the clone-one path (`clone_one_specs`) and the post-gate `--template` refusal. Every render now
  names a consort: a `--mid` without `--consort` is refused before its MIDI is read, a `--genre`
  whose brief resolves no consort before it is composed, each naming `--consort <name>`. No
  documented render used the route: the genres that bind no consort (`invention`, `hornpipe`,
  `prelude_arch`, `sarabande`) already rendered only through an explicit `--consort`, on
  `reaper_render.py --mid` or on `compose.py --render` / `--publish` (which refuse at the render
  without one). Tests: the two clone-one tests now run the consort path; new rejects cover a
  `--mid` with no consort, each consort-less genre (read from the roster, M010), and `--template`
  itself (argparse refuses it).
- **"Leave it uncertified": `harp`.** #0421 is `wontfix`, to reopen when a genre binds the harp;
  harp renders keep refusing loudly until then.
- **"Narrow the compass": #0420.** The harpsichord's range top becomes 84 and the organ's 89, in
  #0420's own session because it changes notes. It needs no re-certification: the certificates
  already key the sounding compass, [29, 84] and [36, 89].
- **"Delete": the probe audio.** Nothing to commit -- the 4.41 GiB under
  `output\temperament_probe\` is removed by the coordinator at prune.

### Confirmed, one render each, each predicted beforehand

| render | prediction | result |
|---|---|---|
| this finding's repro: sinfonia C/1000 `--subject prize_C_1010_13` through `sinfonia_trio` | bends delivered on 3 channels, certificate current and certifying, renders | "temperament certified: consort sinfonia_trio, 3 voice(s) sent their bends"; rendered, exit 0 |
| invention C/1000 through `harpsichord` | the same, 2 voices | certified, rendered, exit 0 (its one D6 is silent: #0420) |
| sinfonia C/1000 `--subject prize_C_1010_13 --consort flute_harpsichord` | the same, 3 voices | certified, rendered, exit 0 |

The certification batch's own prediction -- every consort certifies; VCSL, bassoon and oboe voices
at a slope standard error near 0 with fit under 0.2 cents; randomising VPO voices at about 0.037
with fit about 0.78 cents; A4 within a few cents of 415 -- held for 16 consorts and failed for
`harp`.

### Fixtures and docs

Must-reject: bends that never arrive (slope 0), a half-size bend (0.5), a probe at A = 440, a
missing certificate, a stale one, one failing the rule, a hand-edited one, another consort's, a
path-like consort name (`tests/temperament_certificate_test.py`); a key that must move with the
patch text, an include, the fx_source, the compass and the tuning, and a patch with a hole or no
key in the compass (`tests/certificate_key_test.py`); an unsent bend, a wrong-sized bend, a voice on
another channel (`tests/bend_delivery_test.py`); a silent pair and a shift past the search reading
NaN (`tests/probe_shift_test.py`); release and keyswitch keys, unmodelled key moves
(`tests/sfz_keys_test.py`); a sub-octave compass, a single pass (`tests/temperament_probe_test.py`);
a host without `reference_hz`, a render with no consort, `--template` (`tests/reaper_render_test.py`).
Must-hold: a full-size bend
certifies, noise-free and under a VPO-sized unipolar detune at 40 passes (slope SE 0.0375, as
sized). Three temperament-gate tests #0409 left stale in `tests/reaper_render_test.py` (they called
the old gate without `voice_numbers`) were replaced. Docs: runbook §3; `src/publisher/_readme.md`
§3, §4, §5, §7, §8, §9; `render_mix.md` §3 and §5.5; `render_mix_model.md` §8;
`performance_render_model.md` §9.3; `data/consorts/_readme.md`; `data/tuning/_readme.md` and the
new `data/tuning/certificates/_readme.md`; `tools/fix_rpp_sample_paths.md`; dated notes in #0366,
#0367, #0409, `consort_hand_binding.md` and `weaver_algorithm.md` §12.
