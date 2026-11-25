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
  realizer -- an imitative piece whose pair carries a three-line complex (`GeneratedSubjectPair.line_count ==
  WEAVE_LINE_COUNT`, the parts core's K10; no longer the brief's voice count); the driver routes the body on it
  and the imitative model plans the grid on it.
- `sectional_itinerary.py` — draws contrasting textures and minor-key routes from a named grammar. A diminished-seventh hinge reinterprets the same pitches over the incoming dominant. The sectional emitter plays the resulting lines and grips.
- `ground_variation.py` — freezes a repeating bass, plans successive manual textures above it, and reuses the chordal emitter and terminal cadence. The checker receives the same ground contract.
- `ground_line_rules.py` — `load_ground_line_rules`: loads a ground-line rule slice (a solo line implying a harmonic ground; `data/grammars/chaconne/`), holds each file to the record discipline of `solo_line_frame_records.py`, and refuses a slice whose form, ground, texture and figure files disagree, or a rate whose notes would last an illegal duration (`docs/Tier3_Design/chaconne/_readme.md` §8); `rate_cycle` reads a rate's onsets.
- The `ground_line` LINE ENGINE behind the `solo_line` Form (`docs/Tier3_Design/chaconne/_readme.md` §8.1, §8.9), plan then execute: `ground_line_engine.py` (the five hooks, the plausibility check, the natural pitches and grips handed to the render); `ground_line_plan.py` (every statement's ground drawn and windows laid); `ground_line_harmony.py` (the chord over each window, derived from the bass by the slice's rules); `ground_line_grid.py` (the harmonic grid, one slot per window); `ground_line_write.py` (the executor, onset by onset, the reprise a moved copy); `ground_line_textures.py` (the pitch each texture gives an onset); `ground_line_moves.py` (contour moves on the window's chord and scale).
- `phrase_exchange.py` — `PhraseExchangeModel`: the phrase exchange, the `intrada` genre
  (`docs/Tier3_Design/intrada/_readme.md`). Plan, check, execute: `phrase_exchange_rules.py` loads the slice the genre
  names (`phrase_exchange_parse.py` its records, `phrase_exchange_records.py` their types); `phrase_exchange_plan.py`
  draws the strains, the call and every phrase, `phrase_exchange_departures.py` places the seed's departures and
  `phrase_exchange_draw.py` assembles the plan and its plausibility check; `phrase_exchange_grid.py` lays one window
  and grid slot per half bar (the Picardy final where the slice rules it); `phrase_exchange_spans.py` writes the
  windows left to right into `phrase_exchange_score.py`'s running score, through `phrase_exchange_window.py` (the
  foundation's bass and the carrier), `phrase_exchange_carrier.py` (a cell fitted to its chord), `phrase_exchange_others.py`
  and `phrase_exchange_voicing.py` (the other parts' chord tones, every checker warning a price), on
  `phrase_exchange_pitch.py`'s arithmetic; `phrase_exchange_trace.py` writes the plan and its departures to the trace.
  Each phrase is emitted as a `ChordalPlan` through the sectional Form's `realize_chordal`.
- `periodic.py` — `PeriodicModel`: the dances, binary form over a metric gait (minuet, bourree,
  hornpipe, sarabande). Its realizer machinery lives in `src/gait/`.
- `periodic_heads.py` — the periodic Form's several heads (scarlatti_phrase_design.md S11): one subject per head owner
  from the subject source (D020), within the experts' bounds, and each span's head on its own `GaitVariant`.
- `canon_model.py` — `CanonModel`: the strict canon, the ONE Form whose second voice is not
  composed but DERIVED from the first at a fixed distance and interval (finding #0136). It
  subclasses the imitative model for its MATERIAL (the generated subject) and replaces its
  TREATMENT; the derivation, its feasibility gate and its falsifiable invariant live in the
  `canon/` package.
- `cantus_variation.py` — `CantusVariationModel`: the cantus variation, the `partite` genre (docs/Tier3_Design/partite_genre.md S11). A GIVEN tune (an imported subject, pinned by the brief) stated whole once per variation in one key; each variation its own setting -- the tune's side, a walking line (quavers, or the answering rhythm, syncopated or struck), the tune ornamented -- over its own harmonisation, planned beat by beat. `cantus_variation_rows.py` the ladder and each variation's harmonisation (the tune's own, `subject_dcp_import.admitting_skeletons(tune_raises=True)`); `cantus_beat_grid.py` the beat-rate grid (every beat's chord holds the tune's note; a bass-led variation ending on the dominant half-closes, S12.2); `cantus_variation_render.py` the tune's seat and the walks (`accompany.accompany_line.solve_line`, falling through each phrase); `cantus_answer_rhythm.py` the answering rhythm; `cantus_ties.py` the prepared ties; `cantus_joint.py` the joint between variations (no octave across it, S12.8); `cantus_ornament.py` the ornamented tune with Bach's coloratura run.
- `canon_engine_model.py` — `CanonEngineModel`: the general canon engine (canon_engine.md), a
  sibling of `canon` that composes one generator by a cell search and mints its images; its
  harmonic grid is inferred from the solved notes. It implements the two accompanied variants defined in `data/genres/canon.yaml`.
- `device_schedule_model.py` — `DeviceScheduleModel`: the device-schedule Form (the prelude),
  executed by the three-ISA VM. It owns the pipeline SEAMS and delegates the rest to its
  sibling `device_schedule_*.py` modules — `device_schedule_geometry.py` the walk / tiling /
  key-journey re-derivation every seam shares, `device_schedule_texture.py` the
  harmonic-necessity texture choice, `device_schedule_seat.py` its seatable spun-cell
  selection, `device_schedule_stamps.py` the ordered hand-over / register / relief / peer / texture stamps over
  the final span set, then the phrase breaths (stage BR, `planner.phrase_breath_plan`: placed and traced, the breath
  plan returned beside the spans for `PlanSpans.breath_plan`), and last of all fill 1 of the line plan
  (`planner.spun_runner_plan`: the runner's every spun window, figure_memory.md S3.5; it plans a voice-led texture's figure entry inside it,
  `planner.spun_runner_entry`, `praeludium_figure_entry.md`, so the entry stamp `device_schedule_entry.py` was
  deleted at the parts core's M1),
  after which `build_spans` stamps the reported echo marks (`planner.echo_stamp`), `device_schedule_solo.py` the per-piece solo register draw,
  `device_schedule_vm_route.py` the routing seam into the recipe-driven realizer (the VM plan
  both spun-path Forms render through), `device_schedule_tree.py` the run's single indented
  `.trace` explanation, and the `cells / climax / currency / gather / gather_harmony / spine`
  seams. `device_schedule_sounding_roots.py` is build_spans' prefix -- the break-plan tiling, the
  roots later passes fix, then the body walk against them -- and `device_schedule_sounding_guard.py`
  asserts after the gather that the grid sounds what the walk planned (#0527). The span-render
  loop is shared with `prelude_arch` and lives in `realizer/span_render_loop.py`. The VM engine
  itself lives in `src/device_schedule/`.
- `prelude_arch.py` — `PreludeArchModel`: the WTC 846 phase-bank grammar (HEAD → SPIN,
  carrier-swapped descending fifths with tonic withheld → GATHER, dominant pedal → PEDAL,
  tonic pedal → terminal cadence). Renders through the VM (the shared span-render loop); draws
  an arpeggio-contour cell. After its texture plan, `build_spans` plans its phrase breaths -- none: the arch is one
  arc (stage BR.1b; its empty plan traced as a flat `L2br` line) -- then runs fill 1 of the line plan (the runner's
  rotation, its `figure_entry`, figure_memory.md S3.5) and the echo stamp, and only then traces the turns, so the turn lines
  print their marks.
- `sectional.py` — `SectionalModel`: the sectional Form (`docs/Tier3_Design/toccata.md` S5 B, S6d), one plan
  owning a chain of contrasting sections, each rendered by its own span realizer and spelled once per span; the
  base spine appends the engine's close. At T1 the chain is the capriccio's free opening: a SWEEP (the free line,
  `realizer.realize_sweep`) landing by a semitone into a running line over a STRUCK SUPPORT
  (`realizer.realize_support`). `sectional_plan.py` plans it: the seeded draws (`planner.opening_draw`, the
  witness rows of the genre's `plan_models:` slice), the sections' lengths (the body is their sum), the roots (the phrased walk
  over one virtual bar per held sweep harmony, with `device_schedule_sounding_roots.tail_roots`), the grid (the
  sweep bars `walked`, each held group re-stated), the support plan (`planner.support_plan`) and the landing target;
  `sectional_close.py` seats the close (`seat_close`, re-stating the cadences through `PlanSpans.cadences`).
- `solo_line.py` — `SoloLineModel`: the solo line, the one Form whose piece has no second voice at all —
  ONE line carrying its own harmony, a chord per bar. **The Form dispatches; a LINE ENGINE plans.** The hooks
  that decide a piece (metre and key itinerary at resolve time, length, spine, spans) are forwarded to the
  engine the genre names with `line_engine:` (`solo_line_engines.py`: the `ENGINES` registry, A001; an unknown
  or missing name refuses with the legal set, L021); the Form keeps only its inert subject hooks and the
  render, which emits the planned line. One engine is registered, `passage`, and both preludes take it: the
  violin since V1 (`docs/Tier3_Design/violin_prelude.md` §11), the cello since C1
  (`docs/Tier3_Design/cello_prelude_passage.md`). The cello's first engine, the weave — the rules layer's drawn
  form, the model files, the S4d cell path and the woven surface, 42 modules — was deleted when the cello
  moved (§5.5). Its data is the SLICE the genre names with `plan_models:` (`solo_line_slice.py`: the slice's
  rule files under `data/grammars/<slice>/`, never a slice named in code), except the walk's own grammar,
  the slice the genre names with `walk_grammar:` (both preludes walk the shared `bowed_prelude`).
  The WALK CHAIN (`docs/Tier3_Design/cello_prelude.md` S8.11–S8.12, the design record of the walk both
  preludes run): `solo_line_walk.py` draws the harmonic walk — Bach's free grammar
  (`solo_line_walk_grammar.py`) conditioned on the plan's anchors (`solo_line_walk_anchors.py`) and
  bar-line rules (`solo_line_walk_rules.py`: a static pedal's holds, the run cap, the guard), by exact
  conditioned sampling — and `solo_line_quality.py` makes some of its falling-fifth chords applied
  dominants; `solo_line_walk_grid.py` builds the grid the walk carries (`walk_grid`) from its spans
  (`plan_spans`, stated by `solo_line_frame_trace.spans_line`) and `solo_line_draw.py` is the weighted
  draw. The chain reads its plan as a `WalkPlan` (`common/domain_walk_plan.py`, exactly the ten fields it reads; the frame's `FrameWalkView` satisfies it)
  and takes a line engine's own conditioning beside the anchors: `admits` (the roots a bar's surface can
  stand on; `admitted_roots` hands a placement search an empty bar without refusing, `admitted` refuses
  it), `guarded` (no second consecutive hold into a guarded bar), `unheld` (guarded bar -> the roots no hold may
  enter it on at all) and `plain` (never an applied dominant, no coin drawn).
  The PASSAGE engine (`solo_line_passage_engine.py`, `line_engine: passage`,
  `docs/Tier3_Design/violin_prelude.md` §11; its frame built at V1 step 4, its surface and its registration
  at step 5; named by both prelude genres, each planning from its own grammar slice, `violin_prelude` and
  `cello_prelude`, and walking on the shared `bowed_prelude`) is the planner behind the walk. Its FRAME:
  `solo_line_frame.py` draws a key-free `FrameDraw` -- its metre, timing and head, then, APPENDED, the middle
  (which optional sections sound; one empty option where the slice states no middle pool), the pooled section
  LENGTHS and each passage section's FIGURE, generated by `solo_line_figure_pool.py` from the slice's
  `figure_rules` and screened by the checker's own literal-repeat gate (both `violin_prelude.md` §13.10; a
  slice stating neither draws none) -- from its slice's
  AUTHORED rules (`solo_line_frame_rules.py`,
  every record held to witnesses from two pieces or a door tagged with its ruling by
  `solo_line_frame_records.py`; the coordinate and voicing records -- `dominant`, `other`, `fall` (a fall
  bar's voicing, `solo_line_frame_walk.fall_voicings`: `complete`, or `six_five`, the V6/5 where a free bass enters
  on its dominant's third), `spacing`, `departure_bass`, and `pedal_holds` (one walk-hold rule per pedal: `once`,
  `never`, `never_on_root`) -- mandatory per slice, and the figures, heads, summit run and head pool per metre,
  `docs/Tier3_Design/cello_prelude_passage.md` §5.4) and places it in a key on an instrument -- `solo_line_frame_view.py` lays out the arch, the key regions (each a
  `keys` record a section `opens`, by name) and pedals (and the resolver labels of its key itinerary),
  `solo_line_frame_keys.py` the coordinates, the degrees the sections fix (each `anchor` on its first bar, each
  `lands` on its last), the pin-passage search over `solo_line_frame_pins.py`'s candidates and the walk's guards
  (`walk_guards`: `guarded`, and the `unheld` roots each pedal's `pedal_holds` rule refuses; the one definition the
  search and the placed plan read), and `solo_line_frame_walk.py` the `admits`, `guarded` and `plain` it conditions
  the walk with. `solo_line_frame_trace.py` states the draw, the placement, the walk's
  spans and the surface's re-fits. Its SURFACE: `solo_line_passage.py` writes every bar by what covers it -- a passage's
  figure (`solo_line_passage_figure.py`, an explicit per-beat cycle of ranks laid by accumulation) over its
  ranks re-fitted to the bar's chord (`solo_line_passage_ranks.py`: a fall's re-fit is one of `FALL_REFITS`,
  `least_motion` or `least_motion_fresh_entry`, whose passage's first bar enters on strands no earlier fall bar
  sounded; the rank state carries the strands the piece sounded where the re-fit remembers them), or a gesture, the opening, the summit or
  the last bar (`solo_line_passage_gesture.py`) -- writes the line over the grid as natural pitches
  (`solo_line_pitch.py` reads each pitch's degree), and closes it with the Q4 opening class and the
  literal-repeat BACKSTOP; `solo_line_passage_rules.py` loads the surface's rules. The surface is planned,
  carried on `FormalPlan.line`, and the render only emits it.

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

The sectional Form's plan, beside `sectional.py`, `sectional_plan.py` and `sectional_close.py`
(docs/Tier3_Design/toccata.md S6d.2, S6h.3):

- `sectional_arioso.py` — The ARIOSO body's plan pieces (docs/Tier3_Design/toccata/toccata_implement.md S4f): the
  sectional Form's `arioso` idiom is the chordal body (`composition_model.sectional_chordal`) with these two parts its
  own.
- `sectional_body.py` — The sectional plan's ADAGIO BODY layout (docs/Tier3_Design/toccata.md S6h.3): the key areas
  the drawn `adagio_body` row tours after the opening, their bars, whether the top runs into the close, and the key
  journey they make.
- `sectional_chordal.py` — The Adagio BODY's plans (docs/Tier3_Design/toccata.md S6h.3, S6i.3): its chordal plan, and
  the approach after it.
- `sectional_inner.py` — The sectional plan's INNER PARTS (docs/Tier3_Design/toccata.md S6e.4): the support plan given
  its inner parts, planned and executed over the span's grid around the formation's drawn homes
  (`planner.support_inner_plan`, `planner.support_inner_search`).
- `sectional_layout.py` — The SECTIONAL Form's LAYOUT (docs/Tier3_Design/toccata.md S6d.2, S6h.3): the piece's draws
  and the sections they make, one pure function of the brief (A005), read alike by `SectionalModel.body_bars`, its
  `plan_spine` (the key journey) and `build_spans` (the ...
- `sectional_sections.py` — The SECTIONAL Form's section PLANS (docs/Tier3_Design/toccata.md S6d.2 items 5-6, S6h.3),
  stamped on their spans.

## Outputs

A `FormalPlan` for the piece and, through its renderers, the composed notes. Model choice is
the `composition_model` field of a genre; all randomness lives in planning, so the executor
stays deterministic.
