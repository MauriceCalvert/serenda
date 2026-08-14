# gait

The **dance gait cluster** — the melody-over-bass renderer that turns a planned span into a
phrased two-voice dance surface. Relocated here at T12 from `src/figuration/`, the
`gait_renderer_` prefix dropped.

- `renderer.py` — the dispatcher (`render_gait`): melody-over-accompaniment for the periodic
  dances.
- `bass.py` — the walking / gait bass positions and their parallel-safe seating.
- `dev_frame.py` — the per-span developmental harmonic frame and its anchors.
- `dev_span.py` — the developmental span body.
- `gait_span.py` — the gait span body.
- `melody_walk.py` — the walked melody pitches over the frame (nearest-chord-tone stepping).
- `rhythm.py` — the phrase rhythm and strong-beat offsets.
- `walk_line.py` — the deferred dances' shared parallel-safe walking line (`_walk_parallel`).
