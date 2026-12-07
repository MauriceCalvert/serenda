# Spec: key_planner.py

**Responsibility:** Anchor the key journey to bars and provide key
arithmetic utilities used by other planners.

**File:** `src/planner/key_planner.py`

The journey's KEYS are not chosen here: they come from
`ResolvedBrief.subject_key_path` (resolved by brief_resolver from the
genre's development journey, scope truncation, and the answer
interval), keeping a single source of truth (L017). The earlier draft
had this module pick areas from a per-genre table, which would have
duplicated the brief resolver's journey.

---

## Functions

### `allocate_key_bars(keys: list[str], total_bars: int) -> list[tuple[int, str]]`

Returns `(bar, key)` pairs sorted by bar (1-based). The first entry is
always `(1, keys[0])`. Consecutive duplicate keys are merged first
(the octave-answer exposition repeats the tonic in
`subject_key_path`).

Bar proportions are the caller's `JourneyShape` (`key_planner_journey_shape`): the first area
ends at `shape.first_area` of the body, middle areas divide the span up to the tonic return
equally, and the tonic return begins at `shape.tonic_return`. All positions are rounded to whole
bars. The default, `HISTORICAL_SHAPE`, is the original first area ~35% and return ~80%, and every
model whose brief names no `device_grammar` slice keeps it. **Since ruling (b) (2026-09-23,
`algorithmic_fingerprints.md` section 4 W1, LS10)** a brief that names one -- the imitative genres --
is placed by that slice's MEASURED station shares (`planner.journey_station_shape.journey_shape_for`:
first area = the `exposition` station's share of `entry_spacing.yaml`, inventions 0.137; return =
one less the `return` station's, 0.7913). Blind Bob refused the 35% first area on duetto G/1:
*"The first 20 bars never leave G."* The route guard (`journey_mode_balance`) measures a route under
the same shape, through the same function.

These arrival bars are a **proportional centre, not a final stamp**, and the jitter draws around
that centre. A composition_model may BOUND the draw through its `journey_bounds` hook
(`composition_model/base.journey_bounds(brief, pair)`, a `JourneyBounds` splatted into
`allocate_key_bars`), which hands `key_planner_arrival_jitter.jittered_journey` seven keywords:

- `min_area_bars` -- every later arrival at least this far from the previous;
- `last_area_min_bars` -- bars reserved after the last arrival;
- `first_arrival_min_bar` -- the earliest the first arrival may sit;
- `area_extra_bars` -- bars a NAMED area must hold beyond `min_area_bars`, keyed by the journey
  index of the arrival that opens it (default none). Only the clamp reads it, never the draw: one
  jitter draw per arrival either way, so a journey whose areas already hold the extras is
  bar-for-bar unchanged;
- `any_area_extra_bars` -- bars SOME area must hold past its own bound (`area_rooms`: the opening
  area past `first_arrival_min_bar`, a middle area past `min_area_bars` and its extra, the last past
  `last_area_min_bars` and its extra), default 0. It CONDITIONS the draw: where no area holds it the
  jitter is drawn again on the same stream, up to `WALK_ATTEMPTS_MAX` draws, then refused naming the
  areas. The first draw is the unconditioned one, so a journey that already holds it is unchanged.
  The imitative reservation sets it to the walk's shortest SEQUENCE panel (`entry_bars` plus the
  slice's shortest mined sequence run at or above `MIN_EPISODE_BARS`; 1 + 3 in the inventions) where
  the journey has an arrival (toccata_implement.md S4g.2: the fugue planner refused a quarter of all
  seeds whose journeys left no area room for one).
- `rigid_gap_bars`, `rigid_run_gaps` -- the equal-gap clock the W1 ruler (`development_ruler`)
  refuses: an area of exactly one or two blocks of `rigid_gap_bars` fixes one or two equal entry
  gaps, and a run of `rigid_run_gaps` such gaps across adjacent areas is refused at the draw
  (`key_planner_arrival_jitter.rigid_run`), the jitter being drawn again on the same stream as for
  `any_area_extra_bars`. Default 0 (off). The imitative reservation sets `rigid_gap_bars` to
  `entry_bars + MIN_EPISODE_BARS` and `rigid_run_gaps` to the slice's `bach_bound + 1`.

The imitative `min_area_bars` also pays for the CARRIED interior cadence, which resolves at the
next arrival minus one and so takes the area's last bar (#0490; `cadence_interior_span`). It is 0
for a continuous-flow genre.

The imitative FAR POINT's area also reserves the pile the exhibition ledger owes there (the O3 fix,
2026-09-23): its opening ground is `development_draw.pile_opener` -- the pile's entries and an
episode -- so `area_extra_bars` gives it `pile_opener - (entry_bars + MIN_EPISODE_BARS)` more, one
entry per piled combination, on top of its cadence bar. The far point is found on the bare key path
by `development_stations.far_point_index`, the rule the draw reads through `far_point_bar`. The pile
is the PAIR's (its certified strettos), which is why `journey_bounds` and `plan_spine` take the
pair. Sinfonia C/1 is the case: its 21-bar body sat on the uniform floor, the Em far point got 3
bars against a 4-bar pile opener, and the development draw refused every walk; the floor is now 22.

`minimum_total_bars` (same module, same seven keywords, same defaults) is that clamp solved for
`total_bars`, plus `any_area_extra_bars` once where there are arrivals, plus one bar of slack
where `rigid_gap_bars` is set and there are two or more arrivals (so a rigid run can break): the shortest body a given
arrival count fits in. `formal_planner` floors the length
draw by it through `CompositionModel.minimum_body_bars`, so a body can never be drawn that its own
journey cannot then be allocated over (the imported 4-bar subject, 2026-09-19). `merged_keys` and
`arrival_count` are the one place consecutive duplicates are collapsed -- the opening tonic is not
an arrival, and an octave-answer exposition that repeats it does not add one.

All seven default to `MIN_KEY_AREA_BARS` (3)/bar 1/no extras/rigid run off, so a model that says nothing is
unchanged. The
IMITATIVE model passes its own (fingerprints W1 S4.7): a key arrival is ESTABLISHED by a subject
statement preceded by an episode, so an area is one subject plus the shortest renderable episode,
and the LAST area holds the return statement, its link, the peroration and the dominant
preparation. A journey that cannot fit is REFUSED naming the fix, never squeezed.

**The `align_journey` SNAP is retired** (2026-09-19). It re-placed each arrival onto the
development's density-grid entry starts AFTER the fact; W1 deletes that grid, and moving an
arrival to suit the entries is exactly the post-hoc repair D008 forbids. The bound is imposed at
the draw instead. The KEY SEQUENCE (L017, from `subject_key_path`) was never touched by either.

Asserts `total_bars >= MIN_JOURNEY_BARS` (7, as `MIN_ARC_BARS`: the capriccio's 3 + 4 bars),
ascending bar positions, and all bars in [1, total_bars].

Full signature:

```python
def allocate_key_bars(
    keys: list[str], total_bars: int, jitter_rng: RngSource | None = None,
    min_area_bars: int = MIN_KEY_AREA_BARS, last_area_min_bars: int = MIN_KEY_AREA_BARS,
    first_arrival_min_bar: int = 1, shape: JourneyShape = HISTORICAL_SHAPE,
    area_extra_bars: Mapping[int, int] = NO_AREA_EXTRAS, any_area_extra_bars: int = 0,
    rigid_gap_bars: int = 0, rigid_run_gaps: int = 0,
) -> list[tuple[int, str]]
```

Without `jitter_rng` the proportional centres are returned unjittered.

### `merged_keys(*, keys: list[str]) -> list[str]`

*keys* with consecutive duplicates collapsed: the journey's real areas.

### `arrival_count(*, keys: list[str]) -> int`

`len(merged_keys(keys=keys)) - 1`: the arrivals, the opening tonic excluded.

### `key_at_bar(key_journey: list[tuple[int, str]], bar: int) -> str`

The key active at *bar*: the last journey entry with `bar <= *bar*`.

### `dominant(key: str) -> str`

Returns the dominant key (fifth above).
`"C"` → `"G"`, `"G"` → `"D"`, `"Am"` → `"Em"`, `"Dm"` → `"Am"`.

### `relative(key: str) -> str`

Returns the relative key.
`"C"` → `"Am"`, `"Am"` → `"C"`, `"G"` → `"Em"`, `"Em"` → `"G"`.

### `subdominant(key: str) -> str`

Returns the subdominant key (fifth below).
`"G"` → `"C"`, `"C"` → `"F"`.

### `supertonic_minor(key: str) -> str`

Returns the supertonic minor key (minor key built on scale degree 2).
`"C"` → `"Dm"`, `"G"` → `"Am"`.

### `is_major(key: str) -> bool`

Returns True if the key is major (uppercase root, not ending with "m").

### `tonic_midi_class(key: str) -> int`

Returns the chromatic pitch class (0–11) of the tonic.
C=0, C#/Db=1, D=2, …, B=11.
`"C"` → 0, `"G"` → 7, `"Am"` → 9, `"F#"` → 6.

### `key_above(*, key: str, interval: int, minor: bool) -> str`

The key whose tonic lies *interval* semitones above *key*'s, in the mode
*minor* names.

### `degree_key(key: str, degree: int) -> str | None`

The key whose tonic is scale degree *degree* of *key*, in the mode of that
degree's diatonic triad (the key an applied dominant on that degree
tonicises); `None` for a diminished triad, which names no key.
`degree_key("C", 2)` -> `"Dm"`, `degree_key("C", 5)` -> `"G"`,
`degree_key("C", 7)` -> `None`.

### Scale and distance helpers

The diatonic scale of a key is `theory.grid_harmony.natural_scale_pcs(key)`
(the seven natural-scale pitch classes by degree; natural minor for a minor
key), which `degree_key` reads. It serves where the earlier draft specified
`diatonic_scale` and `key_distance` here; key distances are pitch-class
arithmetic on `tonic_midi_class`.

Note: `degree_to_pitch_class` is **not** defined here (corrected 2026-09-15: nor anywhere --
the `music_math` module this note named was never built). Key parsing is
`theory.harmony.parse_key`, which key_planner imports; degree-to-pitch conversion with an explicit
octave is `theory.harmony_scale.degrees_to_midi_with_octave` (L025). (B14a; L005.)

---

## Tests

The arrival draw is covered by `tests/key_planner_arrival_redraw_test.py`
(the per-area rooms, the unchanged first draw, the redraw on the same stream,
the floor that adds the room once, the refusal past `WALK_ATTEMPTS_MAX`, and
the imitative reservation's shortest sequence panel) and
`tests/key_planner_rigid_run_test.py` (`rigid_run` cases, the bar of slack in
the floor, and a seeded check that the conditioned draw never returns a rigid
run). `allocate_key_bars` and the key arithmetic are also exercised through
`tests/formal_planner_test.py`, `tests/planner_body_floor_test.py` and
`tests/journey_station_shape_test.py`.
