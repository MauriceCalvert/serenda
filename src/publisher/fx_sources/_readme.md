# publisher / fx_sources

The **per-instrument REAPER project templates** — one `.rpp` per instrument, holding that
instrument's sampler and effect state. This is the one irreducibly manual part of the project:
a plugin's binary state cannot be authored as data, so each `.rpp` is made by hand in REAPER
and everything downstream is generated from it. See `publisher/_readme.md` §4 for the
authoring procedure.

- **Keyboard** — `harpsichord.rpp` (VCSL English Normal, loaded through the generated `... (down to key 29) (regulated).sfz` copy that plays F1-A1 from the transposed A#1 sample (`tools/extend_sfz_compass.py`) and sets every struck sample onto the rank's register curve (`tools/regulate_sfz.py`, trims committed in `data/tuning/regulation/`)), `harpsichord_lute.rpp` (the same harpsichord on its Lute stop, a registration variant, generated and regulated the same way: repointed from `harpsichord.rpp` by `tools/fix_rpp_sample_paths.py`), `clavichord.rpp` (the VCSL Italian harpsichord, through its regulated copy), `organ.rpp` (VCSL Renaissance Organ - Full, loaded through the generated `... (up to key 96) (regulated).sfz` copy: keys 90-96 play the transposed E6 sample (`tools/extend_sfz_compass.py`) and every sample sounds at one loudness (`tools/regulate_sfz.py`, trims committed in `data/tuning/regulation/`); operator 2026-09-25), `piano.rpp`, `harp.rpp`.
- **Strings** — `violin.rpp`, `viola.rpp`, `cello.rpp`, `violone.rpp`, and the viol consort
  (`viol_treble.rpp`, `viol_tenor.rpp`, `viol_bass.rpp`). `cello.rpp` loads the generated
  Philharmonia cello, `P:/Philharmonia/Cello/cello-philharmonia.sfz` (written by
  `tools/prepare_philharmonia_cello.py` + `tools/build_philharmonia_cello_patch.py`; two bows on
  switch keys 24/25; every region's level, start and tune from its committed calibration record in
  `data/tuning/calibration/`; since 2026-09-28): it was made by repointing the VPO cello's slot (only the
  SFZ path differs), so it keeps that slot's saved `sw_last=84`, which is inert
  (outside the patch's switch range 23-26; `publisher/_readme.md` §4 *Moving a sample library*).
  The other strings and the viols load VPO `-KS` patches (`viol_tenor` and `viol_bass` the VPO
  cello's, as stand-ins).
- **Winds** — `flute_concert.rpp`, `oboe.rpp`, `bassoon.rpp`, and the recorder consort
  (soprano, alto, tenor, bass, and `recorder_great_bass.rpp`: VCSL has no great bass, so it is
  `recorder_bass.rpp` repointed by `tools/fix_rpp_sample_paths.py` at the generated
  `Baroque Bass Recorder - Sustain (down to key 48).sfz` copy, whose keys 48-52 play the F3 sample
  transposed down (`tools/extend_sfz_compass.py`; R4, 2026-10-02 night)).
- **Brass** — `trumpet_natural.rpp`, `horn_natural.rpp` (valveless: the harmonic-series lock in
  `playability/` exists for these).
- `reverb_bus.rpp` — the shared convolution room, on by default.
- `ir/` — the impulse response that room uses.
- `jsfx/` — effects written as TEXT, so unlike the `.rpp` states they are authored in the repo:
  `sympathetic_strings.jsfx`, the resonator bank a bowed voice gets when its instrument's open
  strings are switched on (2026-09-29; `publisher.sympathetic_strings`, render_mix.md §5.7). REAPER
  loads a JSFX only from its own `Effects` folder, so the render installs it there as
  `serenda/sympathetic_strings.jsfx` and rewrites any copy that differs; never edit the installed
  copy. Line endings pinned LF (`.gitattributes`): a certificate keys its hash. And
  `tone_shelf.jsfx` (2026-10-03), the gentle high shelf an instrument mix's `high_shelf` appends after the
  sampler (`publisher.tone_shelf`), installed the same way as `serenda/tone_shelf.jsfx`; timbre only, keyed by
  no certificate.

## Outputs

None — these are inputs. The render step assembles the per-voice tracks from them and drives
REAPER to audio.
