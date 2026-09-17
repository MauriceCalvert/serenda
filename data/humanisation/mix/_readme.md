# humanisation/mix

One **per-instrument render-mix** per file: `<instrument>.yaml` is how one instrument
ARTICULATES at render time -- the played length of each note (its `fill`), any attack-velocity
boost, and the keyswitch layout of its sample patch. Same stems as `data/instruments/`, but a
different concern: this folder is the render SOUND, `data/humanisation/instruments/` is the
timing/velocity FEEL, and `data/instruments/` is the physical playability COMPASS.

Loaded by `src/mix/instrument_mix.py` (`load_instrument_mix` -> `build_instrument_mix`) into an
`InstrumentMix`; a consort references it per voice via its `mix:` stem. `fill` is the played
length as a fraction of the gap to the next onset in the same voice: `< 1` leaves a re-attack
gap, `1` releases exactly on the next onset, above 1 connects into the next note across a pitch
change (a repeated pitch releases at its re-attack). Above `MAX_FILL` = 2 is refused at load as an
authoring slip. (From 2026-09-15 to 2026-09-17 a fill above 1 was refused, finding #0382: the
render's one-bend-per-channel temperament could not tune two sounding notes. The temperament is
tuned into the patch since #0469, and the operator lifted the cap.) Every fill / threshold is parsed as an EXACT `Fraction` via
`Fraction(str(x))`, so `0.60` is `3/5`, never the binary-float approximation -- this is the
byte-identity the design turns on. External YAML is treated as faulty: a missing label simply
takes `default_fill`; a bad value throws with a fix-obvious message.

## Keys

All keys are optional; each has a default. The top level is a mapping.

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
  string detache sits near `0.80`.
- `rest_threshold` -- optional fill (number or `"p/q"` string), default `"3/10"` (`0.3`): a note
  already followed by a real rest longer than this fraction of its inter-onset gap keeps its
  natural attack (no fill applied). Must be strictly in `(0, 1)`.
- `keyswitch` -- optional map `{label: MIDI switch note}`, default `{}`: THIS instrument's own
  keyswitch layout, matching whichever `-KS` sample patch its fx_source loaded. Each label is
  validated against `ARTICULATION_LABELS`; each note is an int in `0..MIDI_DATA_MAX`. Empty for
  an instrument with no keyswitch patch (a VCSL recorder / keyboard, or a plain `-SOLO-PERF` VPO
  patch) -- that voice then articulates by note-length (`fill`) only. The map is PER-INSTRUMENT
  (not per-target), because the VPO KS patches place their switch keys at different octaves to
  clear each instrument's range (violin/viola/winds at 36/40; cello/bassoon/horn at 84/88), so no
  one piece-global target map can serve a mixed consort. INERT unless rendered through a
  keyswitch-mode target (e.g. `vpo_ks`).
- `accompanying_registration` -- optional mix stem, default absent: this instrument's LIGHTER
  registration, which it plays wherever it is a keyboard accompanying solo instruments (the global
  balance rule, `src/mix/consort_accompaniment.py`, render_mix.md S5.3). `harpsichord` names
  `harpsichord_lute`, its lute stop. It must name another mix file, and that file may not declare one
  of its own (one step lighter, never a chain). Absent: the instrument keeps its mix everywhere.
