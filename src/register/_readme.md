# register/ — register geometry shared by the planner and the realizer

Pure seat and frame arithmetic: nothing here makes notes, and nothing here imports `realizer/` —
so the planner reads the same rules the renderer seats by (A007), never a restatement.

- `skeleton.py` — the per-bar base-position skeleton: a key's `pos -> midi` mapper
  (`key_pos_midi`, over the one key -> scale selection; its mirror `key_midi_pos` served the N-voice
  companion thread alone and was deleted with it at the parts core's M1), a chord root's degree in the frame
  (`root_degree_in_frame`), the octaves that seat it (`octave_seats`) and the throwing /
  non-throwing voice seats (`voice_base_pos`, `voice_base_fits`).
- `seat_window.py` — how much compass a tiled cell needs (`cell_reach`) and the born-in-compass
  budget the spun figure seat reserves (`fig_seat_window`).
- `support_seat.py` — where a spun chord window's two lines SIT (#0264): `figure_seat` (the runner's
  trajectory seat over the window's chord, which fill 1 of the line plan seats the figure by),
  `planned_runner_root` (the ONE read of the runner's PLANNED seat root, shift included, off the line plan's
  door -- A1, the support seat and the later-window lane all read it; figure_memory.md S3.4),
  `planned_support_seat` (the support among the octaves that clear that planned root, on its lane),
  `planned_support_seat_at` (the same aimed at a given support target -- the planner's derived later window,
  S1.0 C12), `support_target` (the window's planned walk seat off the lane door, C14) and `support_octave`.
  Fill 2 (`planner.spun_lines`) seats every principal window through them; the draw-time prediction is
  `realizer/spun_seat.cell_seats_spans` (the unshifted seat; shift 0 is always admitted). Moved out of the
  realizer at S1.0 C10; the pair seats' figure half was deleted at the parts core's M1.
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
