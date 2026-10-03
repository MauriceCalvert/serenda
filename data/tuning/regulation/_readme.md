# tuning / regulation

**The level trims that regulate a LIBRARY's sampled rank, as committed data** (operator
2026-09-25: *"commit the trims as data too"*). A sample set carries whatever level each recording
happened to have; regulating it moves each sample's SFZ `volume=` so the rank sounds even from key
to key, as an organ builder regulates a rank or a harpsichord maker voices a keyboard. The trims
used to live only inside the generated patch on the sample drive, where nobody could review them;
each record here holds them, with the measurement they came from. A patch our tools GENERATE
from single-note recordings carries its calibration -- level, start and tune, region by region --
in [`../calibration/`](../calibration/_readme.md) instead.

- `renaissance_organ.yaml` — the house organ, VCSL "Renaissance Organ - Full" as extended to key
  96, regulated to its **median**: flat, as an organ is by design. Its 27 samples spread **6.4 dB**
  (the top octave 5 dB under the tenor; operator: *"the high notes are very quiet compared to the
  bass drone"*); the trims run −3.07 to +3.30 dB. Measured key by key after regulation, centred,
  the organ spreads 0.3 dB across its compass (`tools/measure_key_evenness.py`).
- `harpsichord_english_normal.yaml`, `harpsichord_english_lute.yaml`, `harpsichord_italian.yaml`
  — the VCSL English harpsichord's Normal and Lute stops (as extended down to key 29) and the
  Italian harpsichord the clavichord stands in with, regulated to their **register curve**. Measured
  key by key on 2026-09-25, their neighbouring samples jumped by 2-3 dB (Normal, 5 jumps; Italian,
  3) and up to 7 dB (the Lute's top four keys, D6-F6); each rank also arches, softest in the bass,
  loudest in the tenor, thinner at the top, and that register is kept. Trims: Normal −2.04 to
  +4.38 dB, Lute −2.95 to +3.84, Italian −2.54 to +3.15. A keyboard's keys are independent strings
  with no register mechanism, so a step between neighbours can only be the recording or one
  plectrum's voicing. The VPO winds and bowed strings are NOT regulated: a violin's string change
  is a real step, and whether to touch it is the operator's call by ear. The Philharmonia cello IS levelled, by its own builder and not here: flat to each
  dynamic slot's median (not a register curve), its record in
  [`../calibration/cello_philharmonia.yaml`](../calibration/_readme.md). The operator approved
  the levelled patch on 2026-09-28; the per-slot correction of 19 of its regions (2026-09-29, each
  levelled to its own slot where the builder had levelled by sample) is delivered for his veto.
- `vcsl_recorder_soprano.yaml`, `vcsl_recorder_alto.yaml`, `vcsl_recorder_tenor.yaml`,
  `vcsl_recorder_bass.yaml`, `vcsl_recorder_great_bass.yaml` — the VCSL Baroque recorders (the
  great bass: the bass patch as extended down to key 48), regulated TOGETHER to one **rise**: 6 dB
  from each rank's lowest sample key to its highest, through **−14.5 LUFS** at its middle key (the
  mean of the four library ranks' medians, so the family's level is kept). Operator 2026-10-03, on
  the recorder quartet: *"the upper recorders still drown out the tenor and bass. Tweaking the
  consorts is a hack"*. Measured (`../balance/recorder_quartet_unregulated.yaml`,
  `tools/measure_consort_balance.py`), each library rank rose 14-23 dB bottom to top, so every upper
  part, playing high in its own range, sat 10-16 dB over the tenor and bass. He ruled a "little"
  natural rise, about 6 dB, the patch-to-patch offsets folded in by the shared anchor, and the
  soprano's −6 dB seat and tone shelf deleted. Trims −9.4 to +12.4 dB. After
  (`../balance/recorder_quartet.yaml`) the C_6 parts spread 8 dB, not 16; about 6 dB of it is the
  humaniser's velocity, which he kept.

## The file

Written by `tools/regulate_sfz.py --measure --window W --target T --write`, read by
`publisher.regulation_record`:

- `source` — the patch the trims apply to, by file name (the regulated copy is written beside it
  as `<source stem> (regulated).sfz`), and `source_sha256`, its hash: trims measured on one patch
  are never applied to another.
- `window_s` — the measurement window, seconds after each region's `offset`: the SUSTAINED window
  (0.2-0.95 s, a pipe's steady speech) or the DECAYING one (0-0.5 s, a plucked string's attack,
  where its loudness is) — `common.constants` `SAMPLE_READ_*`.
- `target` — `median` (every sample at the rank's median loudness), `rise` (every sample on a
  straight line rising `rise.rise_db` from the rank's lowest sample key to its highest, through the
  ABSOLUTE `rise.anchor_lufs` at its middle key: a family regulated to one anchor; the `rise` field is
  present exactly when it is the target) or `curve` (every sample onto
  the rank's register curve: the least-squares parabola through the samples' loudness by key,
  fitted again without any sample more than 2 dB off the first fit, so the samples being moved do
  not drag it) — `publisher.sfz_regulate`.
- `samples` — per STRUCK sample its key (`pitch_keycenter`), its loudness (ITU-R BS.1770, as the
  sampler plays it: the sample from its `offset`, plus its `volume=`) and its trim. A
  release-triggered sample (a harpsichord's damper) is its own recording: neither measured nor
  trimmed.

**A record is a measurement, not a voicing.** Reading one refuses a trim that is not what its
target makes of the stored loudness and keys, so a hand-edited trim cannot pass.
`tools/regulate_sfz.py` (without `--measure`) writes the regulated patch FROM the record, after
measuring the samples again: it refuses unless the source patch, the window, the target, the
sample set, every key and every loudness agree. A changed library is re-regulated deliberately
(`--measure`), the record committed, and every consort using the patch re-certified
(`tools/certify_temperament.py`), since the certificate hashes the regulated patch's tuned copy.

Only a patch whose struck regions all answer velocity alike can be regulated — one `amp_veltrack`
for every struck region and no velocity or controller layering — so a sample's `volume=` moves it
equally at every dynamic. The VPO patches (a sustained layer, a cross-faded attack layer and a CC1
dynamic) and the piano (velocity layers) are refused. A controller-layered patch that we GENERATE
(the Philharmonia cello) is calibrated per layer by its builder instead
([`../calibration/`](../calibration/_readme.md)).

## Outputs

None at render time — the render loads the generated patch, never this file. It is the input
`tools/regulate_sfz.py` writes that patch from, on a new machine or after a library change.
