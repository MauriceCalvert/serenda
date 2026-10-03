# tuning / certificates

**One temperament certificate per consort** — `<consort>.yaml`, the evidence that each of the
consort's voices sounds `reaper.yaml`'s declared temperament (Werckmeister III on C) at the
declared reference pitch (A4 = 415) (finding #0412). Every render of a consort refuses, before
REAPER runs, unless this directory holds that consort's certificate, current and certifying.

**Status (2026-09-29):** 19 of the 20 consorts are certified, re-measured through the tuned patches (#0469): each voice loads its library patch tuned key by key, and the probe compares that with the library's own. The four consorts with a cello -- `cello_solo`, `flute_cello`, `violin_cello`, `violin_solo` -- were re-certified on 2026-09-29 on the Philharmonia cello that replaced the VPO one (its generated patch and calibration record: [`../calibration/`](../calibration/_readme.md)); its voice reads A4 414.88 Hz with slopes 0.996-1.001 and 0.02-0.03 cents of fit in every band. `harp` is not: its undamped strings
pile up under the probe's repeated plucks and defeat the reading, and by operator ruling it stays
uncertified -- so it does not render -- until a genre binds it (#0421, wontfix). The four
harpsichord certificates (`harpsichord`, `harpsichord3`, `harpsichord4`, `flute_harpsichord`)
were re-measured on the VCSL English harpsichord (operator 2026-09-16, "english harpsichord
everywhere", replacing the Flemish Full) and cover its whole compass, keys 29-89: F1-A1 sound
from the generated `(down to key 29)` patches (`tools/extend_sfz_compass.py`), re-certified on
their `(regulated)` copies, as `clavichord` is on the Italian harpsichord's (every struck sample
on its rank's register curve, `tools/regulate_sfz.py`). The organ
certificate covers its whole compass, keys 36-96, on the Renaissance Organ (operator
2026-09-25): 90-96 sound from the generated `(up to key 96) (regulated)` patch, whose
every sample is also set to one loudness (`tools/regulate_sfz.py`, from the committed trims
in [`../regulation/`](../regulation/_readme.md)).

`recorder_quartet` (R4, 2026-10-02 night) is certified with its great bass in C, whose keys 48-52 sound from the bass recorder's generated `(down to key 48)` patch (`tools/extend_sfz_compass.py`): every band certifies, the great bass reading A4 414.45 Hz with slopes 1.002-1.003 and 0.02-0.03 cents of fit.

## Why a certificate, not a reading of the piece

A piece is too thin to read a voice whose samples tune themselves: the VPO strings and flute set
`pitch_random=12` (a fresh 0..+12-cent detune per note), and the VCSL harpsichord's deep bass is
hand-tuned in its samples. Both are the size of the temperament, so no reading of one piece can
separate Werckmeister from equal temperament on those voices (#0409). The certificate is measured
instead on a **probe**: every key of every voice's compass, in octave bands, 40 times a key,
rendered twice through the consort's own tracks — once through each voice's patch tuned to the
declared temperament, once through the library's own (#0469) — and each note compared with its twin, so everything the samples do on their own cancels
(`src/publisher/temperament_probe.py`, `probe_shift.py`, `probe_reading.py`).

The same cancelling is why a certificate cannot check a GENERATED patch's own corrections: each
region's `tune=` sounds in both twins, so it cancels with the samples, and the probe sends no
controller or switch, so it plays one layer. A patch our tools generate is checked region by
region by its own probe instead -- every region alone, read against its key's declared pitch
(`tools/probe_patch_intonation.py`; the Philharmonia cello's every region reads within 1 cent,
2026-09-29) -- and its corrections are committed in [`../calibration/`](../calibration/_readme.md).

## What a file holds

- `consort`, and `key` — the content it was measured under (`src/publisher/certificate_key.py`):
  per voice its index (the MIDI channel), mix, fx_source path and hash (of its CRLF checkout
  form, whatever line endings the file on disk has: `.gitattributes` pins `*.rpp` to CRLF), every SFZ file its
  TUNED patch copy loads with their hashes, and its compass; for the consort the scale file's
  hash, tonic, reference pitch and the 12 tempered offsets.
- `probe.passes` — notes per key per band.
- `voices[]` — per voice the A4 its declared render sounds, and per band (`low` = the lowest of
  its 12 keys) the `slope` of the declared-minus-equal shift on the declared offsets, its
  `slope_se`, the `fit_rms_cents` of the per-key means about that line, and the `pairs` read.

**Measurements, not verdicts.** The render gate re-judges them every time
(`src/publisher/temperament_certificate.py`): a band certifies when its slope is within 0.25
of 1 by three standard errors and its keys sit on the line to within a quarter of the offsets'
RMS; a voice certifies when every band does and its A4 is within half a semitone of the
declared reference.

## When a certificate goes stale

Any change to the keyed content — re-saving or repointing an fx_source
(`tools/fix_rpp_sample_paths.py`), editing a patch's `.sfz`, changing a consort voice's index,
mix or instrument compass, or `reaper.yaml`'s `tuning:` — makes the render refuse, naming what
changed and the command:

```
.venv\Scripts\python.exe tools\certify_temperament.py --consort <consort>
```

Not keyed, deliberately: pan, send, `level_db`, `duck`, `profile` and a mix's `high_shelf` tone shelf (none moves a pitch). The
REAPER and Sforzando binaries and the sample WAVs are outside the key too — **re-certify after
updating any of them.**

A certificate that does **not** certify is not stale: its voices' tuned patches do not sound the
offsets they carry. That is a render defect to report, and re-certifying will not cure it. Never edit a
certificate by hand; the loader refuses one whose bands do not tile its keyed compass.
