# composition_model

The **Form axis** — one class per way of building a whole piece. A composition model is the
grammar that decides a piece's shape; adding a Form means a subclass here, a registry entry in
`__init__.py` (the `MODELS` dict, keyed by each strategy's `.name`) and a genre YAML, never a
branch in the pipeline.

- `base.py` — the strategy interface every model implements.

**The registered models** (the closed Form set; keys in `MODELS` must match each strategy's
`.name` and the `form:` a genre YAML may declare)

- `imitative.py` — `ImitativeModel`: subject stated, answered, developed. Serves invention,
  duetto and sinfonia.
- `imitative_reservation.py` — the imitative journey's RESERVATION (`journey_bounds`): what each
  key area must hold, exactly what the development draw's fit check demands of it -- a statement,
  an episode and the carried cadence's bar, the far point's area the pile its ledger owes as well
  (the O3 fix, 2026-09-23), the tonic return its statement, link, peroration and preparation.
- `imitative_sounding.py` — what the imitative entries sound before spelling (the exposition and each
  later entry, through the renderers' own raw steps), handed to the harmonic planner (#0462).
- `woven.py` — `is_woven`: whether a piece is realised by the weave (the sinfonia) rather than the block
  realizer; the driver routes the body on it and the imitative model plans the grid on it.
- `periodic.py` — `PeriodicModel`: the dances, binary form over a metric gait (minuet, bourree,
  hornpipe, sarabande). Its realizer machinery lives in `src/gait/`.
- `canon_model.py` — `CanonModel`: the strict canon, the ONE Form whose second voice is not
  composed but DERIVED from the first at a fixed distance and interval (finding #0136). It
  subclasses the imitative model for its MATERIAL (the generated subject) and replaces its
  TREATMENT; the derivation, its feasibility gate and its falsifiable invariant live in the
  `canon/` package.
- `canon_engine_model.py` — `CanonEngineModel`: the general canon engine (canon_engine.md), a
  sibling of `canon` that composes one generator by a cell search and mints its images; its
  harmonic grid is inferred from the solved notes. Serves `canon_engine` and the `canon_fifth`,
  `canon_third` and `canon_contrary` presets with their `_accompanied` variants.
- `device_schedule_model.py` — `DeviceScheduleModel`: the device-schedule Form (the prelude),
  executed by the three-ISA VM. It owns the pipeline SEAMS and delegates the rest to its
  sibling `device_schedule_*.py` modules — `device_schedule_geometry.py` the walk / tiling /
  key-journey re-derivation every seam shares, `device_schedule_texture.py` the
  harmonic-necessity texture choice, `device_schedule_seat.py` its seatable spun-cell
  selection, `device_schedule_stamps.py` the ordered hand-over / register / relief / peer stamps
  over the final span set, `device_schedule_solo.py` the per-piece solo register draw,
  `device_schedule_vm_route.py` the routing seam into the recipe-driven realizer (the VM plan
  both spun-path Forms render through), `device_schedule_tree.py` the run's single indented
  `.trace` explanation, and the `cells / climax / currency / gather / gather_harmony / spine`
  seams. The span-render loop is shared with `prelude_arch` and lives in
  `realizer/span_render_loop.py`. The VM engine itself
  lives in `src/device_schedule/`.
- `prelude_arch.py` — `PreludeArchModel`: the WTC 846 phase-bank grammar (HEAD → SPIN,
  carrier-swapped descending fifths with tonic withheld → GATHER, dominant pedal → PEDAL,
  tonic pedal → terminal cadence). Renders through the VM (the shared span-render loop); draws
  an arpeggio-contour cell.
- `solo_line.py` — `SoloLineModel`: the solo line (`docs/Tier3_Design/cello_prelude.md` S8), the one
  Form whose piece has no second voice at all — ONE line carrying its own harmony, a chord per bar
  over a planned bass. **The Form dispatches; a LINE ENGINE plans.** The hooks that decide a piece
  (metre and key itinerary at resolve time, length, spine, spans) are forwarded to the engine the
  genre names with `line_engine:` (`solo_line_engines.py`: the `ENGINES` registry, A001; an unknown or
  missing name refuses with the legal set, L021); the Form keeps only its inert subject hooks and the
  render, which emits the planned line. Two engines are registered: `passage` (described after the walk
  chain below) and `weave` (`solo_line_weave_engine.py`, the cello's, holding the Form's former hooks
  verbatim), which what follows describes. Its data is
  the corpus SLICE the genre names with `plan_models:` (`solo_line_slice.py`: the slice's models under
  `data/models/<slice>/`, its promoted grammar under `data/grammars/<slice>/`, never a slice named in
  code), except the walk's own grammar, which is the slice the genre names with `walk_grammar:`. **Its
  plan is the RULES', not a model piece's** (R10 retired ruling R4's one-model draw;
  `docs/Tier3_Design/cello_prelude_rules_layer.md` S12.1): `solo_line_synth.py` synthesises the metre
  and the key itinerary from the promoted form rules (`solo_line_form_rules.py`),
  `solo_line_rules_draw.py` draws a FORM ARCHETYPE (`solo_line_archetype_grammar.py`) and realises its
  phases -- the length is their sum -- and is the one construction of the plan (`composed_plan`), and
  `solo_line_rules_plan.py` assembles the key regions, pedals, apex, close and harmonic devices
  (`solo_line_devices.py`) into a `ModelPlan`. Only the SURFACE tables (`bass`, `top`, `clock`,
  `figure`, `weave`, the final chord's intervals, `block_tile_end`) are still read from a model file:
  the ONE in the piece's own metre, chosen, not drawn (`solo_line_rules_draw._surface`), each part read
  by `solo_line_plan_parts.py`. `solo_line_plan.py` lists the model files and builds the grid the walk
  carries (`walk_grid`); its `drawn_model` / `model_plan`, the R4 draw, are called only by tests.
  `solo_line_trace.py` states the plan and the bass in the trace; `solo_line_walk.py` draws the
  harmonic walk -- Bach's free grammar
  (`solo_line_walk_grammar.py`) conditioned on the plan's anchors (`solo_line_walk_anchors.py`) and
  bar-line rules (`solo_line_walk_rules.py`), by exact conditioned sampling -- `solo_line_quality.py`
  makes some of its falling-fifth chords applied dominants. The walk chain reads its plan as a
  `WalkPlan` (`common/domain_walk_plan.py`, exactly the fields it reads; `ModelPlan` satisfies it) and
  takes a line engine's own conditioning beside the anchors: `admits` (the roots a bar's surface can
  stand on; `admitted_roots` hands a placement search an empty bar without refusing, `admitted` refuses
  it), `guarded` (no second consecutive hold into a guarded bar) and `plain` (never an applied
  dominant, no coin drawn). The weave passes none of the three, so its walk is the anchors' alone.
  The PASSAGE engine (`solo_line_passage_engine.py`, `line_engine: passage`,
  `docs/Tier3_Design/violin_prelude.md` §11; its frame built at V1 step 4, its surface and its registration
  at step 5; named since step 6 by `data/genres/violin_prelude.yaml`, which plans from the
  `violin_prelude` grammar slice and walks, PROVISIONALLY, on the shared `bowed_prelude` walk grammar) is the
  second planner behind the walk. Its FRAME:
  `solo_line_frame.py` draws a key-free `FrameDraw` from its slice's AUTHORED rules (`solo_line_frame_rules.py`,
  every record held to witnesses from two pieces or a door tagged with its ruling by
  `solo_line_frame_records.py`; the coordinate and voicing records -- `dominant`, `other`, `spacing`,
  `departure_bass` -- mandatory per slice, and the figures, heads, summit run and head pool per metre,
  `docs/Tier3_Design/cello_prelude_passage.md` §5.4) and places it in a key on an instrument -- `solo_line_frame_view.py` lays out the arch, regions and pedals (and
  the resolver labels of its key itinerary), `solo_line_frame_keys.py` the coordinates and the pin-passage
  search over `solo_line_frame_pins.py`'s candidates, and `solo_line_frame_walk.py` the `admits`, `guarded`
  and `plain` it conditions the walk with. `solo_line_frame_trace.py` states the draw, the placement and the
  surface's re-fits. Its SURFACE: `solo_line_passage.py` writes every bar by what covers it -- a passage's
  figure (`solo_line_passage_figure.py`, an explicit per-beat cycle of ranks laid by accumulation) over its
  ranks re-fitted to the bar's chord (`solo_line_passage_ranks.py`), or a gesture, the opening, the summit or
  the last bar (`solo_line_passage_gesture.py`) -- writes the line over the grid as natural pitches, and closes
  it with the Q4 opening class and the literal-repeat BACKSTOP; `solo_line_passage_rules.py` loads the
  surface's rules. The emission is the Form's own render, unchanged.
  Then `solo_line_bass.py` draws one bass anchor
  per bar on that grid by the same kind of sampling (the architecture's fixed anchors in
  `solo_line_bass_rules.py`, the family's and the model's weights in `solo_line_bass_grammar.py`), and
  `solo_line_weave.py` draws the SURFACE that stands on those anchors (S4e, S21) -- the two strands
  are PLACED at their own slots of each figure window and the harmony fills what is left. A piece
  draws ONE principal figure and HOLDS it over stretches (`solo_line_weave_figure.py` with its
  `solo_line_weave_seats.py` companion, #0513); every window not holding it is dealt out by
  `solo_line_weave_deal.py`, whose "no slot sounds what the slot before it sounded" legality is
  #0491's generator half. The window's facts are in `solo_line_windows.py` and its clock in
  `solo_line_clock.py`. The weighted draw the layers share is `solo_line_draw.py`. The surface is
  planned, carried on `FormalPlan.line`, and the render only emits it.
  **SUPERSEDED, and it composes nothing:** `solo_line_line.py` (one CELL per notated beat off the
  family's cell vocabulary, S8.14-S8.15), with `solo_line_move.py`, `solo_line_seam.py`, the backward
  pass in `solo_line_cell_chain.py`, and `solo_line_cell_pick.py` / `solo_line_cell_realise.py`.
  S21 re-pointed the Form at the weave; `draw_line`'s only caller in the repository is
  `tests/solo_line_line_test.py`, and restoring it is build item S5 of
  `docs/Tier3_Design/cello_prelude_rules_layer.md` (#0492).
  **NO promoted cell-grammar file is read when a piece composes** (#0492, measured 2026-09-22):
  `load_cell_grammar` and `load_seams` have no caller outside that test file, so `line_cells.yaml`,
  `line_moves.yaml`, `line_habits.yaml` and `line_realise.yaml` are unread by the Form.
  `solo_line_cell_grammar.py` and its readers `solo_line_cell_counts.py` / `solo_line_cell_tables.py`
  / `solo_line_cell_weights.py` stay in the live import graph only through
  `solo_line_cell_offer.positions` -- pure window geometry the weave reads -- and the `CellGrammar`
  type its neighbours in that file are annotated against. `solo_line_new_shape.py` and
  `solo_line_reach.py` were named here and do not exist.

(The ritornello Form, `RitornelloModel`, was cut entire at 76c3e711; `__init__.py` records it and
the Forms deleted before it.)

Not a model:

- `device_schedule_metre_palette.py` — a device_schedule seam (split from
  `device_schedule_cells` under M008), sitting with its `device_schedule_*` dependencies:
  it reports the metres a schedule_type's mined cell pool attests, consumed by
  `brief/brief_resolver_metre.py`. Named for the machinery it belongs to, not the
  Form-class role.
- `device_schedule_cell_metre.py` — the METRE GATE (#0507, operator ruling 2026-09-21: a repeat
  must fit the beats). Whether a cell mined in one metre may be drawn in another: the statement
  must divide the composing bar, its period must be commensurate with the destination's beat, and
  the two metres' beats must be commensurate with each other. It carries `SourcedCell`, the pool
  row (mined metre + cell) that the loader, the palette, the currency ranking and the shape ranking
  all name. A leaf: it depends on `theory.metre` and nothing in `composition_model`, so the draw,
  the palette and the two rankings can each read the gate without reading one another (L002).

## Outputs

A `FormalPlan` for the piece and, through its renderers, the composed notes. Model choice is
the `composition_model` field of a genre; all randomness lives in planning, so the executor
stays deterministic.
