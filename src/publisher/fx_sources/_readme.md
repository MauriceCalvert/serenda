# publisher / fx_sources

The **per-instrument REAPER project templates** — one `.rpp` per instrument, holding that
instrument's sampler and effect state. This is the one irreducibly manual part of the project:
a plugin's binary state cannot be authored as data, so each `.rpp` is made by hand in REAPER
and everything downstream is generated from it. See `publisher/_readme.md` §4 for the
authoring procedure.

- **Keyboard** — `harpsichord.rpp` (VCSL English Normal, loaded through the generated `... (down to key 29) (regulated).sfz` copy that plays F1-A1 from the transposed A#1 sample (`tools/extend_sfz_compass.py`) and sets every struck sample onto the rank's register curve (`tools/regulate_sfz.py`, trims committed in `data/tuning/regulation/`)), `harpsichord_lute.rpp` (the same harpsichord on its Lute stop, a registration variant, generated and regulated the same way: repointed from `harpsichord.rpp` by `tools/fix_rpp_sample_paths.py`), `clavichord.rpp` (the VCSL Italian harpsichord, through its regulated copy), `organ.rpp` (VCSL Renaissance Organ - Full, loaded through the generated `... (up to key 96) (regulated).sfz` copy: keys 90-96 play the transposed E6 sample (`tools/extend_sfz_compass.py`) and every sample sounds at one loudness (`tools/regulate_sfz.py`, trims committed in `data/tuning/regulation/`); operator 2026-09-25), `piano.rpp`, `harp.rpp`.
- **Strings** — `violin.rpp`, `viola.rpp`, `cello.rpp`, `violone.rpp`, and the viol consort
  (`viol_treble.rpp`, `viol_tenor.rpp`, `viol_bass.rpp`).
- **Winds** — `flute_concert.rpp`, `oboe.rpp`, `bassoon.rpp`, and the recorder consort
  (soprano, alto, tenor, bass).
- **Brass** — `trumpet_natural.rpp`, `horn_natural.rpp` (valveless: the harmonic-series lock in
  `playability/` exists for these).
- `reverb_bus.rpp` — the shared convolution room, on by default.
- `ir/` — the impulse response that room uses.

## Outputs

None — these are inputs. The render step assembles the per-voice tracks from them and drives
REAPER to audio.
