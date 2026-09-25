# tuning / regulation

**The level trims that regulate a sampled rank, as committed data** (operator 2026-09-25:
*"commit the trims as data too"*). A sample set carries whatever level each recording happened
to have; regulating it moves each sample's SFZ `volume=` so every key of the rank sounds equally
loud, as an organ builder regulates a rank. The trims used to live only inside the generated
patch on the sample drive, where nobody could review them; each record here holds them, with the
measurement they came from.

- `renaissance_organ.yaml` — the house organ, VCSL "Renaissance Organ - Full" as extended to key
  96. Its 27 samples spread **6.4 dB** (the top octave 5 dB under the tenor; operator: *"the high
  notes are very quiet compared to the bass drone"*); the trims run −3.07 to +3.30 dB. Rendered
  key by key after regulation, the organ spreads 1.7 dB across its compass, down from 6.7.

## The file

Written by `tools/regulate_sfz.py --measure --write`, read by `publisher.regulation_record`:

- `source` — the patch the trims apply to, by file name (the regulated copy is written beside it
  as `<source stem> (regulated).sfz`), and `source_sha256`, its hash: trims measured on one patch
  are never applied to another.
- `window_s` — the measurement window, seconds after each region's `offset`: the pipe's steady
  speech after its onset.
- `samples` — per sample its loudness (ITU-R BS.1770, as the sampler plays it: the sample from its
  `offset`, plus its `volume=`) and its trim, the rank's median loudness minus its own.

**A record is a measurement, not a voicing.** Reading one refuses a trim that is not the median
minus its loudness, so a hand-edited trim cannot pass. `tools/regulate_sfz.py` (without
`--measure`) writes the regulated patch FROM the record, after measuring the samples again: it
refuses unless the source patch, the window, the sample set and every loudness agree. A changed
library is re-regulated deliberately (`--measure --write`), the record committed, and every
consort using the patch re-certified (`tools/certify_temperament.py`), since the certificate
hashes the regulated patch's tuned copy.

## Outputs

None at render time — the render loads the generated patch, never this file. It is the input
`tools/regulate_sfz.py` writes that patch from, on a new machine or after a library change.
