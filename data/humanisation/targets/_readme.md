# humanisation/targets

One **render target** per file: `<name>.yaml` is the DIALECT of one render engine -- how the
abstract performance curve (dynamics, articulation, vibrato, pedal) is emitted as MIDI for a
specific synth or sample library. A "target" is a render ENGINE, not an instrument, and it is
NAMED BY THE PATCH: each `data/humanisation/mix/<stem>.yaml` (1:1 with the fx_source that loads
its patch) declares the `target:` its patch speaks, and every edge takes each voice's dialect from
its consort's mixes. Nobody passes one: the `--target` flag was retired 2026-09-29 (the
Philharmonia cello landing, phase B) and is refused with the fix.

The live dialects, each named by the mixes whose patches speak it:

- `vpo_ks` -- the eleven Virtual Playing Orchestra `-SOLO-PERF-KS` patches (CC1, keyswitch, a 74 attack).
- `philharmonia` -- the generated Philharmonia cello (CC1 crossfades, keyswitch, a 74 attack that
  selects nothing on its amp_veltrack=0).
- `vcsl` -- every VCSL patch: the keyboards, the harp, the recorders (velocity, duration).

`pianoteq_harpsichord` (the one dialect that rolls chords), `sine_baroque`, `berlin_free_orchestra`
and `gm_soundfont` name no loaded patch: they are the emitter's per-mode TEST FIXTURES (a CC11
trim, the chord roll, a CC11-only dialect). `vpo` (the no-switch twin of `vpo_ks`) was deleted with
`--target`; `vcsl` was `vcsl_recorder` until then.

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
  `vpo_ks` and `philharmonia` (`74`).

### articulation (how legato/staccato is selected)

- `articulation.mode` -- `duration` or `keyswitch`, default `duration`. `duration` carries
  articulation by note length; `keyswitch` selects it by switch key, and every mix naming the
  target must then carry the patch's own `keyswitch:` map for all four labels.
- `articulation.map` -- REFUSED (2026-09-29). Which label presses which key is the PATCH's: each
  patch places its switch keys to clear its own compass, so they live in the mix's `keyswitch:`.
  The old target map was a fallback that armed a violin's 36/40 on the Philharmonia cello.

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
