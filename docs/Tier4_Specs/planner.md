# Spec: formal_planner.py

**Responsibility:** Top-level Specification layer orchestrator. Takes
the resolved brief and the generated subject pair and produces a
complete, validated FormalPlan.

**File:** `src/planner/formal_planner.py` (named per M006; the draft's
`planner.py` was too generic). The plan invariants live in
`src/planner/plan_invariants.py` (re-exported from `formal_planner`).

---

## Function: `plan`

```python
def plan(
    brief: ResolvedBrief,
    pair: GeneratedSubjectPair | None,
    scoring: Scoring,
    tension_curve: str,
    tracer: Tracer = NULL_TRACER,
    model: CompositionModel | None = None,
) -> FormalPlan
```

`tension_curve` is the resolved curve NAME (brief field if present,
else the affect's `default_tension_curve`; resolution happens in the
driver -- v1_plan ruling 4). `pair` is `None` for a Form that draws no
subject. `model` is the composition_model instance the driver composes
with; `None` looks it up in the registry by `brief.composition_model`
(the two must name the same model). `tracer` is the injected diagnostic
sink (see tracer.md).

`plan()` builds the model-agnostic spine and hands the spans to the
Form's composition_model (registry dispatch, law A001;
`composition_model/_readme.md`):

1. **Body length** -- `_resolve_body_length(brief, pair, genre, model, scoring)`.
   Exactly one of two routes (S4.2a): a model that overrides `body_bars`
   derives its own length from its spans; a model enumerated in
   `_LENGTH_DEBT_MODELS` (`imitative`, `periodic`, `prelude_arch`) draws
   it (`_draw_body_length`) from the mined genre distribution, else the
   genre file's authored `body_bars_range:`, else `GENRE_BARS_RANGE`,
   else the Form default (see Bar counts), or from `duration_seconds`
   when the brief asks for a duration. A005: RNG in the planner,
   determinism in the executor -- same seed, same form. The draw is then
   floored by the model's own `minimum_body_bars(brief, pair)` (the
   imitative reservation: exposition, an area per key arrival, the
   tonic return, the far point's pile) and asserted against
   `model.body_floor(brief)`. `--bars` is a request carried on the
   brief, not a pin. The journey ROUTE itself is a seed choice in the
   brief resolver (full genre pool or a one-shorter order-preserving
   subset) drawn only from routes that keep the HOME MODE dominant --
   opposite-mode (major<->minor) excursions are a strict minority,
   capped at Bach's measured ceiling (operator ruling 2026-08-21;
   `planner.journey_mode_balance`, canonical.db 15 inventions:
   non-home-mode bar fraction max 0.44, median 0.238). A route that
   strands the home mode in the minority is refused at the draw, never
   repaired; if the genre pool offers none, the draw throws.
2. **Scoring check** -- raises `ValueError` if
   `len(scoring.assignments) != brief.voice_count`.
3. **Arc** -- `arc = arc_planner.plan_arc(total_bars=bars, curve_name=tension_curve, scoring=scoring)`,
   planned over the body.
4. **Spine** -- `key_journey, cadences = model.plan_spine(brief, pair, body_bars=bars, jitter_rng, arc, scoring, metre, templates_path, inversion_interval=brief.inversion_distances[0], cadence_rng, tracer)`.
   The default spine (`CompositionModel.plan_spine`, used by imitative,
   canon_engine, prelude_arch) is
   `key_planner.allocate_key_bars(keys=brief.subject_key_path, total_bars=body_bars, jitter_rng=jitter_rng, shape=journey_shape_for(brief.device_grammar), **model.journey_bounds(brief=brief, pair=pair))`
   followed by `cadence_planner.plan_cadences(...)` (below). The jitter
   is unconditional: every arrival after the first shifts by a draw in
   [-2, +2], re-clamped by the bounds the MODEL states (`JourneyBounds`:
   `min_area_bars`, `last_area_min_bars`, `first_arrival_min_bar`,
   `area_extra_bars`, `any_area_extra_bars`, `rigid_gap_bars`,
   `rigid_run_gaps`; key_planner.md). The imitative model's
   `journey_bounds` sets them from the subject's own length -- a subject
   plus the shortest renderable episode per area (fingerprints W1 S4.7,
   `d757106fb`), plus the carried interior cadence's bars since
   `d57a6b338` (#0490) -- and from the PAIR: the far point's area also
   holds the pile its exhibition ledger owes there (the O3 fix,
   2026-09-23; `composition_model/imitative_reservation.py`). The
   periodic, canon and device_schedule models override `plan_spine`.
   `assert_final_span_agrees` then checks that the final spans what
   `model.final_cadence_request` draws (#0346), and
   `model.align_journey(...)` may re-place arrivals (every model
   currently returns the journey unchanged).
5. **Close** -- `total_bars = piece_total_bars(body_bars=bars, cadences=cadences)`;
   the arc is padded over the appended close (`pad_arc_to`). Traced as
   `L1 SeedForm: bars=<body> close=<n> journey=<keys> jitter=on`.
6. **Register frame** -- drawn (`register_frame_draw.draw_frame`) only when
   the genre declares `register_slice:`.
7. **Spans** -- `spans = model.build_spans(brief, pair, scoring, arc, cadences, key_journey, total_bars, content_rng, tracer, register_frame)`.
   Each model builds its own spans, runs its own invariant subset and
   builds the harmonic grid. The imitative model
   (`composition_model/imitative.py`) runs, in order:
   `development_placer.plan_development` (W1) and the exhibition
   `ledger` (W2); `entry_planner.plan_entries(key_journey, cadences, arc, pair, voice_count, total_bars, scoring, development, ledger, lead_strategy, lead_rng, schedule, answer_voices, answer_runs, woven, recap_bar)`
   returning `(entries, ledger)`;
   `episode_planner.plan_episodes(entries, cadences, key_journey, pair, voice_count, total_bars, arc, scoring, scope, development, recap_bar, ledger, schedule)`
   (one gap is one block of the development's walk);
   `plan_invariants.validate_plan_invariants(entries, episodes, cadences, total_bars, voice_count, key_journey, development, ledger)`;
   then `harmonic_planner.plan_harmonic_grid(...)` -- the per-bar/half-bar
   functional grid (v1.2 Phase H; spec: harmonic_grid.md), after the
   invariants because it reads the validated bar ownership; traced as
   `L2h Harmony ...` lines. Figuration Forms validate with
   `validate_figuration_invariants`, the periodic model with
   `validate_periodic_invariants`.
8. **Finalise** -- `_finalize_plan` returns
   `FormalPlan(total_bars=total_bars, body_bars=bars, ..., coverage_validated=True)`,
   traces `L1 KeyJourney: <key>@<bar> ...` and the grid, and runs the
   S5.10 post-close gate (`assert_declared_total_matches_spans`).

Raises `ValueError` or `AssertionError` from any step that fails validation.

**As built (unified close, Stage 3, 2026-09-01 -- `docs/Tier3_Design/unified_close.md`).** `bars` is
the BODY. `plan_cadences(body_bars=bars, ...)` plans the interior cadences inside the body
and the final AT `bars`, then the close engine (`close/close_append.py`) moves the final to resolve
at `bars + final.bars`; `total_bars = piece_total_bars(bars, cadences)` is the piece, the arc is
padded over the appended close, the spans and the grid run over `total_bars` (their cadence-bar
reservations fall past the body, so the body fills `1..bars`), and the plan is returned as
`FormalPlan(total_bars=total_bars, body_bars=bars, ...)` after the S5.10 post-close gate
(`assert_declared_total_matches_spans`). Every model's `plan_spine` takes `body_bars`; `build_spans`
keeps `total_bars` (the piece). The `L1 Plan` trace line reads `N bars (B body + C close)`.

### `cadence_planner.plan_cadences`

```python
def plan_cadences(
    key_journey: list[tuple[int, str]], arc: DramaturgicArc, body_bars: int,
    metre: tuple[int, int], scoring: Scoring, templates_path: Path,
    inversion_interval: int, cadence_rng: RngSource, final: FinalCadenceRequest,
    continuous: bool = False, carried: bool = False, tracer: Tracer = NULL_TRACER,
) -> list[CadenceSpec]
```

One cadence per key arrival within the budget (inside the body), plus the
final, planned at `body_bars` and appended past it by the close engine.

### Bar counts

Body bars (the close is appended on top). Resolution order in
`_genre_length_bounds`: the genre file's `body_bars_range:` (e.g.
`data/genres/fugue.yaml`: [30, 40]), else the tuned per-genre entry, else
the Form default. A genre may not have both a file range and a table entry.

| source | genre / Form | body bars range | minimum bars |
|---|---|---|---|
| `GENRE_BARS_RANGE` / `GENRE_MIN_BARS` | invention | 30-40 | 12 |
| | prelude | 30-40 | 12 |
| | minuet | 16 | 8 |
| `_FORM_DEFAULT_*` | imitative | 30-40 | 12 |
| | periodic | 16 | 8 |

The other Forms (device_schedule, canon, canon_engine, cantus_variation,
prelude_arch, solo_line, sectional, manual_pedal, ground_variation,
sectional_itinerary, phrase_exchange) derive their length through
`body_bars`; their `_FORM_DEFAULT_*` entries are required registry
entries, not the sizer. The three `GENRE_*` entries are enumerated M010
debt (#0285).

### `validate_plan_invariants(entries, episodes, cadences, total_bars, voice_count, key_journey=None, development=None, ledger=None) -> None`

`key_journey` + `development` add W1's caused-development set and `ledger` W2's exhibition set
(`src/planner/plan_invariants.py`, `d757106fb`); all three default to None, so a plan built without
them (a test DTO) keeps the historical checks alone.

The runtime plan invariants, and the authority: the Alloy model `formal_plan.als` they once
mirrored was archived 2026-09-15. Raises `ValueError`
naming the offending bars/sections on: coverage gaps (NoGaps),
any cross- or same-type overlap, stretto-iff-delay violations,
PAC/IAC/DC not spanning 2 bars, HC not spanning 1-2 bars, missing or
non-PAC final cadence, a voice that never leads an entry, voice
indices out of range, or fewer entries than voices. The
`coverage_validated` flag on FormalPlan is set only after the model's
invariants pass.

Siblings in the same module: `validate_cadence_invariants(cadences)`,
`validate_figuration_invariants(figurations, cadences, total_bars, ...)`
(coverage, non-overlap, last cadence PAC for the figuration Forms),
`validate_periodic_invariants(...)` and
`assert_declared_total_matches_spans(*, plan, close_bars)`.

### `Planner._validate_coverage` (removed)

> **SUPERSEDED.** Coverage and overlap, the draft `Planner._validate_coverage`'s
> job, are checked by `plan_invariants.validate_plan_invariants` (and its
> figuration and periodic siblings) through the per-bar owner map
> (`build_plan_owners`).

### `validate_pair(pair: SubjectPair) -> None`

> **SUPERSEDED (Stage F, 2026-09-03).** `subject_library` and the hand-authored `SubjectPair`
> DTO were removed; the DCP sweep now certifies pairs at source and the counterpoint solver owns
> legality (`docs/Tier3_Design/counterpoint_solver_legal_set.md`). The `subject_library.validate_pair`
> delegation described below is historical -- the structural checks no longer run through that
> module.

Step 1: call `subject_library.validate_pair(pair)`. This runs the 15
structural checks (degree bounds, duration invariants, skeleton
consonance, cs2 consistency, etc.). All structural validation is owned
by `subject_library`; it is not duplicated here (L017).

Step 2: apply all `tonal_answer_mutations` to the subject degrees and
verify that the mutated answer's strong-beat intervals against the CS
satisfy the consonance invariants stored in `pair.skeleton`. Raises
`ValueError` if any skeleton beat is dissonant after mutation. This
check requires plan context (the tonal answer mutations are applied
at render time in the planned key) and is therefore planner-specific.
The structural checks in `subject_library.validate_pair` do not cover
post-mutation state.

### Scoring check

The draft's separate `validate_scoring(scoring, voice_count)` is inline
in `plan()` (step 2): `ValueError` when the assignment count differs from
`brief.voice_count`.

---

## Tests

`tests/formal_planner_test.py` (collected as `check_*`, per `pytest.ini`)
covers the planner end to end, among them:
`check_plan_returns_validated_formal_plan`, `check_plan_exposition_shape`,
`check_plan_last_cadence_is_audible_final`,
`check_plan_appends_the_final_past_the_declared_body`,
`check_plan_stretto_iff_delay`, `check_plan_octaves_present_for_active_voices`,
`check_validate_invariants_rejects_gap`,
`check_plan_no_longer_takes_a_pinned_total`, and the length-bound checks
`check_a_form_with_no_geometry_is_rejected`,
`check_an_untuned_genre_takes_its_forms_default`,
`check_an_authored_range_wins_and_a_second_home_is_refused`. The
development and exhibition invariants are covered by
`tests/plan_invariants_development_test.py` and
`tests/plan_invariants_exhibition_test.py`; the body floor by
`tests/planner_body_floor_test.py`.

### The genre floor (historical test entry)

This entry once specified a `check_total_bars_below_the_genre_floor`; no check of that name is in
`tests/`. The genre floor's coverage is `check_plan_no_longer_takes_a_pinned_total` and the
length-bound checks above. The entry's 2026-08-06 history follows.

**Rewritten 2026-08-06 -- every noun in the previous version was wrong.** It read
"`_estimate_total_bars` (or `plan()` with a custom total_bars) raises `ValueError` when
`total_bars < GENRE_MIN_BARS[genre]`", and four things have moved under it:

* `plan()` no longer takes `total_bars` -- step 2 deleted the parameter (`planner_authority_specs.md`
  S4.3). `--bars` is a request carried on the brief, not a pin.
* The floor check **moved to the post-close gate** (S4.3 step 6). It is a statement about the length
  the piece will actually have, and that length does not exist until the close has appended.
* `GENRE_MIN_BARS[genre]` is a **bare subscript on a table read through `.get()`** with a Form
  default. The floor is `_genre_length_bounds(genre=..., form=..., authored=...)`, which answers for every genre;
  the old text describes a `KeyError` that cannot happen. Since the M010 cull the table holds three
  entries, so for most genres the subscript would simply have been wrong.
* `test_` is not the naming convention -- `pytest.ini` collects `check_`.

The close-independent floor, `assert bars >= model.body_floor(brief)` (the shared `MIN_BODY_BARS`
unless the model states its own), is a separate check and stays in the planner. The draft's
`_estimate_total_bars` and the `test_*` list that preceded this entry described functions that
no longer exist; they are replaced by the list above.
