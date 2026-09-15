# gait

The **dance gait cluster** — the melody-over-bass renderer that turns a planned span into a
phrased two-voice dance surface. Relocated here at T12 from `src/figuration/`, the
`gait_renderer_` prefix dropped.

- `gait_renderer.py` — the dispatcher (`render_gait`): melody-over-accompaniment for the periodic
  dances.
- `gait_bass.py` — the gait bass: the per-beat legal chord tones in preference order
  (`_gait_bass_candidates`: consonant, parallel-clean, seam-imperfect) and the span's bass laid as
  ONE preference-first legal line with a complete lookahead (`_gait_bass_line`, #0362); the
  development span's seam bass position.
- `gait_dev_frame.py` — the per-span developmental harmonic frame and its anchors.
- `gait_dev_span.py` — the developmental span body.
- `gait_span.py` — the gait span body.
- `gait_melody_walk.py` — the walked melody pitches over the frame (nearest-chord-tone stepping).
- `gait_rhythm.py` — the phrase rhythm and strong-beat offsets.
- `gait_walk_line.py` — the deferred dances' shared parallel-safe walking line (`_walk_parallel`).
