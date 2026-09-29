# humanisation/targets

One **render target** per file: `<name>.yaml` is the DIALECT of one render engine -- how the
abstract performance curve (dynamics, articulation, vibrato, pedal) is emitted as MIDI for a
specific synth or sample library. A "target" is a render ENGINE, not an instrument: the same
piece renders through `gm_soundfont` (the cheap general-MIDI soundfont audition), `pianoteq_harpsichord`
(a plucked target), `vpo` / `vpo_ks` (Virtual Playing Orchestra), `sine_baroque` / `vcsl_recorder`
/ `berlin_free_orchestra` (sustained wind/string libraries). A render names one with
`--target <name>`.

Loaded by `src/humanisation/target_loader.py` (`load_target` -> `build_target`) into a
`RenderTarget` (dataclass + invariants in `src/humanisation/target.py`). The adapter is generic;
each engine's quirks are data (A003). The central switch is `dynamic.mode`: it encodes the whole
plucked/sustained split -- a `velocity` target samples the dynamic curve to ONE note-on velocity
at each onset and emits no CC (keeps the keyboard corpus byte-identical); a `cc` target emits the
curve as a continuous CC stream. External YAML is treated as faulty: a missing field takes its
documented default; a contradictory descriptor throws with a fix-obvious message. A sub-span may
be written as `none` or null or omitted entirely -- all mean "feature absent" and collapse to its
defaults (e.g. `vibrato: none`).

## Keys

The top level is a mapping of sub-spans; every span and field is optional with a default.

### dynamic (how loudness is carried)

- `dynamic.mode` -- `velocity` or `cc`, default `velocity`. `cc` REQUIRES `dynamic_cc` (a cc
  target with no CC is an authoring error, not a silent fallback). `velocity` FORBIDS
  `dynamic_cc` / `expression_cc` / `attack_velocity` (velocity IS the dynamic).
- `dynamic.dynamic_cc` -- int CC number in `0..MIDI_DATA_MAX` or null (default null): the CC that
  carries the loudness curve in `cc` mode (`1` for VPO/SINE, `11` for a GM soundfont).
- `dynamic.expression_cc` -- int CC or null (default null): a secondary expression/trim CC (e.g.
  CC11 trimming a CC1 dynamic on SINE). Only meaningful in `cc` mode.
- `dynamic.attack_velocity` -- int in `MIN_PLAYED_VELOCITY..MIDI_DATA_MAX` (2..127; 1 is the
  keyswitch arm's reserved velocity) or null (default null): pins EVERY played
  note-on to one fixed attack weight so the CC owns loudness and the phrase dynamic does not
  double-count through the engine's `amp_veltrack`. Forbidden in `velocity` mode. Used by
  `vpo_ks` (`74`).

### articulation (how legato/staccato is selected)

- `articulation.mode` -- `duration` or `keyswitch`, default `duration`. `duration` carries
  articulation by note length and FORBIDS a keyswitch map (a map with `duration` throws).
- `articulation.map` -- map `{label: MIDI switch note}`, default `{}`: the keyswitch layout for
  `keyswitch` mode. Each note an int in `0..MIDI_DATA_MAX`. NOTE: for a consort render the
  emitter prefers the per-voice `data/humanisation/mix/<stem>.yaml` `keyswitch:` block; this
  target map is the single-instrument-audition FALLBACK (the common c2/e2 = 36/40 layout).

### vibrato / pedal

- `vibrato.cc` -- int CC or null (default null / `none`): the CC that rides vibrato depth. `none`
  when vibrato is baked into the samples (VPO) or absent.
- `pedal.cc` -- int CC or null (default null / `none`): the sustain-pedal CC. `none` for a
  harpsichord / recorder.

### chord_roll

- `chord_roll.ms_per_note` -- number, default `0.0` (roll disabled): ms of arpeggiation spread
  between simultaneous notes of a chord; must be `>= 0`. Used by `pianoteq_harpsichord` (`12`).
- `chord_roll.direction` -- `up` or `down`, default `up`: the roll direction.

### cc_resolution_per_whole

- `cc_resolution_per_whole` -- top-level int, default `16`, must be `>= 1`: the CC-emission grid
  density, in points per whole note (a 16th-note grid by default). Governs how finely a `cc`-mode
  curve is sampled.
