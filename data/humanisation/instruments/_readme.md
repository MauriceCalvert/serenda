# humanisation/instruments

One **per-instrument humanisation profile** per file: `<instrument>.yaml` is the PHYSICAL
performance feel of one player -- its expressive timing offsets, its dynamic (velocity) window
and shaping, its articulation gates, and which humanisation models it runs. Same stems as
`data/instruments/`, but a different concern: this folder is timing/velocity FEEL, `data/instruments/`
is the physical playability COMPASS, and `data/humanisation/mix/` is the render SOUND (fill /
keyswitch). All three coexist per instrument; do not conflate them.

Loaded by `src/humanisation/profile.py` (`load_profile(instrument, style)`), which MERGES this
instrument file with a `data/humanisation/styles/` file -- style values override the instrument
where both set a key -- into one `HumanisationProfile` (schema in
`src/humanisation/profile_model.py`). External YAML is treated as faulty: EVERY shaping key falls back
to a defined default, so a file may set only the fields that differ from the built-in default;
the two files may be written either as nested mappings or as inline flow maps
(`timing: {melodic_lead_ms: 24.0, ...}`). At least one of the instrument or style file must
exist, or the load fails loudly rather than humanising with pure defaults under a misleading name;
and since the parts core's K9b the STYLE file must in fact exist, because it carries the one key with no
default (`melody:`, below). A missing instrument file still contributes nothing.

The three model spans below (`timing`, `dynamics`, `articulation`) share ONE schema across this
folder and `styles/`; this documents it once. The one exception is the style's required `melody:` (the owner
selector of the part that sings, `styles/_readme.md`): an instrument file that states it is refused. Defaults shown are the built-in fallbacks
(`_DEFAULT_TIMING` / `_DEFAULT_DYNAMICS` / `_DEFAULT_ARTICULATION`).

## timing (expressive time shaping, ms unless noted)

- `melodic_lead_ms` -- float, default `20.0`: how early the melody arrives (subtracted from its
  onset), so the hands are not locked in lockstep.
- `agogic_downbeat_ms` -- float, default `15.0`: the downbeat's delay (weight it by lingering).
- `agogic_peak_ms` -- float, default `25.0`: the delay / lean on the phrase peak note.
- `agogic_syncopation_ms` -- float, default `-20.0`: a syncopation's anticipation (negative =
  early).
- `rubato_max_accel` -- float, default `1.08`: peak tempo multiplier at the phrase's push.
- `rubato_max_decel` -- float, default `0.85`: the tempo multiplier at the cadential relaxation.
- `rubato_peak_position` -- float `0`..`1`, default `0.4`: the phrase position of peak tempo.
- `rubato_cadence_start` -- float `0`..`1`, default `0.85`: the phrase position the ritardando
  begins.
- `motor_interval_coef` -- float, default `8.0`: ms added per semitone of leap beyond an octave
  (a wider leap takes more time).
- `stochastic_sigma` -- float, default `0.008`. Retained in the schema but NOT yet consumed (the
  Ornstein-Uhlenbeck drift model is unbuilt, not illegal); kept so the YAML round-trips.
- `stochastic_theta` -- float, default `0.3`. Same: retained, not yet consumed.

## dynamics (velocity window and shaping)

- `velocity_min` -- int, default `40`: floor of the velocity window. The merged profile asserts
  `MIN_PLAYED_VELOCITY (2) <= velocity_min <= velocity_max <= 127` (velocity 1 is the keyswitch
  arm's, reserved).
- `velocity_max` -- int, default `110`: ceiling of the velocity window.
- `phrase_envelope_strength` -- float, default `1.0`: how strongly the phrase arch swells and
  relaxes the dynamic.
- `phrase_peak_position` -- float `0`..`1`, default `0.4`: where in the phrase the dynamic peaks.
- `metric_weight_range` -- int, default `8`: velocity spread driven by metric weight (strong
  beats louder).
- `harmonic_tension_boost` -- int, default `12`: velocity added on harmonic tension.
- `contour_range` -- int, default `10`: velocity spread following the melodic contour.
- `voice_balance_melody` -- int, default `8`: velocity lift for the melody voice.
- `voice_balance_thematic` -- int, default `5`: velocity lift for a thematic (subject-carrying)
  voice.
- `touch_variation` -- int, default `4`. Retained but NOT yet consumed (the touch model is
  unbuilt); kept for round-trip.

## articulation (played-length gates as fractions of written length)

The gate's context part -- the metric lift, the phrase-end breath and the leap's detachment --
also reaches every CONSORT render since 2026-09-29, as each note's shaping under its instrument
mix's fill (`humanisation.articulation.gate_shaping`, render_mix.md S5.1). The merged profile
therefore bounds the factors that shaping divides by, refusing a slip at load.

- `default_gate` -- float, default `0.92`: the default played fraction (the merged profile
  asserts `> 0`).
- `legato_gate` -- float, default `1.05`: the gate for a legato note.
- `staccato_gate` -- float, default `0.60`: the gate for a staccato note.
- `phrase_end_gate` -- float, default `0.85`: the gate on a phrase-ending note (a small breath).
  Must lie in `(0, 1]`: a breath shortens, never holds longer.
- `fast_passage_gate` -- float, default `0.88`: the gate in a fast passage. Must be `> 0`.
- `notes_inegales_ratio` -- float, default `0.0` (off): the long:short swing applied to paired
  subdivisions (`1.5` = a dotted lilt).
- `notes_inegales_threshold` -- float, default `0.125`: the note-value at/below which inegales
  applies (whole-note units; `0.125` = eighths).
- `metric_articulation` -- float, default `0.0`: how strongly a note's gate shortens as its
  metric weight falls (`0` = uniform detach; higher = weak beats lift while strong beats stay
  full -- the dance bounce). Must lie in `[0, 1)`: at 1 the weakest beat's gate is zero.
- `melody_legato` -- float, default `1.0`: the melody voice's gate is multiplied by this so the
  tune sings above a crisp accompaniment (`1.0` = no singing line). Must be `> 0`.

## enabled_models

- `enabled_models` -- optional list, default all three (`[timing, dynamics, articulation]`): which
  models run. Every entry must be one of that set (an unknown model throws). Order is ignored --
  the canonical application order (timing, then dynamics, then articulation) is always used.
