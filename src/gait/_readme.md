# gait

The **dance gait cluster** — the melody-over-bass renderer that turns a planned span into a
phrased two-voice dance surface. Relocated here at T12 from `src/figuration/`, the
`gait_renderer_` prefix dropped.

- `gait_renderer.py` — the dispatcher (`render_gait`): melody-over-accompaniment for the periodic
  dances.
- `gait_bass.py` — the walking / gait bass positions and their parallel-safe seating.
- `gait_dev_frame.py` — the per-span developmental harmonic frame and its anchors.
- `gait_dev_span.py` — the developmental span body.
- `gait_span.py` — the gait span body.
- `gait_melody_walk.py` — the walked melody pitches over the frame (nearest-chord-tone stepping).
- `gait_rhythm.py` — the phrase rhythm and strong-beat offsets.
- `gait_walk_line.py` — the deferred dances' shared parallel-safe walking line (`_walk_parallel`).
