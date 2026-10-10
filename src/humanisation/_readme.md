# humanisation

The **performance pass** — the one place in the project permitted a true render-time random
number generator. It sits past the engraving boundary: the score is byte-reproducible, but two
renders of it may differ, exactly as two performances would.

**Analysis** — derive the per-note context the expressive models need:

- `analysis.py` — the driver; `analysis_context_types.py` its immutable contexts.
- `analysis_metric.py` — metric weight (refused off its `[0, 1]` scale), downbeats, hierarchy, and
  each note's mean weight over its own written grid in the bar (the consort render's length reference).
- `analysis_phrase.py` — where a note sits within its phrase and how far into it.
- `analysis_harmonic.py` — vertical dissonance tension per simultaneity.
- `analysis_melodic_voice.py` — melodic and per-voice context; the melody is the part index the caller
  passes, resolved on the piece's formation from the style's `melody:` selector (the parts core's K9b),
  never a fixed voice number.

**Expression**

- `timing.py`, `timing_offsets.py`, `timing_inegales.py` — onset micro-shifts and the durations
  that follow, including notes inégales in whole-note units.
- `dynamics.py` — per-note performance velocity.
- `articulation.py` — shorten (or, for sustained notes, lengthen) each note, gating the
  time it actually has before the next attack in its own voice; and the gate's SHAPING the
  consort render plays under an instrument's fill (`gate_shaping`: the gate over the gate at the
  note's reference context -- the mean grid weight, no phrase end, no leap).
- `curve.py` — the within-note expressive dimension.
- `performable.py` — the playability guard: refuse a shaped note-set no instrument could
  sound. Run by this layer on its own input and output, and by the `.mid` writer on the
  final event list.
- `voice_profiles.py` — per-voice humanisation: each voice shaped by its own instrument's
  profile over one shared ensemble tempo and one melody selector (`melody_selector`).

**Configuration and target**

- `profile.py`, `profile_model.py` — instrument and style parameter sets, loaded from data; the
  style's required `melody:` rides on the profile.
- `target.py`, `target_loader.py` — the data-driven render-engine descriptor: one engine's MIDI
  dialect, NAMED by each instrument mix (`target:`), never by the operator; it carries no switch
  keys (they are each patch's, in its mix). Import `load_target` from `target_loader`. `target.py`
  also holds what the writer receives per voice: `VoiceCurves` and its per-note
  `NoteArticulation` records (label, shaping, whether a written rest follows).
- `engine.py` — the layer's public entry point; `humanise_with_articulation` also returns the
  records, the written rest read from the score (a chord by its longest member).
- `grip_perform.py` — a chord member performs as its line note (G3d design S7.4): the replay
  seam (`driver_sidecar`) humanises each voice's LINE only, and `member_events` gives every
  member its line note's performed onset, duration and velocity at its own pitch.
- `chords.py` — `snap_chord_onsets`, a no-op on the compose path since G3d (the humaniser
  receives lines only); kept for `tools/humanise_midi.py`'s bare `.mid`.

## Outputs

A humanised performance: the `.human.mid` the render step hands to the audio host, with
timing, velocity, articulation and control curves applied.
