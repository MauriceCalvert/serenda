# gait

The **dance gait cluster** — the melody-over-bass renderer that turns a planned span into a
phrased two-voice dance surface. Relocated here at T12 from `src/figuration/`, the
`gait_renderer_` prefix dropped.

- `gait_renderer.py` — the dispatcher (`render_gait`): melody-over-accompaniment for the periodic
  dances.
- `gait_parts.py` — the gait's two parts (`gait_parts` -> `GaitPart` melody, bass): the melody the
  formation's first part, the bass its foundation, each with its instrument and its seat target read by
  owner selector from `data/seat_targets/gait_2v.yaml` (`SEAT_TARGETS`); resolved once per piece and
  handed to the span render; the drone (`periodic._drone_pitch`) reads the bass part through the same pure
  call (nvoice_parts.md S10.6 items 134-135).
- `gait_bass.py` — the gait bass: the per-beat legal chord tones in preference order
  (`_gait_bass_candidates`: consonant, parallel-clean, seam-imperfect, always BELOW the melody, the
  gait's interval frame, item 136) and the span's bass laid as ONE preference-first legal line with a
  complete lookahead (`_gait_bass_line`, #0362); `_reach_sets` is its legality, shared.
- `gait_bass_priced.py` — the PRICED bass line (G3d.2p): over the same legality, the least-warning line by an
  exact DP over the two previous positions, today's preference ordering the ties; the price is the caller's. An
  optional REFUSAL (a hard predicate on a line prefix, #528's literal loop) turns the extraction into an exact
  depth-first walk under a raised warning budget.
- `gait_span.py` — the gait span body.
- `gait_melody_walk.py` — the walked melody pitches over the frame (nearest-chord-tone stepping).
- `gait_rhythm.py` — the phrase rhythm and strong-beat offsets.
- `gait_walk_line.py` — the gait bass's parallel-perfect guard (`_walk_parallel`), delegating to the
  checker's one authority; the walking-line generator it once held had no caller and was deleted at K11.
