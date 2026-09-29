# register/ — register geometry shared by the planner and the realizer

Pure seat and frame arithmetic: nothing here makes notes, and nothing here imports `realizer/` —
so the planner reads the same rules the renderer seats by (A007), never a restatement.

- `skeleton.py` — the per-bar base-position skeleton: a key's `pos -> midi` mapper
  (`key_pos_midi`) and its exact mirror `midi -> pos` (`key_midi_pos`, None for a pitch that is no
  degree of the key; the N-voice companion thread's key-seam re-expression, prelude_voices.md §10
  S1.5a), both over one key -> scale selection, a chord root's degree in the frame
  (`root_degree_in_frame`), the octaves that seat it (`octave_seats`) and the throwing /
  non-throwing voice seats (`voice_base_pos`, `voice_base_fits`).
- `seat_window.py` — how much compass a tiled cell needs (`cell_reach`) and the born-in-compass
  budget the spun figure seat reserves (`fig_seat_window`).
- `support_seat.py` — the spun chord window's PAIR seat (#0264): `pair_seats` (the figure near
  its planned target, the support among the octaves that clear it), `pair_seats_at` (the same aimed
  at a given support target -- the planner's derived later window, S1.0 C12), `support_target` (the
  window's planned walk seat off the lane door, C14) and `support_octave`. The
  render seats every spun window whose walk sounds through it, and a D.solo's runner-alone window
  through `figure_seat`, the pair's figure half (S1.4 B1); the draw-time prediction is
  `realizer/spun_seat.cell_seats_spans`. Moved out of the realizer at S1.0 C10.
- `chord_window.py` — the sub-bar chord window (`bar_windows`, `ChordWindow`): the harmonic
  grain a bar is seated against, one window per bar on a bar clock, two where the half-bar clock
  splits it. Moved from `realizer/realize_window.py` at S1.0 C10 (RQ11).
- `span_frame.py` — the per-span register frame: `texture_of` (the span's PLANNED texture -- its runner, its
  principal and the side between them, `SpanTexture.runner_above` -- the one read of the render and of the
  register plan's post-texture steps; nvoice_parts.md S03, K5; a span with none refused), a part's root-anchor
  SEAT target (`seat_target`: the Form's target for the part, from `data/seat_targets/`, plus the principal lift
  when the part sits above its runner; an inner part is refused; nvoice_parts.md §3.3, K4), the figure's per-bar
  register target (`fig_register_target`: the planner's stamped trajectory, a span with none refused), and the one
  carrier comparison (`carrier_changes`, over the two spans' lead parts) that the spun hand-over bars
  (`handover_bars`) and the register events' entry seam (`planner.register_events`) both read. The readers that
  run before the texture is planned (the hand-over bars, the figure register trajectory, the cell seats) read the
  span's `lead_part` directly. The rank role binding it once held (`SpanRoles`, `span_roles`, `texture_roles`;
  finding #0072) is retired at the parts core's K5 (nvoice_parts.md S10.6 item 57).
- `chord_ladder_pos.py` — the chord-tone ladder in diatonic-position space (D4).
- `melody_skeleton.py` — the melody core's register context and tonal-plane goal skeleton.
