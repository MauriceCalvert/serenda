# Spec: episode_renderer.py (rewrite)

**Responsibility:** Render an EpisodeSpec to Notes by iterating over
sequential repetitions of the paired skeleton, applying rhythm
transforms, and calling the episode solver for each voice per
repetition. Leader voice first, follower voice against the leader's
finished surface.

**Supersedes:** previous `episode_renderer.md` (archived 2026-09-15 to `docs/archive/`; literal fragment
repetition, fill_weak_beats, find_parallels, substitute_passing_tone).
The old machinery is entirely replaced by the episode solver.

**File:** `src/episode/episode_renderer.py` — the FACADE (`cascade_episode`, `finalise_episode`,
`render_episode`); the realisation lives in its `render_*` sibling modules. `src/episode/_readme.md`
is the module map.

**Depends on:** `common.domain`, `theory.harmony_scale` (`parse_key`, the scales),
`theory.metre`, `episode.episode_solver`, `episode.rhythm_transform`,
`counterpoint.entry_seam_law`, `checker.pair_scope` (`episode_scope`).

> **Reading this spec (2026-12-07).** §1, §3.1, §5 and §9 state the current module. §2, §3.2 and
> §4 are the v1 design record (2026-07): the algorithm still runs in that order, but its functions
> now live in split modules with changed signatures — `_transpose_voice` (`render_grids_pitch.py`),
> `_slice_lower_to_span` (`render_grids_tile.py`), `_build_knots` and `_octave_shift_if_needed`
> (`render_knots_build.py`), `_grid_chord_context` (`render_knots_context.py`),
> `_render_free_tail(ctx, cumulative_offset, results, leader_voices, figure_history, tracer)`
> (`render_free_tail.py`), `_degrees_to_notes(results, spec, key, episode_end, leader_voices,
> harmonic_grid)` (`render_finalise.py`); §4.7's `_compute_pl_range` is now
> `render_grids_register._pl_range_and_octave` / `_pl_range_in_frame`. `RepetitionResult` lives in
> `render_types.py` and carries the opening degree and octave of each line and the lower line's
> pedal zone beside the fields §2 lists. The functions' docstrings are the authority.

---

## 1. Overview

For each EpisodeSpec, the renderer:

1. Iterates over `repetition_count` repetitions.
2. Per repetition: transposes the skeleton, applies fragmentation,
   applies a rhythm transform, calls the solver for the leader voice,
   calls the solver for the follower voice against the leader.
3. Concatenates all repetitions into a single note list.
4. Handles the free tail (time remaining after the last repetition).
5. Converts degrees + pitch levels to MIDI (the only place MIDI
   appears in the episode pipeline).
6. Validates R016 (time-window contract).

---

## 2. Data Types

```python
@dataclass(frozen=True)
class RepetitionResult:
    """Solver output for both voices of one repetition."""
    upper_degrees: tuple[int, ...]
    upper_pitch_levels: tuple[int, ...]
    lower_degrees: tuple[int, ...]
    lower_pitch_levels: tuple[int, ...]
    upper_grid: tuple[tuple[Fraction, Fraction], ...]
    lower_grid: tuple[tuple[Fraction, Fraction], ...]
    onset_offset: Fraction    # absolute onset of this repetition
    total_cost: float         # sum of upper + lower solver costs
```

---

## 3. Public API

### 3.1 render_episode

```python
def render_episode(
    spec: EpisodeSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    prev_seam: dict[int, int] | None = None,
    next_seam: dict[int, int] | None = None,
    arrival: dict[int, int] | None = None,
    departure: dict[int, int] | None = None,
    entry_seam: dict[int, StampOpening] | None = None,
    neighbours: tuple[Note, ...] = (),
    solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
    tracer: Tracer = NULL_TRACER,
    tail_span_out: list[tuple[Fraction, Fraction]] | None = None,
) -> list[Note]:
    """Render a complete episode to Note objects: finalise_episode(cascade_episode(...)),
    kept for the callers that render one episode whole (the tests). Notes for both voices,
    absolute onsets, sorted by onset then voice. The free tail's span, when there is one,
    is appended to tail_span_out.

    Asserts: R016 -- no note extends beyond the episode's end boundary.
    """
```

The key and mode come from `spec.from_key`; the planned pair (lead and follower) is oriented by
`scoring.formation`, which the render asserts is present. The pipeline renders in two phases:
`cascade_episode` (same keywords, no `tail_span_out`) returns an `EpisodeCascade`
(`render_types.py`), which the plan-time cascade (`planner/episode_cascades.py`) and the driver
read, and `finalise_episode(cascade=...)` turns it into notes. `render_episode` is the one-call
wrapper over both.

**Seam contract (v1.5 N6, #0008, OD-E).** `prev_seam` / `next_seam`
are the adjacent sections' verticals (voice-indexed natural MIDI) at
the common offsets nearest the episode's boundaries. The driver
renders every stamp (exordium, entries, cadences) first, then the
episodes in time order, so both seams are real sounded music. The
episode refuses pitch choices that would complete a D013 parallel
across either seam:

- start side: the #0017 follower re-derivation excludes first-knot
  candidates completing a parallel from `prev_seam` (`StartSeam`
  into `_prepare_follower`/`_decouple_locked_knots`);
- end side, free tail (`next_seam` known): the free-tail targets
  re-snap across the end slot's chord tiers (upper first, lower off
  the root only as a last resort; `_seam_safe_final_pl`);
- end side, a last repetition ABUTTING the next stamp (no free tail
  after it, read by time): the entry-seam law (fingerprints W1
  §4.7c, `render_entry_seam`, `counterpoint.entry_seam_law`) judges
  each voice's melody into the stamp and the pair's parallels
  together -- the certified carriers seat their first lawful
  candidate, the joint solve's termination prefers a lawful final
  vertical. The dormant #0008 knot vetoes it replaced there (the
  leader's tail knot over a pedal, the follower's final knot) are
  deleted.

**The end seam has a POSITIVE half too (#0435).** The veto above says where the
tail may not finish; since #0435 the tail is also DIRECTED at where it should:
its endpoint knot is the pitch level nearest the pitch that voice opens on in the
next stamp -- `driver_pipeline` already hands the renderer each voice's own first
sounded note there (`arrival`/`departure`, `driver_spans.planned_pitches_before` / `planned_pitches_within`,
the PLANNED lines since #0518),
and before #0435 only the certified-arpeggio carrier read it. So the continuing
voice WALKS into the statement that follows instead of being relocated at the
barline, which is Bach's spine over 296 lower-led development entries of BWV
772-786 (the continuing voice steps in: median 2 semitones, p90 7, an octave or
more 3/296). The episode's planned band gives way to admit that pitch -- compass
is a soft hint at planning time (L003) and the arrival is a note that will sound
-- while the voice's physical compass does not: `_free_tail_openings` reads each
voice's playable band in the frame the tail inherits from its last repetition
(`capability_pl_bounds`) and keeps the window inside it. A voice the next stamp
does not sound keeps `EpisodeSpec.target_pitch_level`, the final statement's own
anchor. The chord snap and the veto then run over the directed endpoint, and the
snap chooses only among the chord tones the voice can PLAY in that band: an
arrival on the keyboard's top F6 over V takes D6, never the G6 above the compass.

**The tail is never re-seated.** It continues the last repetition's line in that
repetition's own frame (#0472), and its first knot is the repetition's last
SOUNDED note, so no whole-octave seat (`seat_voice`) is asked of it: a seat pulls
every knot at once, and the one that pulled a snapped G6 back into compass
dropped the sounded E4 start to E3 under the bass's G3 pedal (invention C/1014 on
an earlier subject library, refused as a crossing). Both endpoint knots are
instead asserted inside the inherited band (`_assert_continues_in_compass`), which
holds by construction once every target mover chooses inside it.

Octave alternatives cannot escape a veto (interval class is
octave-invariant), so escapes change the DEGREE, restricted to the
slot's chord tiers (root/third, full chord, any degree). Vetoes
compare naturals; grid spelling can shift a pitch a semitone, and
the piece checker remains the authority. Unresolvable seams are
traced and left to the checker (D015). Every adjustment appears in
the trace (D003).

### 3.2 Algorithm

```
episode_onset = (spec.start_bar - 1) * bar_length
episode_end   = (spec.start_bar - 1 + spec.bars) * bar_length
cumulative_offset = Fraction(0)
repetition_results = []

for r in range(spec.repetition_count):

    # 1. Fragmentation: slice skeleton
    n_notes = spec.fragmentation_schedule[r]
    upper_deg = spec.skeleton.upper_degrees[:n_notes]
    upper_dur = spec.skeleton.upper_durations[:n_notes]
    upper_pls = spec.skeleton.upper_pitch_levels[:n_notes]

    # Slice lower voice to the same time span
    upper_span = sum(upper_dur)
    lower_deg, lower_dur, lower_pls = _slice_lower_to_span(
        spec.skeleton, upper_span,
    )

    # 2. Transpose
    trans = spec.transposition_interval * r
    upper_deg_t, upper_pls_t = _transpose_voice(upper_deg, upper_pls, trans)
    lower_deg_t, lower_pls_t = _transpose_voice(lower_deg, lower_pls, trans)

    # 3. Rhythm transform
    transform_name = spec.transform_schedule[r]
    transform_spec = _get_transform(transform_name)
    # Leader gets the scheduled transform; follower keeps "original"
    # (complementary density — D004).
    upper_grid = apply_transform(
        base_durations=upper_dur,
        transform=leader_transform,
        onset_offset=episode_onset + cumulative_offset,
    )
    # Lower voice offset by skeleton.lower_onset_offset for rhythmic
    # independence (imitation stagger computed at extraction time).
    lower_grid = apply_transform(
        base_durations=lower_dur,
        transform=follower_transform,
        onset_offset=episode_onset + cumulative_offset + spec.skeleton.lower_onset_offset,
    )

    # 4. Build knots from skeleton degrees at knot positions
    upper_knots = _build_knots(upper_deg_t, upper_pls_t, upper_grid)
    lower_knots = _build_knots(lower_deg_t, lower_pls_t, lower_grid)

    # 5. Compute pitch-level range (instrument range in diatonic steps)
    pl_low_upper, pl_high_upper = _compute_pl_range(
        spec, voice=0, repetition=r, pair=pair,
    )
    pl_low_lower, pl_high_lower = _compute_pl_range(
        spec, voice=1, repetition=r, pair=pair,
    )

    # 6. Octave shift if out of tessitura
    upper_pls_t, upper_knots = _octave_shift_if_needed(
        upper_pls_t, upper_knots, pl_low_upper, pl_high_upper,
    )
    lower_pls_t, lower_knots = _octave_shift_if_needed(
        lower_pls_t, lower_knots, pl_low_lower, pl_high_lower,
    )

    # 7. Compute harmonic context (chord tones per beat)
    chord_context = _harmonic_context_for_repetition(
        spec, r, upper_grid, mode,
    )

    # 8. Phrase position for this repetition within the episode
    phrase_start = r / max(spec.repetition_count, 1)
    phrase_end = (r + 1) / max(spec.repetition_count, 1)

    # 9. Solve leader voice
    leader_voice_idx = spec.lead_voice
    follower_voice_idx = 1 - leader_voice_idx

    if leader_voice_idx == 0:
        leader_grid, leader_knots = upper_grid, upper_knots
        leader_opening_deg = upper_deg_t[0]
        leader_pl_low, leader_pl_high = pl_low_upper, pl_high_upper
        leader_chord = chord_context
    else:
        leader_grid, leader_knots = lower_grid, lower_knots
        leader_opening_deg = lower_deg_t[0]
        leader_pl_low, leader_pl_high = pl_low_lower, pl_high_lower
        leader_chord = chord_context

    leader_result = solve_episode_voice(
        rhythm_grid=list(leader_grid.positions),
        knots=leader_knots,
        existing_voice=None,       # leader has no existing voice
        pl_low=leader_pl_low,
        pl_high=leader_pl_high,
        opening_degree=leader_opening_deg,
        metre=metre,
        mode=mode,
        chord_tones_per_beat=leader_chord,
        phrase_position_start=phrase_start,
        phrase_position_end=phrase_end,
    )

    # 10. Build ExistingVoiceGrid from leader result for follower
    leader_as_existing = ExistingVoiceGrid(
        degrees=leader_result.degrees,
        pitch_levels=leader_result.pitch_levels,
        opening_degree=leader_opening_deg,
        is_above=(leader_voice_idx == 0),
    )

    if follower_voice_idx == 0:
        follower_grid, follower_knots = upper_grid, upper_knots
        follower_opening_deg = upper_deg_t[0]
        follower_pl_low, follower_pl_high = pl_low_upper, pl_high_upper
        follower_chord = chord_context
    else:
        follower_grid, follower_knots = lower_grid, lower_knots
        follower_opening_deg = lower_deg_t[0]
        follower_pl_low, follower_pl_high = pl_low_lower, pl_high_lower
        follower_chord = chord_context

    follower_result = solve_episode_voice(
        rhythm_grid=list(follower_grid.positions),
        knots=follower_knots,
        existing_voice=leader_as_existing,
        pl_low=follower_pl_low,
        pl_high=follower_pl_high,
        opening_degree=follower_opening_deg,
        metre=metre,
        mode=mode,
        chord_tones_per_beat=follower_chord,
        phrase_position_start=phrase_start,
        phrase_position_end=phrase_end,
    )

    # 11. Store
    repetition_results.append(RepetitionResult(...))

    # 12. Advance cumulative offset
    if transform_spec.type == "augment":
        cumulative_offset += upper_span * 2
    else:
        cumulative_offset += upper_span

# 13. Free tail: if cumulative_offset < episode duration, fill with
#     free Viterbi material (no knots).
_render_free_tail(...)

# 14. Convert all degrees + pitch levels to MIDI â†’ Note objects.
# 15. Apply R016 truncation.
# 16. Return sorted notes.
```

---

## 4. Private Functions

### 4.1 _transpose_voice

```python
def _transpose_voice(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    diatonic_steps: int,
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Transpose degrees and pitch levels by diatonic_steps.

    Degrees wrap into [1, 7]. Pitch levels shift linearly.
    """
```

Wrapping: `new_degree = ((deg - 1 + steps) % 7) + 1`.
Pitch levels: `new_pl = pl + steps`.

### 4.2 _slice_lower_to_span

```python
def _slice_lower_to_span(
    skeleton: PairedSkeleton,
    target_span: Fraction,
) -> tuple[tuple[int, ...], tuple[Fraction, ...], tuple[int, ...]]:
    """Slice the lower voice to cover exactly target_span duration.

    If the lower voice is shorter than target_span, use all of it.
    If longer, truncate. Truncated notes have their duration adjusted
    so the total equals target_span.
    """
```

### 4.3 _build_knots

```python
def _build_knots(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    grid: TransformedGrid,
) -> list[EpisodeKnot]:
    """Build solver knots from skeleton degrees at knot positions in the grid.

    Iterates through grid.knot_mask. For each True position, creates an
    EpisodeKnot with the corresponding degree and pitch level from the
    skeleton. Free positions (False) get no knot.

    The knot list always includes the first and last grid positions
    (the solver requires this). If the grid's first/last positions are
    not already knots, they are added.
    """
```

### 4.4 _octave_shift_if_needed

```python
def _octave_shift_if_needed(
    pitch_levels: tuple[int, ...],
    knots: list[EpisodeKnot],
    pl_low: int,
    pl_high: int,
) -> tuple[tuple[int, ...], list[EpisodeKnot]]:
    """Shift all pitch levels by Â±7 (one octave) if any exceed the range.

    Tries shift=0 first (no change). If any pl is outside [pl_low, pl_high],
    tries shift=-7, then shift=+7. Uses the first shift where all pls are
    in range. If no single shift works, uses the shift that minimises the
    number of out-of-range notes (the solver's range constraint handles
    the remaining ones).

    Returns updated pitch_levels and knots with shifted pls.
    """
```

**The planned seed (2026-09-29, duetto Dm/1030).** The live signature carries a fifth argument,
`seed: PlannedSeed | None`. The LEADER passes its pair's planned seed vertical -- its own base
position and the follower's planned opening (`follower_base_pos + lower_pls_t[0]`), oriented by
`ctx.is_above` -- and a placement whose first knot crosses that opening ranks after every one that
does not (`(crossed, out_of_range)`, lexicographic). The seed is the one vertical both lines pin
hard, so no solve can route around a crossing there. Blind to it, the count lifted a bass
leader's inverted head-motif (a tenth, band a seventh) an octave, its A4 over the soprano's
planned F4; the soprano could not be lifted an octave over it inside its tessitura, the seed
stayed crossed and the emit gate refused the piece. The follower and a distinct-body pair pass
None: the follower is seated against the realised leader (`_uncrossed_span_knots`), a consort
may cross. Screened on duetti and inventions, seeds 1000-1039 in D minor, the drawn key and F
(master `de4eef35e`, 240 pieces): Dm/1030 composes (0 errors), one composing piece moved --
duetto Dm/1018 bar 5, 13 of 706 notes, the same geometry: its bass had opened on A4 over the
soprano's F#4 and pushed the soprano to C6 -- and the other 238 are byte-identical. The pair
solve's veto covered the seed too (`solver_pair._crossed_seed_death`). **Since the operator's ruling of
2026-10-07 (L004 as amended: crossing between one player's hands is a cost, keyboards only) nothing here
refuses:** the pair solve prices a crossed or unison vertical, a crossed seed on every path
(`shared_crossing_cost`, `SolverResult.priced`); the certified carriers rank a crossing
(`render_certified_rank`); the emit gate is a report (`render_finalise.episode_texture_faults`); and a rep
no path seats clean takes its best-ranked result (`src/episode/_readme.md`).

### 4.5 _grid_chord_context

```python
def _grid_chord_context(
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
) -> list[frozenset[int]]:
    """Chord-tone context per grid position from the HarmonicGrid.

    v1.2 Phase H item 1 (spec: harmonic_grid.md): each position reads
    the slot sounding at its absolute onset and converts the slot's
    chord pitch classes into frame_key degrees
    (chord_degrees_in_frame), so the solver compares degrees in its
    own frame. Replaces the v1 _harmonic_context_for_repetition
    (per-repetition transposed numerals via CHORD_TONES) — harmony is
    planned, not derived in the renderer.
    """
```

Pitch realisation in `_degrees_to_notes` then applies the grid's
chromatic spelling across BOTH voices together (`spell_lines`, v1.3 item 4) before Note construction; `render_episode` takes the
`harmonic_grid` parameter from the driver.

### 4.6 _render_free_tail

```python
def _render_free_tail(
    episode_onset: Fraction,
    episode_end: Fraction,
    cumulative_offset: Fraction,
    last_upper_result: SolverResult,
    last_lower_result: SolverResult,
    spec: EpisodeSpec,
    pair: GeneratedSubjectPair,
    mode: str,
    metre: tuple[int, int],
    bar_length: Fraction,
) -> RepetitionResult | None:
    """Fill remaining time after the last repetition with free material.

    If cumulative_offset >= episode duration, returns None (no tail).

    Otherwise: builds a rhythm grid covering the remaining time at
    crotchet resolution, with no knots (fully free). The first and last
    positions get knots: first = last note of the last repetition's
    result, last = degree 1 (or 5 if approaching a dominant cadence)
    at the final pitch level.

    Calls solve_episode_voice for leader then follower with
    phrase_position near 1.0 (cadence bonus active).

    Returns a RepetitionResult covering the tail.
    """
```

### 4.6a The pedal tail never closes a figure loop (designed 2026-09-23, before code)

**The fault.** A dominant-preparation episode's free tail over a pedal (`_free_tail_pedal_voices`)
can loop: duetto G/1017 bar 45, invention G/1000 bar 35 on `master`, invention C/1000 bar 35 under
the parked `s/prep-loop2` -- each a `literal_repeat` ERROR (e.g. G5 F5 E5 three times). Where the gap
is static (the tail opens and must close on the same pitch, G5 -> G5 over the pedal), the solver's
own cheapest path IS the loop: the single-voice DP (`solver_path._find_path`) carries only the last
two pitch levels in its state, so a period-3 cell is priced like any other line (G->F->E->G costs
0 + 0 + 1.5 a cycle, each note earning the cadence bonus near the target), and a repeat is vetoed
outright with no neighbour. The parked branch proved the figure TARGETS cannot cure it: four
different figure sequences all SOUNDED the same cell, because a target is a soft pull. **The cure
must reach the solve** (its own diagnosis).

**The rule.** One definition of the hard loop, read by the checker and the solver alike:
`checker.repetition_scan.closes_figure_loop(symbols, period)` -- the stream's LAST `3 x period`
(pitch, duration) symbols are three identical copies of one cell holding more than
`_HARD_OSCILLATION_MAX_DISTINCT` distinct pitches, the loop the hard gate catches at any span. (A
two-pitch oscillation counts only across `_MIN_LOOP_BARS` = 3 bars, which a pedal tail never spans,
and a one-pitch pedal is exempt: both stay the checker's alone.) The DP takes an opt-in flag,
`forbid_figure_loops` (default False, byte-identical everywhere else), and when it is set it VETOES
any candidate that would close such a loop: per predecessor state it reconstructs the path's recent
(pitch level, duration) history along its backpointers -- the beat-octave term's precedent
(`solver_costs_beat._state_at`) -- and per candidate it asks the predicate for every period that fits.
A veto, not a cost: the checker calls the loop an ERROR (E010), so no weight may buy it. The pedal
tail sets the flag; no other solve does, because no other solve has produced the fault.

**Predictions, for the one confirming compose** (duetto G/1017 and the invention seeds 1000-1019 in
C and G, against `master` in this checkout): duetto G/1017's bar-45 loop and invention G/1000's bar-35
loop are gone, with the error count otherwise unchanged; notes move only inside a dominant-prep
episode's pedal tail, and only where the old path closed a loop (a tail that never looped is
byte-identical, since the veto removes no path it chose); no solve dies of the veto (a static gap
over a pedal has many non-looping lines).

**Confirmed, 2026-09-23** (seeds 1 and 1000-1019, invention C / duetto G / sinfonia C, plus invention
G/1000; before = `master` `a3f55800a`, the same checkout). Every prediction held: 4 of 40,800 notes
moved, the two that closed each loop -- duetto G/1017 bar 45 (F#4 E4 -> E4 F#4) and invention G/1000
bar 35 (D5 C5 -> C5 A4) -- and every other piece is byte-identical. Error-clean: duetto 21 of 21
(`master` 20), invention 19 of 19 (`master` 18 of 19 with G/1000), sinfonia 21 of 21. The veto is
the checker's own predicate, `checker.repetition_scan.closes_figure_loop`; the parked `s/prep-loop2`
figure-exclusion attempt is superseded.

**What the veto does not cure -- blind Bob on both pedal tails, 2026-09-23 (OWED design).** Both pieces
NOT FIT, and at the pedal for the same reason: the line CIRCLES. Duetto G/1017 bar 45: *"G4-F#4-E4-F#4
on beats 2 and 3 is repeated literally ... neither a proper trill nor a line with somewhere to go"*;
invention G/1000 bar 35: sixteen semiquavers *"penned inside a minor third ... the line churns in place
and then simply stops churning"*, under a ceiling (D5) the piece had long exceeded. The veto removed
the third literal copy, which is all the checker's rule asks; the circling is upstream of it. **The
root is the tail's STATIC GAP:** its two knots are the same pitch (the tail opens on the last note of
the repetitions and closes on the arrival pitch, `render_free_tail_prep`), so every cheap line over it
turns in place, whatever figures tile it. The cure is the parked branch's second option, an AUTHORED,
directed shape for a pedal tail -- a sweep toward the cadence, the dominant held and resolved -- with
the corpus's own pre-cadential pedals as its measure. It is design work for the dominant-prep episode,
homed here and not filed.

### 4.7 _compute_pl_range

```python
def _compute_pl_range(
    spec: EpisodeSpec,
    voice: int,
    repetition: int,
    pair: GeneratedSubjectPair,
) -> tuple[int, int]:
    """Compute pitch-level range for a voice at a given repetition.

    Uses harmony.compute_diatonic_bounds with the instrument range
    from spec.register[voice] and the transposed opening degree.
    """
```

### 4.8 _degrees_to_notes

```python
def _degrees_to_notes(
    results: list[RepetitionResult],
    spec: EpisodeSpec,
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
    episode_end: Fraction,
) -> list[Note]:
    """Convert all repetition results to Note objects with MIDI pitches.

    This is the ONLY place in the episode pipeline where MIDI appears.

    For each repetition result, for each voice:
    1. Compute opening MIDI from spec.octaves[voice][0] +
       transposition-derived octave offset.
    2. Walk pitch levels: midi = opening_midi + pl_to_semitones(pl, mode).
    3. Build Note(pitch=midi, onset=..., duration=..., voice=..., degree=...).

    Apply R016: truncate notes extending beyond episode_end. Drop notes
    starting at or after episode_end.
    """
```

---

## 5. Voice Exchange

The PLAN decides the exchange, and the renderer executes it. `EpisodeSpec.exchange_at` is the
repetition index at which the voices swap material (`None`: no exchange), and
`EpisodeSpec.exchange_interval` the interval of a planned invertible exchange (the exhibition
ledger's panel, `fingerprints_w2_devices.md` §4.1). The episode context reads `exchange_at`, and
`None` becomes the repetition count, so no repetition reaches it
(`episode_renderer._build_episode_context`).

Implementation: each repetition resolves its roles in `render_repetition_frame._build_rep_frame`.
A repetition `r < exchange_at` is led by `spec.lead_voice`; from `exchange_at` on, the other voice of
the planned pair (`ctx.pair_other`) leads, and the follower is always the leader's partner. The
repetitions run as one continuous loop, so the first exchanged repetition reads its predecessor's
result as prior context (§6). A dominant-preparation pedal repetition may swap the roles again so
that the pedal rides the bass.

---

## 6. Cross-Repetition Continuity

The solver for repetition `r+1` does not automatically see repetition
`r`'s output. To provide continuity:

- The first knot of repetition `r+1` is pinned (from the transposed
  skeleton). The solver's step_cost and leap_recovery between the last
  note of `r` and the first note of `r+1` are NOT computed across the
  boundary (each repetition is an independent solver call).

- However, the `pl_low`/`pl_high` range is consistent across repetitions
  (same voice, same instrument), so register continuity is maintained.
  [2026-09-22: FALSE — #0414 (open) measures the incoming repetition placed
  ONE OCTAVE off: 25 of 49 rep joints of ≥ 9 st (51%) would overlap the
  outgoing unit if the incoming figure moved one octave. Each rep picks its
  own octave; see #0414 § "The root" and `fingerprints_w5_register.md` §8.
  The repair at the rep joint is ruled (`algorithmic_fingerprints.md` §5.1
  item 12), not built.]

- If the first knot of `r+1` produces a large interval from the last
  note of `r`, that is an expected consequence of sequential transposition.
  Bach's episodes have these jumps at repetition boundaries. They are
  not faults.

Future refinement: pass the last 2 notes of repetition `r` as
`prior_context` to the solver for `r+1`, allowing step_cost and
leap_recovery to apply across the boundary. Not required for v1.

---

## 7. Tests

### 7.1 Integration

#### `test_render_episode_produces_notes`

```python
spec = make_test_episode_spec()  # helper
notes = render_episode(
    spec=spec, pair=pair, scoring=scoring,
    bar_length=Fraction(1), mode="major", metre=(4, 4),
)
assert len(notes) > 0
assert all(isinstance(n, Note) for n in notes)
```

#### `test_render_episode_two_voices`

```python
notes = render_episode(...)
voices = {n.voice for n in notes}
assert voices == {0, 1}
```

#### `test_render_episode_fills_time`

```python
notes = render_episode(...)
bl = Fraction(1)
ep_start = (spec.start_bar - 1) * bl
ep_end = ep_start + spec.bars * bl
# Every bar has at least one note.
for bar in range(spec.bars):
    bar_onset = ep_start + bar * bl
    bar_notes = [n for n in notes if bar_onset <= n.onset < bar_onset + bl]
    assert len(bar_notes) > 0, f"No notes in bar {bar + 1}"
```

#### `test_render_episode_r016_truncation`

```python
notes = render_episode(...)
ep_end = (spec.start_bar - 1 + spec.bars) * Fraction(1)
for n in notes:
    assert n.onset < ep_end
    assert n.onset + n.duration <= ep_end
```

#### `test_render_episode_midi_in_range`

```python
notes = render_episode(...)
for n in notes:
    lo, hi = spec.register[n.voice]
    assert lo <= n.pitch <= hi, (
        f"Voice {n.voice} pitch {n.pitch} outside [{lo}, {hi}]"
    )
```

#### `test_render_episode_no_parallel_fifths`

```python
from checker.piece_checker_parallels import find_pair_parallels
notes = render_episode(...)
# Split into voice 0 and voice 1, check for parallel faults.
v0 = [n for n in notes if n.voice == 0]
v1 = [n for n in notes if n.voice == 1]
# The shared D013 authority over the realised pair.
assert not find_pair_parallels(a_notes=v0, b_notes=v1)
```

#### `test_render_episode_cost_finite`

```python
# The solver must not fall back to INF-cost paths.
# Verify by checking the cost_breakdown in the results.
# (This requires exposing total_cost from RepetitionResult,
# which render_episode can log or return as metadata.)
notes = render_episode(...)
assert len(notes) > 0  # at minimum, a path was found
```

### 7.2 Transposition

#### `test_transpose_voice_wraps`

```python
degs = (6, 7, 1)
pls = (5, 6, 0)
new_degs, new_pls = _transpose_voice(degs, pls, diatonic_steps=2)
# 6+2=8 â†’ wraps to 1. 7+2=9 â†’ wraps to 2. 1+2=3.
assert new_degs == (1, 2, 3)
assert new_pls == (7, 8, 2)
```

#### `test_transpose_voice_negative`

```python
degs = (2, 3, 4)
pls = (1, 2, 3)
new_degs, new_pls = _transpose_voice(degs, pls, diatonic_steps=-2)
# 2-2=0 â†’ wraps to 7. 3-2=1. 4-2=2.
assert new_degs == (7, 1, 2)
assert new_pls == (-1, 0, 1)
```

### 7.3 Knot Building

#### `test_build_knots_from_grid`

```python
grid = TransformedGrid(
    positions=(
        (Fraction(0), Fraction(1, 4)),
        (Fraction(1, 4), Fraction(1, 8)),
        (Fraction(3, 8), Fraction(1, 8)),
        (Fraction(1, 2), Fraction(1, 4)),
    ),
    knot_mask=(True, True, False, True),
    transform_name="diminish_one",
)
degs = (1, 5, 4, 3)  # but only 3 knots (position 2 is free)
pls = (0, -3, -4, -5)
# The function maps knot positions to the skeleton sequence.
# 3 True positions â†’ 3 knots. The 4th degree is unused because
# position 2 (False) consumed it.
# Actually: the skeleton has 3 notes (since 1 was split into 2 grid
# positions). The degrees correspond to the original skeleton notes:
# note 0 â†’ pos 0, note 1 â†’ pos 1 (split, first half), note 2 â†’ pos 3.
# Knots: onset=0 pl=0, onset=1/4 pl=-3, onset=1/2 pl=-4.
knots = _build_knots(degs[:3], pls[:3], grid)
assert len(knots) >= 2  # at least first and last
assert knots[0].onset == Fraction(0)
assert knots[-1].onset == Fraction(1, 2)
```

### 7.4 Octave Shift

#### `test_octave_shift_down`

```python
pls = (0, 1, 2, 3, 4, 5, 6, 7, 8)
knots = [EpisodeKnot(Fraction(0), 1, 0), EpisodeKnot(Fraction(2), 2, 8)]
new_pls, new_knots = _octave_shift_if_needed(pls, knots, pl_low=-7, pl_high=5)
# pl=8 is out of range. Shift by -7: pls become (-7, -6, ..., 1).
# All in [-7, 5]. Shift applied.
assert max(new_pls) <= 5
assert new_knots[-1].pitch_level == 8 - 7
```

#### `test_octave_shift_not_needed`

```python
pls = (0, 1, 2, -1)
knots = [EpisodeKnot(Fraction(0), 1, 0), EpisodeKnot(Fraction(3, 4), 7, -1)]
new_pls, new_knots = _octave_shift_if_needed(pls, knots, pl_low=-7, pl_high=7)
assert new_pls == pls  # no shift needed
```

### 7.5 Free Tail

#### `test_free_tail_when_shortfall`

```python
# Episode of 3 bars. Skeleton total_duration = 3/4.
# 3 repetitions Ã— 3/4 = 9/4. Episode duration = 3 bars Ã— 1 = 3.
# Shortfall = 3 - 9/4 = 3/4.
# Free tail should cover 3/4 of a whole note.
# Verify _render_free_tail returns a result covering that span.
# (Tested indirectly via test_render_episode_fills_time.)
```

#### `test_no_free_tail_when_exact`

```python
# Episode of 3 bars. Skeleton total_duration = 1.
# 3 repetitions Ã— 1 = 3. Episode duration = 3.
# No shortfall. _render_free_tail returns None.
```

### 7.6 Voice Exchange

> (2026-12-07) The two sketches below date from the bar-count rule §5 replaced; the exchange is now
> keyed by `EpisodeSpec.exchange_at`, so a current test sets that field (an exchanged episode, and
> one with `exchange_at=None`) rather than the bar count. The live tests are
> `tests/episode_renderer_test.py` and `tests/episode_renderer_solo_test.py`.

#### `test_voice_exchange_long_episode`

```python
# Episode of 4 bars. Lead voice should switch at bar 3.
spec = make_test_episode_spec(bars=4)
notes = render_episode(...)
# Verify that voice 0 and voice 1 each carry recognisable skeleton
# material in different halves. (Difficult to test precisely;
# verify that both voices have notes in both halves as a proxy.)
first_half_end = (spec.start_bar - 1 + 2) * Fraction(1)
v0_first = [n for n in notes if n.voice == 0 and n.onset < first_half_end]
v1_second = [n for n in notes if n.voice == 1 and n.onset >= first_half_end]
assert len(v0_first) > 0
assert len(v1_second) > 0
```

#### `test_no_voice_exchange_short_episode`

```python
# Episode of 2 bars. No voice exchange.
spec = make_test_episode_spec(bars=2)
# Verify lead_voice is consistent throughout.
# (Implicit: the renderer doesn't split for bars < 4.)
notes = render_episode(...)
assert len(notes) > 0
```

---

## 8. Deleted Functions

The following functions from the old episode_renderer are deleted:

| Function | Reason |
|---|---|
| `fill_weak_beats` | Replaced by episode_solver free positions |
| `find_parallels` | Solver HC3 prevents parallels among the positions ONE voice solves; the realised-pitch repair (below) covers the rest |
| `find_hidden_fifths` | Solver's direct_perfect_cost handles this |
| `substitute_passing_tone` | No post-hoc substitution needed |
| `transpose_fragment` (old) | Replaced by `_transpose_voice` |

The solver prevents faults during generation rather than fixing them
after. HC3 is necessary but not sufficient: it samples parallels
attack-by-attack, in the `%7` degree domain, against a RESAMPLED partner,
so it cannot see a common offset where one voice attacks while the other
sustains, nor a rep's trailing diminution figure into the next rep's
pinned opening. Phase-F diminution decorates BOTH voices, and the union of
their sub-beat attacks creates exactly those offsets (#0023). The renderer
therefore re-checks the realised two-voice surface AT SOURCE with the
shared `find_pair_parallels` (checker/piece_checker, the same authority
`check_piece` uses) and, where a repetition, a rep boundary, or the
directed FREE TAIL realises a D013 parallel, falls that span back to the
plain skeleton (diminution suppressed) only when that strictly reduces the
realised parallels -- a clean repetition is byte-identical, no post-hoc
pitch substitution, no RNG (A005). This is prevention at source
(D008/D010), not a `fix_*` pass over a finished surface.

---

## 9. File Dependencies

```
src/episode/                # 89 modules; the map is src/episode/_readme.md
    episode_renderer.py     # this spec: the facade (cascade_episode, finalise_episode, render_episode)
    render_*.py             # the realisation: grids, knots, seams, repetitions, free tail, finalise
    episode_solver.py       # spec: episode_solver.md (with its solver_*.py siblings)
    rhythm_transform.py     # spec: rhythm_transform.md (with its rhythm_transform_*.py siblings)
    episode_planner.py      # spec: episode_planner_v2.md

common/domain_plan.py       # EpisodeSpec (re-exported by common/domain.py)
common/domain_skeleton.py   # PairedSkeleton
data/episode/
    solver_config.yaml
    rhythm_transforms.yaml

tests/
    episode_renderer_test.py
    episode_renderer_solo_test.py
```

