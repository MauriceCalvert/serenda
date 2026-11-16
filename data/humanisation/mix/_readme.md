# humanisation/mix

One **per-instrument render-mix** per file: `<instrument>.yaml` is how one instrument
ARTICULATES at render time -- the played length of each note (its `fill`), any attack-velocity
boost -- and the MIDI DIALECT its sample patch speaks: the render target (`target:`) and the
patch's own switch keys (`keyswitch:`). The mix stems are exactly `reaper.yaml`'s fx_sources, one
mix per patch, which is why the dialect is declared here and nowhere else: every edge (compose,
`--publish`, `tools/humanise_midi.py --consort`) takes each voice's dialect from its consort's
mixes, and `tools/reaper_render.py`'s render gate (`publisher.render_dialect`) checks the
declaration against the patch and the MIDI against the declaration. Same stems as `data/instruments/`, but a
different concern: this folder is the render SOUND, `data/humanisation/instruments/` is the
timing/velocity FEEL, and `data/instruments/` is the physical playability COMPASS.

Loaded by `src/mix/instrument_mix.py` (`load_instrument_mix` -> `build_instrument_mix`) into an
`InstrumentMix`; a consort references it per voice via its `mix:` stem. `fill` is the played
length as a fraction of the gap to the next onset in the same voice: `< 1` leaves a re-attack
gap, `1` releases exactly on the next onset, above 1 connects into the next note across a pitch
change. A fill at or below 1 is the label's length at the note's REFERENCE weight (the mean over
its own written grid in the bar): each note plays `min(1, fill x shaping)`, the performance's
shaping lifting the weak beats, breathing at a phrase end and detaching a leap, so over a bar the
fill keeps the mean the ear tuned; a fill above 1 plays as authored (2026-09-29, render_mix S5.1).
A note is never held past the voice's next re-attack of its own pitch, however many notes
later that comes (`exordium_played_length._connection_fill`; an adjacent repeat therefore caps the
fill at 1). Above `MAX_FILL` = 2 is refused at load as an
authoring slip. (From 2026-09-15 to 2026-09-17 a fill above 1 was refused, finding #0382: the
render's one-bend-per-channel temperament could not tune two sounding notes. The temperament is
tuned into the patch since #0469, and the operator lifted the cap.) Every fill is parsed as an EXACT `Fraction` via
`Fraction(str(x))`, so `0.60` is `3/5`, never the binary-float approximation -- this is the
byte-identity the design turns on. External YAML is treated as faulty: a missing label simply
takes `default_fill`; a bad value throws with a fix-obvious message.

## Keys

`target` is required; every other key is optional with a default. The top level is a mapping.

- `target` -- **required** str, a `data/humanisation/targets/` stem: the MIDI dialect this
  instrument's patch speaks (loudness by velocity or on a CC; articulation by note length or by
  keyswitch). `vpo_ks` for the eleven VPO `-KS` patches, `philharmonia` for the cello, `vcsl` for
  every keyboard, the harp and the recorders. A missing or unknown target is refused at load
  (2026-09-29, the Philharmonia cello landing's phase B, which retired the operator's `--target`).

- `articulation` -- optional map `{label: {fill, velocity_boost}}`, default `{}`: the played
  character per articulation label. Each label is validated against the legal
  `ARTICULATION_LABELS` set (an unknown label throws, A003 drift guard). Common labels: `legato`,
  `non_legato`, `tenuto`, `staccato`. Each entry:
  - `fill` -- **required within an entry.** A number or `"p/q"` string, parsed to an exact
    Fraction; must be `> 0` and `<= MAX_FILL` (= 2). The
    played-length fraction for a note with that label.
  - `velocity_boost` -- optional int, default `0`, in `0..MIDI_DATA_MAX`: velocity ADDED to the
    note-on. Applied to a LEAD note only -- a ducked voice never takes it (render_mix S5.1). Used
    for a bow-attack bite or a staccato accent.
- `default_fill` -- optional fill (number or `"p/q"` string), default `"2/5"` (`0.4`): the
  played length for a note whose label is unlabelled or not in `articulation`. Same Fraction
  parsing and `0 < fill <= MAX_FILL` bounds. A plucked keyboard sits near `0.92`-`1.0`; a bowed
  string detache sits near `0.80`. The piano plays FINGER LEGATO, `1.16` (2026-11-16, by ear: about 50 ms of key
  overlap on an eighth at 93 bpm), with its `treble_fill` below.
- `rest_threshold` -- RETIRED 2026-09-29 and refused at load (with every key the schema does not
  name): it was a fraction of the PERFORMED gap above which a note counted as followed by a rest,
  and the performed gap already holds the gate and the rubato, so a note in a ritardando read as a
  rest. Whether a written rest follows is the score's fact, carried by the performance
  (`NoteArticulation.rest_follows`); such a note keeps its performed length and velocity.
- `keyswitch` -- map `{label: MIDI switch note}`, default `{}`: THIS instrument's own
  keyswitch layout, matching the switch keys of the sample patch its fx_source loads. Each label is
  validated against `ARTICULATION_LABELS`; each note is an int in `0..MIDI_DATA_MAX`. Present
  EXACTLY when the mix's `target` selects articulation by keyswitch, and then naming all four
  labels (a label with no key would play whichever switch latched last); both are refused at load.
  Empty for a patch with no switch range (a VCSL keyboard, harp or recorder), which articulates by
  note length (`fill`) only. The map is the PATCH's, never the target's (a target file carrying a
  map is refused), because the patches place their switch keys to clear each instrument's range
  (the VPO `-KS` patches: violin/viola/viol_treble/winds at 36/40, violone at 72/76,
  bassoon/horn/viol_tenor/viol_bass at 84/88; the generated Philharmonia cello at 24/25, below its
  compass, since 2026-09-28). The writer arms it for every labelled note of a voice on this mix,
  on every route (compose, and `tools/humanise_midi.py --consort`); the render gate refuses a
  patch whose switch range does not hold these keys, and a MIDI that arms any other.
- `string_ring` -- optional fill (number or `"p/q"` string), default absent: the played length of
  a note the bow CROSSES AWAY FROM, as a fraction of the gap to the next onset. Must be `> 1`
  (a ring by definition sounds INTO the next note) and `<= MAX_FILL` (= 2). A bowed note does not
  stop when the bow leaves it -- the string goes on vibrating until the hand takes it again -- so
  a broken chord bowed UP across the strings leaves its bass note sounding under the figure
  above. That ring is why one line on a cello reads as two voices (operator ear 2026-09-18, "i
  don't hear the bow changing strings when playing broken chords"). Which string a note is
  stopped on is read from the instrument's OWN authored string set
  (`data/instruments/<stem>.yaml`, `reach.method: strings`, via `src/mix/mix_string_ring.py`),
  so the key requires a mix stem that names such an instrument and never re-declares an
  open-string map. Only an UPWARD crossing rings (same ear, same day: ringing every crossing was
  "mushy ... like an electronic synthesiser" -- a ring left above the line covers it and beats
  against it). One string, a hand shift along one string, and a crossing down all keep the
  label's fill. Absent on every plucked, struck and blown instrument -- nothing rings behind
  them. `cello` carries `1.5`. The one exception is a string nothing damps, behind `open_strings`
  (below), switched on per instrument.
- `open_strings` -- optional block, default absent; requires `string_ring` (2026-09-29,
  `docs/Tier5_Guides/bowed_string_dynamics.md` 8.2-8.4, via `src/mix/mix_open_strings.py`). Exactly
  four keys, all required: `enabled` (true/false -- THE PER-INSTRUMENT SWITCH, off until the
  operator has heard that instrument with it); `ring_either_way` (`open_strings`: a note on an
  OPEN string rings whichever way the bow crosses away from it -- the violin family's value, an
  unfretted fingerboard; `every_note`: any note does -- a fretted viol's, the fret terminating the
  string as the nut does); `ring_either_way_fill` (2026-09-30), the fill such a note rings at when
  the bow crosses DOWN off it -- above 1 and never longer than `string_ring`, which it keeps crossing
  up (a downward ring sounds over the line); and `resonance`, the sympathetic resonator bank the
  render adds on the voice's track, tuned to the instrument's open strings as the render plays them
  (`src/publisher/sympathetic_strings.py`), with exactly `decay_s` (T60 at a string's
  fundamental), `decay_high_s` at `decay_high_hz` (the upper partials; never longer than
  `decay_s`), and `level_db` (how far under itself a steady partial exactly on a string's
  fundamental is answered; below 0). The ranges are the resonator's slider ranges, refused at load
  rather than clamped by REAPER; an instrument with more than 6 strings is refused. Switched off,
  the block changes nothing anywhere. Switched on, it stales the temperament certificate of every
  consort holding the instrument (the bank sits in the chain the probe measures): re-certify them.
  `cello` carries one, ON since 2026-09-30 (the operator: *"good but needs to be more subtle"* on
  1.5, 1.0 s / 0.25 s and -24 dB, then *"approved"*): `open_strings`, downward rings 1.25, T60 0.7 s /
  0.175 s at 2 kHz, -30 dB. Every other instrument authors none.
- `high_shelf` -- optional block, default absent (2026-10-03, via `src/mix/mix_tone_shelf.py`): exactly
  `freq_hz` (the corner, 500-16000) and `gain_db` (above it, non-zero, -12..12), the ranges of the JSFX
  the render appends after the sampler (`src/publisher/tone_shelf.py`, `fx_sources/jsfx/tone_shelf.jsfx`, an RBJ
  high shelf). Timbre only -- no certificate keys it, so it may change without re-certifying.
  No instrument authors one now: `recorder_soprano`'s -4 dB at 3 kHz (2026-10-03, "-6 dB AND DULLER") was deleted
  the same day, when the measured cause -- register -- was cured in the patches (data/tuning/regulation/vcsl_recorder_*.yaml).
- `treble_fill` -- optional block, default absent (2026-11-16, via `src/mix/mix_treble_fill.py`): exactly
  `from_key` and `to_key` (int MIDI keys, from below to) and `fill` (a connecting fill, above 1 and at most
  `MAX_FILL`). A note's CONNECTING fill (above 1, its own or the consort duck's) is itself at and below `from_key`,
  `fill` at and above `to_key`, linear between: a struck string's tone dies faster the higher the string, so the
  treble holds its key longer. A detached fill (at or below 1) is untouched, a repeated pitch still releases at its
  re-attack, and a rise from a fill above `fill` is refused at render (it would shorten the treble). Played length
  only -- no certificate keys it. `piano` authors `{from_key: 48, to_key: 84, fill: 2}` (the operator, of the
  Steinway's upper register: "plinky", "the player lifts his finger too quickly"; he chose a rise over a uniform
  longer fill, then "a bit stronger", then "start the effect at C3").
- `accompanying_registration` -- optional mix stem, default absent: this instrument's LIGHTER
  registration, which it plays wherever it is a keyboard accompanying solo instruments (the global
  balance rule, `src/mix/consort_accompaniment.py`, render_mix.md S5.3). `harpsichord` names
  `harpsichord_lute`, its lute stop. It must name another mix file, and that file may not declare one
  of its own (one step lighter, never a chain). Absent: the instrument keeps its mix everywhere.
