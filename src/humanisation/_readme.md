# humanisation

The **performance pass** — the one place in the project permitted a true render-time random
number generator. It sits past the engraving boundary: the score is byte-reproducible, but two
renders of it may differ, exactly as two performances would.

**Analysis** — derive the per-note context the expressive models need:

- `analysis.py` — the driver; `analysis_context_types.py` its immutable contexts.
- `analysis_metric.py` — metric weight, downbeats, hierarchy.
- `analysis_phrase.py` — where a note sits within its phrase and how far into it.
- `analysis_harmonic.py` — vertical dissonance tension per simultaneity.
- `analysis_melodic_voice.py` — melodic and per-voice context.

**Expression**

- `timing.py`, `timing_offsets.py`, `timing_inegales.py` — onset micro-shifts and the durations
  that follow, including notes inégales in whole-note units.
- `dynamics.py` — per-note performance velocity.
- `articulation.py` — shorten (or, for sustained notes, lengthen) each note.
- `curve.py` — the within-note expressive dimension.

**Configuration and target**

- `profile.py`, `profile_model.py` — instrument and style parameter sets, loaded from data.
- `target.py`, `target_loader.py` — the data-driven render-engine descriptor.
- `engine.py` — the layer's public entry point.

## Outputs

A humanised performance: the `.human.mid` the render step hands to the audio host, with
timing, velocity, articulation and control curves applied.
