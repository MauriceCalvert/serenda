# Spec: formal_planner.py

**Responsibility:** Top-level Specification layer orchestrator. Takes
the resolved brief and the generated subject pair and produces a
complete, validated FormalPlan.

**File:** `src/planner/formal_planner.py` (named per M006; the draft's
`planner.py` was too generic)

---

## Function: `plan`

### `plan(brief: ResolvedBrief, pair: GeneratedSubjectPair, scoring: Scoring, tension_curve: str, total_bars: int | None = None) -> FormalPlan`

`tension_curve` is the resolved curve NAME (brief field if present,
else the affect's `default_tension_curve`; resolution happens in the
driver — v1_plan ruling 4).

Calls sub-planners in this fixed order:

1. Validate scoring size against `brief.voice_count` and `total_bars`
   against the genre minimum. When `total_bars` is None (the normal
   path), the SEED FORM draws it from `GENRE_BARS_RANGE` (v1.3 item
   1, OD-1 tier 1; invention 30-40) and arms the arrival jitter; an
   explicit total_bars (brief/CLI) pins the geometry. A005: RNG in
   the planner, determinism in the executor — same seed, same form.
   Tier-2 knobs (entry voice order, exordium variant) are wired
   behind `SEED_FORM_VARIES_*` constants, frozen False. Traced as
   `L1 SeedForm: ...`; the journey ROUTE itself is a seed choice in
   the brief resolver (full genre pool or a one-shorter
   order-preserving subset) drawn only from routes that keep the HOME
   MODE dominant — opposite-mode (major<->minor) excursions are a
   strict minority, capped at Bach's measured ceiling (operator ruling
   2026-08-21; `planner.journey_mode_balance`, canonical.db 15
   inventions: non-home-mode bar fraction max 0.44, median 0.238). A
   route that strands the home mode in the minority is refused at the
   draw, never repaired; if the genre pool offers none, the draw throws.
2. `key_journey = key_planner.allocate_key_bars(keys=brief.subject_key_path, total_bars=body_bars, jitter_rng=jitter_rng, **model.journey_bounds(brief=brief, pair=pair))`
   (inside `CompositionModel.plan_spine`) — with jitter armed, every
   arrival after the first shifts by a draw in [-2, +2], re-clamped to
   strictly ascending by the four bounds the MODEL states:
   `min_area_bars`, `last_area_min_bars` (default MIN_KEY_AREA_BARS, 3),
   `first_arrival_min_bar` (default 1) and `area_extra_bars` (default
   none). The imitative model's `journey_bounds` sets the first three
   from the subject's own length — a subject plus the shortest
   renderable episode per area (fingerprints W1 §4.7, `d757106fb`),
   plus the carried interior cadence's bars since `d57a6b338` (#0490) —
   and the fourth from the PAIR: the far point's area also holds the
   pile its exhibition ledger owes there (the O3 fix, 2026-09-23;
   `composition_model/imitative_reservation.py`). A fifth,
   `any_area_extra_bars`, conditions the draw rather than the clamp: SOME
   area must hold the walk's shortest sequence panel past its own bound,
   the jitter drawn again on its stream until one does (toccata_implement.md
   S4g.2). `_resolve_body_length` floors the body by the same bounds
   (`minimum_body_bars(brief, pair)`).
3. `arc = arc_planner.plan_arc(total_bars, tension_curve, scoring)`
4. `cadences = cadence_planner.plan_cadences(key_journey, arc, total_bars, brief.metre, scoring, templates_path, brief.inversion_distances[0])`
5. `entries, ledger = entry_planner.plan_entries(key_journey, cadences, arc, pair, voice_count, total_bars, scoring, development, ledger, ...)`
   — returns `tuple[list[EntrySpec], ExhibitionLedger]`. `development` (`planner.development_placer`,
   W1) and the exhibition `ledger` (`planner.exhibition_ledger`, W2) are built once in
   `imitative.build_spans` before this call (`d757106fb`; `src/planner/entry_planner_sequence.py`).
6. `episodes = episode_planner.plan_episodes(entries, cadences, key_journey, pair, voice_count, total_bars, arc, scoring, brief.scope, development, recap_bar, ledger, schedule)`
   — W1 (`d757106fb`) added `development`, `recap_bar` and `ledger`: one gap is one block of the
   development's walk (`src/episode/episode_planner.py`).
7. `validate_plan_invariants(entries, episodes, cadences, total_bars, voice_count, key_journey, development, ledger)`
   — the last three add W1's caused-development and W2's exhibition invariants.
8. `harmonic_grid = harmonic_planner.plan_harmonic_grid(key_journey, cadences, entries, episodes, total_bars, brief.metre)` —
   the per-bar/half-bar functional grid (v1.2 Phase H; spec:
   harmonic_grid.md). Runs after the invariants because it reads the
   validated bar ownership; traced as `L2h Harmony ...` lines.
9. Return `FormalPlan(..., harmonic_grid=harmonic_grid, coverage_validated=True)`.

Raises `ValueError` from any step that fails validation.

**As built (unified close, Stage 3, 2026-09-01 — `docs/Tier3_Design/unified_close.md`).** `bars` is
the BODY. Step 4's `plan_cadences(body_bars=bars, …)` plans the interior cadences inside the body
and the final AT `bars`, then the close engine (`close/close_append.py`) moves the final to resolve
at `bars + final.bars`; `total_bars = piece_total_bars(bars, cadences)` is the piece, the arc is
padded over the appended close, steps 5–8 run over `total_bars` (their cadence-bar reservations
now fall past the body, so the body fills `1..bars`), and step 9 returns
`FormalPlan(total_bars=total_bars, body_bars=bars, …)` after the S5.10 post-close gate
(`assert_declared_total_matches_spans`). Every model's `plan_spine` takes `body_bars`; `build_spans`
keeps `total_bars` (the piece). The `L1 Plan` trace line reads `N bars (B body + C close)`.

### Bar counts

| genre   | default bars | minimum bars |
|---------|-------------|--------------|
| invention | 34 (v1_plan ruling 2: ~30-40) | 12 |
| fugue   | 48          | 20           |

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
`coverage_validated` flag on FormalPlan is set only after this passes.

### `Planner._validate_coverage(self, entries: list[EntrySpec], episodes: list[EpisodeSpec], cadences: list[CadenceSpec], pair: SubjectPair, total_bars: int, bar_length: Fraction) -> None`

Raises `ValueError` if:
- Any bar in [1, total_bars] is not covered by exactly one section.
  Error message must list the uncovered bars.
- Any two sections overlap. Error message must name both sections and
  the overlapping bars.

Coverage: an EntrySpec at bar `b` covers bars `b` through
`b + ceil(sum(pair.subject_durations) / bar_length) - 1`.
An EpisodeSpec covers `start_bar` through `start_bar + bars - 1`.
A CadenceSpec with resolution at bar `b` consuming `n` bars covers
`b - n + 1` through `b`.

This method does not return a value. The FormalPlan is constructed by
`plan()` immediately after this call, passing `coverage_validated=True`.
The `coverage_validated` flag on FormalPlan is set only here; no other
code path sets it to True.

### `validate_pair(pair: SubjectPair) -> None`

> **SUPERSEDED (Stage F, 2026-09-03).** `subject_library` and the hand-authored `SubjectPair`
> DTO were removed; the DCP sweep now certifies pairs at source and the counterpoint solver owns
> legality (`docs/Tier3_Design/counterpoint_solver_legal_set.md`). The `subject_library.validate_pair`
> delegation described below is historical — the structural checks no longer run through that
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

### `validate_scoring(scoring: Scoring, voice_count: int) -> None`

Raises `ValueError` if `len(scoring.assignments) != voice_count` or
any voice index in `assignments` is outside `range(voice_count)`.

---

## Tests

### `test_plan_returns_formal_plan`
For a minimal valid input (C, 4/4, 120, "Freudigkeit", standard pair,
2 voices, "invention", keyboard scoring): assert `plan()` returns a
FormalPlan with `genre == "invention"` and `voice_count == 2`.

### `test_plan_coverage_complete`
Assert `_validate_coverage` does not raise for the plan returned by
`plan()`.

### `test_plan_coverage_validated_flag`
Assert `plan().coverage_validated is True` for a valid plan.

### `test_plan_entries_not_empty`
Assert `len(plan.entries) >= 2`.

### `test_plan_cadences_not_empty`
Assert `len(plan.cadences) >= 1`.

### `test_plan_episodes_not_empty`
Assert `len(plan.episodes) >= 1`.

### `test_plan_invalid_scoring_raises`
Assert `plan()` raises `ValueError` for mismatched voice count.

### `test_plan_invalid_pair_raises`
Assert `plan()` raises `ValueError` for an invalid subject pair.

### `test_estimate_total_bars_invention`
Assert `_estimate_total_bars("invention", 120, "Freudigkeit") == 22`.

### `check_total_bars_below_the_genre_floor`
Assert the genre floor raises `ValueError`, naming the genre and the minimum.

**Rewritten 2026-08-06 — every noun in the previous version was wrong.** It read
"`_estimate_total_bars` (or `plan()` with a custom total_bars) raises `ValueError` when
`total_bars < GENRE_MIN_BARS[genre]`", and four things have moved under it:

* `plan()` no longer takes `total_bars` — step 2 deleted the parameter (`planner_authority_specs.md`
  §4.3). `--bars` is a request carried on the brief, not a pin.
* The floor check **moved to the post-close gate** (§4.3 step 6). It is a statement about the length
  the piece will actually have, and that length does not exist until the close has appended.
* `GENRE_MIN_BARS[genre]` is a **bare subscript on a table read through `.get()`** with a Form
  default. The floor is `_genre_length_bounds(genre=..., form=...)`, which answers for every genre;
  the old text describes a `KeyError` that cannot happen. Since the M010 cull the table holds three
  entries, so for most genres the subscript would simply have been wrong.
* `test_` is not the naming convention — `pytest.ini` collects `check_`.

The close-independent floor, `assert body >= MIN_BODY_BARS`, is a separate check and stays in the
planner. This entry is one instance of the `planner.md` drift §17 item 14 carries; that sweep is not
finished.

### `test_validate_coverage_gap_raises`
Construct sections with a 2-bar gap; assert `_validate_coverage` raises
`ValueError` naming the uncovered bars.

### `test_validate_coverage_overlap_raises`
Construct two overlapping sections; assert `_validate_coverage` raises
`ValueError` naming the conflicting sections.

### `test_validate_pair_delegates_to_subject_library`
Monkeypatch `subject_library.validate_pair` to raise `ValueError`; assert
`planner.validate_pair` propagates the exception. (Confirms delegation.)

### `test_validate_pair_cs_exceeds_window`
Construct a pair where `sum(cs_durations) > entry_window`; assert
`validate_pair` raises `ValueError`.

### `test_validate_pair_subject_span_too_wide`
Construct a pair where `max(subject_degrees) - min(subject_degrees) > 7`;
assert `validate_pair` raises `ValueError`.

### `test_validate_pair_post_mutation_dissonance`
Construct a pair whose tonal answer mutations produce a dissonant
strong-beat interval; assert `validate_pair` raises `ValueError`.
