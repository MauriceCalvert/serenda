# Spec: episode_planner.py

> **SUPERSEDED (noted 2026-09-15)** by `episode_planner_v2.md` (its line 8), which
> `src/episode/episode_planner.py` cites. The `plan_episodes` signature, `fragment_from`,
> `select_imitation_offset` and `imitation_offset_for` below are retired (none is defined in
> `src/`). **One exception, until merged into v2:** step 7's REGISTER derivation
> (`episode_planner_register._compute_register`: tension interpolation, `_PROXIMITY_GAP_MAX`
> coupling, the `_MIN_VOICE_GAP` non-overlap floor of #0325) is the only current description of
> the live code (`src/episode/episode_planner_register.py:138`, called from
> `episode_planner_build.py:444`; `_PROXIMITY_GAP_MAX = 16`, `_MIN_VOICE_GAP = 3`); v2 §3.1 step 8 named `arc_planner.register_target` and now points here. Step
> 7's octave sentence is stale: octaves come from `episode_planner_octaves._compute_octaves`.

**Responsibility:** Plan episodes filling every gap between entries and
cadences — fragment, transposition interval, imitation offset.

**File:** `episode_planner.py`

---

## Functions

### `plan_episodes(entries: list[EntrySpec], cadences: list[CadenceSpec], key_journey: list[tuple[int, str]], pair: SubjectPair, voice_count: int, total_bars: int, arc: DramaturgicArc, scoring: Scoring, cell_stretch_map: CellStretchMap | None = None) -> list[EpisodeSpec]`

Returns EpisodeSpecs filling every gap between entries and cadences.

A gap is a contiguous range of bars not covered by any EntrySpec or
CadenceSpec. For each gap:
1. Determine `from_key` from the key_journey as the key active at the
   gap's first bar (the last area entry whose bar <= gap start).
   Determine `to_key` as the key active at the gap's last bar
   (gap start + bars - 1). When a gap spans a key change, `from_key`
   and `to_key` will differ; intermediate keys within the gap are not
   tracked. The EpisodeSpec records only the entry and exit keys.
2. Compute `bars` (gap width).
3. Call `transposition_for(from_key, to_key, bars)`.
4. Call `fragment_from(pair, source)` alternating `"subject_head"` and
   `"cs_tail"`, starting with `"subject_head"`.
5. Call `select_imitation_offset(source, transposition_per_bar, cell_stretch_map, pair.bar_length)`,
   where `source` is the fragment source string from step 4 and `transposition_per_bar`
   is the value from step 3.
6. `lead_voice` alternates starting at voice 1. In the default 2-voice
   exposition with entry order [0, 1], voice 1 carries the subject in
   the final exposition entry; episodes begin with that same voice
   continuing momentum from the exposition. The rule is: first episode
   lead = voice 1, subsequent episodes alternate (0, 1, 0, 1, ...).
7. Derive `register` for both voices via
   `episode_planner_register._compute_register`: interpolate each voice's band
   between the instrument mid-register (low tension) and a wider apex band (high
   tension) by the arc tension at this bar, then (a) proximity-couple adjacent
   voices — compress them toward each other when their gap exceeds
   `_PROXIMITY_GAP_MAX`, for imitative dialogue — and (b) enforce NON-OVERLAP —
   push adjacent voices apart to a `_MIN_VOICE_GAP` when the tension-widened bands
   would overlap, so the two lines cannot smear or collapse to a unison
   (L004/#0325; the dual of the coupling, mirroring the entry planner's S10). Set
   `spec.register` to the resulting dict keyed by voice index.
   Assign `spec.octaves`: for each active voice, call
   `entry_planner.assign_octaves(spec.fragment_degrees, spec.from_key, spec.register[voice])`.
   Set `spec.octaves[voice]` to the result. These are the base octaves
   for the fragment's first-bar iteration; `transpose_fragment`'s
   `octave_offset` accumulates on top of these at render time.

Zero-bar gaps produce no episode. One-bar gaps produce a single-iteration
episode: lead voice only, single fragment iteration, imitating voice
rests for the full bar. `imitation_offset` is set to `bar_length`
(beyond the episode, so the imitating voice never enters). Logs a
warning via the logging module. One-bar episodes are musically thin but
architecturally valid; the upstream planners are not required to guarantee
their absence.

### `fragment_from(pair: SubjectPair, source: str) -> tuple[list[int], list[Fraction]]`

Returns `(degrees, durations)` for the episode fragment.

**Current implementation** (two-source extraction):

- `"subject_head"`: first 2–4 notes of the subject, through the first
  note with duration >= `pair.bar_length / 2`, or the first 4 notes if
  no such note exists within the first 4.
- `"cs_tail"`: last 2–4 notes of the CS; specifically the notes in the
  final beat of the CS, or the last 4 notes if fewer than 4 fall in
  the final beat.

**Planned replacement** (cell catalogue): when the shared cell catalogue
(subject_architecture.md §18, sg_cells.py) is integrated, `fragment_from`
should draw from the catalogue rather than extracting directly. The
catalogue contains every contiguous 2+ note sub-sequence from subject, CS,
answer, and all their transformations (inversion, augmentation, diminution,
retrograde, retrograde-inversion), deduplicated and pre-validated for
consonance. This provides a richer and pre-checked fragment vocabulary.
Voice exchange (Stimmtausch) — assigning a cell originally from the subject
to the CS voice or vice versa — is also available via the catalogue's
`original_voice` tag. The alternating source logic ("subject_head" then
"cs_tail") would be replaced by a selection strategy that draws from the
full catalogue ranked by sequenceability, source diversity, and consonance
quality. Until this integration, the current two-source model is functional.

The `validate_pair` invariant guarantees that the subject and CS span
at most one octave in diatonic steps; therefore any fragment extracted
here spans at most ±7 diatonic steps — the maximum covered by the
diminution vocabulary. No additional check is needed here.

**Tritone outline check (S12):** After extracting the candidate fragment
degrees, check for tritone outlines: for each consecutive pair of degrees
`(a, b)` in the fragment, compute
`abs(degree_to_pitch_class(b, "C") - degree_to_pitch_class(a, "C")) % 12`.
If any consecutive pair spans exactly 6 semitones (augmented fourth /
diminished fifth), reject this fragment and retry with the other source
(`"cs_tail"` if `"subject_head"` was tried first, or `"subject_head"` if
`"cs_tail"` was tried first). If both sources produce a tritone outline,
accept the fragment from the originally requested source and log a WARNING
naming the fragment degrees and the source. The key used for the chromatic
check is `"C"` (major, no accidentals) as a proxy; the diatonic interval
structure is key-invariant, so the check is sound across keys.

Asserts (not raises) that `source` is one of `{"subject_head", "cs_tail"}`.
This is an internal call path; an unknown source string is a programming
error, not a user error.

### `transposition_for(from_key: str, to_key: str, bars: int) -> int`

Returns the signed diatonic transposition per bar for an episode that
must move from `from_key` to `to_key` in `bars` bars.

Algorithm:
1. `d = key_distance(from_key, to_key)` (from key_planner).
2. `raw = round(d / bars)`.
3. If `raw == 0`: return `+1` if `d >= 0` else `−1`.
4. If `abs(raw) in {4, 5}`: return `−4` (descending fifth sequence).
5. Otherwise return `raw`.

### `select_imitation_offset`

```python
def select_imitation_offset(
    fragment_source:    str,
    transposition:      int,
    cell_stretch_map:   CellStretchMap | None,
    bar_length:         Fraction,
) -> Fraction:
```

Returns the imitation delay to use for an episode fragment.

`transposition` is the signed diatonic transposition per bar as returned by
`transposition_for`. For a multi-bar episode the relevant check is at
transposition steps equal to `transposition_per_bar * 1` (one iteration);
the same interval is applied at every bar, so the first overlap is the
representative case.

**When `cell_stretch_map` is not None:**
1. Select the relevant clean set: `cell_stretch_map.cell_a_clean` when
   `fragment_source == "subject_head"`, `cell_stretch_map.cell_b_clean`
   when `fragment_source == "cs_tail"`. If `cell_b_clean is None`, treat
   as if `cell_stretch_map` were None (fall through to default).
2. Filter the clean set to pairs matching `transposition`: `{d for (t, d) in clean if t == transposition}`.
3. If the filtered set is non-empty, prefer the metrically-natural delay
   from `imitation_offset_for(bar_length)`. If the natural delay is in the
   filtered set, return it. Otherwise return the largest delay in the
   filtered set (longer delays give more harmonic space).
4. If the filtered set is empty (no clean delay for this transposition),
   log a warning using the L021 format (`what_failed="cell imitation"`,
   `why=f"no clean delay for transposition {transposition}"`,
   `suggestion="subject may need revision for this episode interval"`).
   Return the metrically-natural delay as a best-effort fallback.

**When `cell_stretch_map` is None:** fall through to `imitation_offset_for(bar_length)`.

---

### `imitation_offset_for(bar_length: Fraction) -> Fraction`

- `int(bar_length * 4) % 2 != 0` (odd beat count, e.g. 3/4): return `bar_length / 2` (half-bar).
- Otherwise (even beat count, e.g. 4/4, 2/2): return `bar_length` (full-bar).

Rationale: the old condition `bar_length >= Fraction(3, 1)` was written for the abandoned
crotchet=1 convention (where 4/4 had `bar_length = Fraction(4)` and 3/4 had
`bar_length = Fraction(3)`). Under the canonical whole-note convention
(`bar_length = Fraction(1)` for 4/4, `Fraction(3, 4)` for 3/4) that condition is never
true for any standard metre, making the half-bar branch unreachable. The correct
discriminant is the number of crotchet beats: multiply `bar_length` by 4 and check parity.

---

## Tests

### `test_plan_episodes_fills_gap`
Given entries and cadences covering bars 1–6 and 11–22, assert
`plan_episodes` returns an episode with `start_bar == 7` and `bars == 4`.

### `test_plan_episodes_no_gap_no_episode`
Given adjacent sections with no gap, assert no episode is produced.

### `test_plan_episodes_one_bar_gap_single_iteration`
Assert `plan_episodes` returns a 1-bar EpisodeSpec with `imitation_offset
== bar_length` for a 1-bar gap (not an error).

### `test_plan_episodes_alternates_source`
Assert episode 0 uses `"subject_head"` and episode 1 uses `"cs_tail"`.

### `test_plan_episodes_from_key_at_start_bar`
Assert `spec.from_key` equals the key active at `spec.start_bar` in the
key_journey.

### `test_plan_episodes_to_key_at_end_bar`
Assert `spec.to_key` equals the key active at `spec.start_bar +
spec.bars - 1` in the key_journey.

### `test_plan_episodes_to_key_spans_key_change`
Construct a journey where a gap of 4 bars crosses a key change from C
to G at bar 3. Assert `spec.from_key == "C"` and `spec.to_key == "G"`.

### `test_plan_episodes_register_set`
Assert every EpisodeSpec has a non-empty `spec.register` dict with both
voice indices as keys.

### `test_fragment_from_subject_head_length`
Assert `len(fragment_from(pair, "subject_head")[0])` is in {2, 3, 4}.

### `test_fragment_from_cs_tail_length`
Assert `len(fragment_from(pair, "cs_tail")[0])` is in {2, 3, 4}.

### `test_fragment_from_bad_source_asserts`
Assert `fragment_from(pair, "middle")` raises `AssertionError`
(not `ValueError`).

### `test_fragment_from_rejects_tritone_outline`
Construct a `SubjectPair` whose subject head degrees contain a consecutive
pair spanning 6 semitones in C major (e.g. degrees [1, 5] — C to G is a
perfect fifth at 7 semitones, so use degrees [4, 7] — F to B, which spans
6 semitones). Assert that `fragment_from(pair, "subject_head")` does not
return a fragment containing those two consecutive degrees, and instead
returns the `"cs_tail"` fragment. If the CS tail also outlines a tritone,
assert the function returns the `"subject_head"` fragment anyway and that
a WARNING was logged naming the fragment degrees.

### `test_transposition_for_fifth_distance`
For `from_key="C"`, `to_key="G"`, `bars=4`:
`d=4`, `raw=round(4/4)=1`. Assert result == 1.

### `test_transposition_for_zero_distance`
For `from_key="C"`, `to_key="C"`, `bars=4`:
`d=0`, `raw=0`. Assert result == +1.

### `test_transposition_for_circle_of_fifths`
For a `raw` of 4 or 5: assert result == −4.

### `test_imitation_offset_4_4`
Assert `imitation_offset_for(Fraction(1))` == `Fraction(1)`.
(4/4: `bar_length = Fraction(1)`, even beat count → full bar.)

### `test_imitation_offset_3_4`
Assert `imitation_offset_for(Fraction(3, 4))` == `Fraction(3, 8)`.
(3/4: `bar_length = Fraction(3, 4)`, odd beat count → half bar = `Fraction(3, 8)`.)

### `test_select_imitation_offset_no_map`
With `cell_stretch_map=None`, assert `select_imitation_offset` returns the same
value as `imitation_offset_for(bar_length)` for any inputs.

### `test_select_imitation_offset_prefers_natural`
Construct a `CellStretchMap` where `cell_a_clean` contains both
`(1, Fraction(1, 2))` and `(1, Fraction(1, 1))`. With `bar_length=Fraction(1)`
(4/4, natural = full bar), assert the result is `Fraction(1, 1)` (natural
preferred when clean).

### `test_select_imitation_offset_avoids_natural_when_dirty`
Construct a `CellStretchMap` where `cell_a_clean` contains `(1, Fraction(1, 2))`
but not `(1, Fraction(1, 1))`. With `bar_length=Fraction(1)`, assert the result
is `Fraction(1, 2)` (largest clean delay chosen when natural is dirty).

### `test_select_imitation_offset_fallback_warning`
Construct a `CellStretchMap` where `cell_a_clean` contains no pairs with
transposition=2. Assert the function returns `imitation_offset_for(bar_length)`
and that a warning was logged (inspect the logging output).
