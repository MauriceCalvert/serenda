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
`allocate_key_bars`), which hands `key_planner_arrival_jitter.jittered_journey` five keywords:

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

`minimum_total_bars` (same module, same five keywords, same defaults) is that clamp solved for
`total_bars`, plus `any_area_extra_bars` once where there are arrivals: the shortest body a given
arrival count fits in. `formal_planner` floors the length
draw by it through `CompositionModel.minimum_body_bars`, so a body can never be drawn that its own
journey cannot then be allocated over (the imported 4-bar subject, 2026-09-19). `merged_keys` and
`arrival_count` are the one place consecutive duplicates are collapsed -- the opening tonic is not
an arrival, and an octave-answer exposition that repeats it does not add one.

All four default to `MIN_KEY_AREA_BARS`/bar 1/no extras, so a model that says nothing is
unchanged. The
IMITATIVE model passes its own (fingerprints W1 S4.7): a key arrival is ESTABLISHED by a subject
statement preceded by an episode, so an area is one subject plus the shortest renderable episode,
and the LAST area holds the return statement, its link, the peroration and the dominant
preparation. A journey that cannot fit is REFUSED naming the fix, never squeezed.

**The `align_journey` SNAP is retired** (2026-09-19). It re-placed each arrival onto the
development's density-grid entry starts AFTER the fact; W1 deletes that grid, and moving an
arrival to suit the entries is exactly the post-hoc repair D008 forbids. The bound is imposed at
the draw instead. The KEY SEQUENCE (L017, from `subject_key_path`) was never touched by either.

Asserts `total_bars >= 8`, ascending bar positions, and all bars in
[1, total_bars].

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

### `diatonic_scale(key: str) -> list[int]`

Returns the 7 chromatic pitch classes (0–11) of the diatonic scale of
`key`, in ascending order from the tonic.
Major: whole-whole-half-whole-whole-whole-half pattern.
Natural minor: whole-half-whole-whole-half-whole-whole.
`"C"` → [0, 2, 4, 5, 7, 9, 11].
`"Am"` → [9, 11, 0, 2, 4, 5, 7].

Note: `degree_to_pitch_class` is **not** defined here (corrected 2026-09-15: nor anywhere --
the `music_math` module this note named was never built). Key parsing is
`theory.harmony.parse_key`, which key_planner imports; degree-to-pitch conversion with an explicit
octave is `theory.harmony_scale.degrees_to_midi_with_octave` (L025). (B14a; L005.)

### `key_distance(from_key: str, to_key: str) -> int`

Returns the signed diatonic step count from `from_key`'s tonic to
`to_key`'s tonic, measured within the 7-degree scale of `from_key`.
Range: [−3, +4] (shortest path, preferring positive on tie).
`key_distance("C", "G")` → 4.
`key_distance("G", "C")` → −4.
`key_distance("C", "Am")` → 5.

---

## Tests

### `test_plan_key_journey_invention_starts_at_one`
Assert the first entry of `plan_key_journey("invention", 22, "C")`
has `bar == 1` and `key == "C"`.

### `test_plan_key_journey_invention_visits_dominant`
Assert the result contains an entry with key `"G"`.

### `test_plan_key_journey_invention_returns_tonic`
Assert the last key area is `"C"`.

### `test_plan_key_journey_too_short`
Assert `plan_key_journey("invention", 4, "C")` raises `ValueError`.

### `test_plan_key_journey_all_bars_in_bounds`
For `plan_key_journey("fugue", 48, "C")`: assert every `(bar, key)`
tuple has `1 <= bar <= 48`.

### `test_dominant_major`
Assert `dominant("C") == "G"` and `dominant("F") == "C"`.

### `test_dominant_minor`
Assert `dominant("Am") == "Em"`.

### `test_relative_major_to_minor`
Assert `relative("C") == "Am"` and `relative("G") == "Em"`.

### `test_relative_minor_to_major`
Assert `relative("Am") == "C"`.

### `test_is_major`
Assert `is_major("C")` is True and `is_major("Am")` is False.

### `test_diatonic_scale_c_major`
Assert `diatonic_scale("C") == [0, 2, 4, 5, 7, 9, 11]`.

### `test_diatonic_scale_a_minor`
Assert `diatonic_scale("Am") == [9, 11, 0, 2, 4, 5, 7]`.

### `test_key_distance_up_fifth`
Assert `key_distance("C", "G") == 4`.

### `test_key_distance_down_fifth`
Assert `key_distance("G", "C") == -4`.
