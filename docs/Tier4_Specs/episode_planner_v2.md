# Spec: episode_planner.py (rewrite)

**Responsibility:** Plan episodes filling every gap between entries and
cadences. Extracts paired skeletons from the Kopfmotiv+CS, determines
sequential transposition, fragmentation schedule, rhythm transforms,
and voice assignment.

**Supersedes:** previous `episode_planner.md` (cell-based fragment
extraction, imitation offset). The old spec's gap-finding and key-
distance logic is retained; the fragment model is replaced entirely.

**Files:** `src/episode/episode_planner.py` (the facade: `plan_episodes`) and its family
`episode_planner_{build,gaps,material,octaves,offset,register,schedule,skeleton,transposition,zone}.py`
(e.g. `extract_paired_skeleton` in `episode_planner_skeleton.py`, `transposition_for` in
`episode_planner_transposition.py`, `_compute_fragmentation_schedule` in `episode_planner_schedule.py`).

**Depends on:** `common.domain`, `theory.harmony` (`parse_key`),
`theory.metre`, `episode.rhythm_transform`.

---

## 1. Revised EpisodeSpec

`EpisodeSpec` lives in `common/domain_plan.py` (re-exported by `common.domain`); that file is
the authority for its fields and their comments. Its required fields:

```python
@dataclass(frozen=True)
class EpisodeSpec:
    start_bar:              int
    bars:                   int
    from_key:               str
    to_key:                 str
    lead_voice:             int
    follower_voice:         int                          # the lead's companion (S3.2)
    skeleton:               PairedSkeleton
    transposition_interval: int                          # signed diatonic steps per repetition
    repetition_count:       int
    fragmentation_schedule: tuple[int, ...]              # per repetition: skeleton notes to use
    transform_schedule:     tuple[str, ...]              # per repetition: leader transform name
    follower_transform_schedule: tuple[str, ...]         # per repetition: follower transform name
    register:               dict[int, tuple[int, int]]   # voice_index -> (min_midi, max_midi)
    opening_octave:         dict[int, int]               # voice_index -> opening octave
```

followed by defaulted fields: `pl_offset`, `exchange_at`, `exchange_interval`,
`pseudo_third_voice`, `start_offset`, `implied_polyphony`, `target_pitch_level`,
`harmonic_progression`, `device`, `sequence_step`, `root_pin`, `material`, `laps`, `returns`.
`__post_init__` asserts `follower_voice != lead_voice`; `pair_other(voice)` returns the other
member of the planned pair.

The original rewrite removed `fragment_degrees`, `fragment_durations`, `imitation_offset` and
`transposition_per_bar`, and added `skeleton`, `transposition_interval`, `repetition_count`,
`fragmentation_schedule` and `transform_schedule`.

### PairedSkeleton

Frozen dataclass in `common/domain_skeleton.py` (re-exported by `common.domain_plan` and
`common.domain`):

```python
@dataclass(frozen=True)
class PairedSkeleton:
    """Two-voice structural skeleton for episode sequencing."""
    upper_degrees: tuple[int, ...]
    upper_durations: tuple[Fraction, ...]
    upper_pitch_levels: tuple[int, ...]
    lower_degrees: tuple[int, ...]
    lower_durations: tuple[Fraction, ...]
    lower_pitch_levels: tuple[int, ...]
    total_duration: Fraction               # time span of one full statement
    source: str                            # "kopfmotiv" | "kadenz" | "fortspinnung" | "inverted_kopfmotiv"
    lower_onset_offset: Fraction           # temporal displacement of lower voice from upper
```

`lower_onset_offset` is computed at extraction time by
`_best_rhythmic_offset`: tests every metric subdivision (half-beat,
beat, ...) up to half the skeleton duration and picks the offset that
minimises shared onsets between the upper and offset-lower attack
patterns.  This ensures the two voices have maximal rhythmic
independence — the standard baroque imitation stagger.

---

## 2. Skeleton Extraction

### 2.1 extract_paired_skeleton

```python
def extract_paired_skeleton(
    pair: GeneratedSubjectPair,
    source: str,
) -> PairedSkeleton:
    """Extract a paired skeleton from the subject+CS at a zone boundary.

    source: "kopfmotiv" | "kadenz" | "fortspinnung" | "inverted_kopfmotiv"

    For "kopfmotiv": uses degrees[0:zones.kopfmotiv_end] and the
    concurrent CS degrees covering the same time span.

    For "kadenz": uses degrees[zones.fortspinnung_end:zones.kadenz_end]
    and concurrent CS.

    For "fortspinnung": uses degrees[zones.kopfmotiv_end:zones.fortspinnung_end]
    and concurrent CS.

    For "inverted_kopfmotiv": extracts the kopfmotiv skeleton, then
    negates all pitch levels in both voices (melodic inversion).

    The concurrent CS is the CS notes sounding in the subject zone's
    time span, clipped to it.
    """
```

Algorithm:

1. Determine note index range from `pair.zones` and `source`.
2. Extract subject degrees, durations, and pitch_levels for that range.
3. Compute the time span: `sum(subject_durations[start:end])`.
4. Clip the CS to that time span (`episode_planner_zone._zone_cs_span`, onsets from
   `metre.build_onset_list`): every CS note overlapping the span, its duration clipped to it,
   so a note straddling a zone boundary is the last note of one zone and the first of the
   next. `_zone_viable` counts the same clipped notes.
5. Take the CS pitch levels from the pair's OWN `cs1_pitch_levels` for those notes, rebased
   so the first is 0 -- exactly as the subject line keeps its own. Never rebuild them from the
   degrees: `compute_pitch_levels` takes the shortest diatonic path and turns every leap of a
   fifth or wider round (a rising sixth into a falling third), so the episode's CS would not be
   the certified countersubject's contour, nor its vertical against the subject (O4, 2026-09-24).
6. For "inverted_kopfmotiv": negate all pitch levels in both voices.
7. Return PairedSkeleton.

**Known defect, measured 2026-09-29, NOT fixed (the dm1030-crossing lane; root cause here).** Step 6
negates the pitch levels and leaves the DEGREES as the uninverted line's, so an inverted skeleton
breaks the invariant every reader assumes: degree `i` is `wrap(degree_0 + pl_i)` (a transposition
moves degrees and keeps levels, `render_grids_pitch._transpose_voice`; the realised pitch is read
from the levels). Duetto Dm/1030's inverted head-motif reads degrees (5, 5, 6, 7) against levels
(0, -7, -8, -9), which sound degrees 5, 5, 4, 3. The readers that take the degree as the pitch's:
`render_knots_context.chord_resolving_tail` (an extended grid's tail knot steps from the stale last
degree to the nearest chord degree and moves the LEVEL by the same step, so the tail sounds a
different degree than the chord tone it chose -- duetto Dm/1003 bar 6: it chose degree 1 and
sounds degree 4), `render_knots_complete.complete_understated_slots` (a follower knot's degree
decides whether the slot's root/third is already covered), the figure selector's chord snap and
anti-planing mirror (`figure_select_geometry._degree_of_pl` from a knot's degree) and the refusal
messages (`render_refusal`). The upright zones never have the fault: all 7069 subject and
countersubject lines of the committed subject library satisfy the invariant. No other skeleton
transform breaks it either: the rhythm transforms (original, diminish, augment) change durations
only, fragmentation and the lower line's slice keep a prefix, a transposition moves degrees and
keeps levels, and the octave shifts move levels by whole octaves. This path has no retrograde.
Measured on duetti and inventions, seeds 1000-1039 in D minor, the drawn key and F (master
`1f2bd51e9`), every transform attempt counted: 281 tail-knot choices, in 122 of the 240 pieces,
take a different target with the true degree. Measured again on duetti and inventions, seeds
1000-1019 in D, D minor, A minor and C (master `84b1672fe`, 146 composed pieces): 190 tail choices,
in 77 pieces, aim at the wrong note, and the stale choices sound a chord tone of their slot only 24
times in 190.

**The cure was built and screened, and it is REFUSED under E011 (2026-09-30, the tail-degrees
lane).** The cure is at step 6: read the inverted lines' degrees from their negated levels
(`wrap(degree_0 + level)`) and assert the invariant in `PairedSkeleton`. It corrects every tail
(each then sounds a chord tone of its slot). On the second screen population it moved 128 pieces
and 12.5% of all notes, with no new checker error and the same 14 seeds refused before and after.
That figure is not the cure's reach. The certified carriers (the exchange, the plain arpeggio, the
compound carrier) read a skeleton's degrees only for the first one and for the HASH TOKEN that
seeds their rhythm draw (`render_certified_exchange._slice_token` hashes the whole degree tuple).
So correcting the degrees re-draws the carriers' rhythm, neither better nor worse, and it would
re-draw approved pieces too. 85% of the moved notes lie in inverted repetitions a carrier realises
both before and after. A further 13% lie in 211 repetitions whose realising path flipped between
carrier and solver because of that re-draw. No upright repetition moved at all. The cure's own
reach, the repetitions the solver realises in both runs, is 110 notes (0.1%), and 1.76% at most
even if every flipped repetition is counted. Most of the 190 stale targets fall in back-off attempts
the renderer discards, or in the flipped repetitions. The fault was measured, not heard, so E011's
2% bar applies and the defect stays recorded, NOT fixed.

**Reopen it** when a listener names a tail that aims at a chord tone and lands off it. Until then, a
new reader of a skeleton degree past the first must read `wrap(degree_0 + level)`, never the stored
degree. **Design note for whoever reopens it:** in the SAME change as the degree fix, decouple the
carriers' rhythm seed from the skeleton degrees. The token should hash what the draw is FOR, not
the degree tuple. Then the re-draw happens once, on purpose, and Bob judges it. A degree fix alone
re-draws every inverted carrier repetition as a side effect. Keeping the old token by hashing the
stale degrees would carry the wrong representation just to preserve bytes. Both are forbidden
routes. The screen's measuring harness (tail choices given versus true, and the attribution of moved
notes to realising paths) is described here so it can be rebuilt. It wraps
`render_repetition_lines._leader_tail_knot` and `_prepare_follower`. It attributes each moved note
through the `.trace`'s `L2e Episode bar ... (rep r, <source> skeleton, ..., span a-b): realised by
<path>` lines.

**Duetto Dm/1030, composed since the dm1030-crossing fix (2026-09-30), and NOT fit for audition.**
The fix (`episode_renderer_v2.md` section 4.4, the planned seed) turned its refusal into a piece.
Bob's blind read refused it, and every fault he named belongs to a class that other pieces already
show, not to the fix. Episodes fuse both hands into one chord. The hands collide at bars 43-44.
Parallel octaves at the final cadence, bar 45. Bars 30 = 26 and 34 = 3. The same reads released the
fix itself: in duetto Dm/1018 bar 5 the left hand no longer leaps F2 to A4 into the right hand's
octave, and no new fault outranks the old top one. Dm/1030 is not delivered.

Asserts:
- `len(upper_degrees) >= 2`
- `len(lower_degrees) >= 2`
- `total_duration > 0`

### 2.2 extract_all_skeletons

```python
def extract_all_skeletons(
    pair: GeneratedSubjectPair,
) -> dict[str, PairedSkeleton]:
    """Extract all available skeletons from the pair.

    Returns a dict keyed by source name, including each of "kopfmotiv",
    "kadenz", "fortspinnung", "inverted_kopfmotiv" whose zone produces a
    viable skeleton (>= 2 notes each voice). At least one is always
    present (asserted); no single source is required.
    """
```

#0033: kopfmotiv is NOT guaranteed viable. A fast gesture head can leave its
zone with < 2 CS notes (a single sustained CS note spans the head), making
only that zone unviable while fortspinnung stays viable. The extractor asserts
">= 1 viable skeleton", not "kopfmotiv viable"; selection (§3.1 step 2) falls
back to whatever is available.

---

## 3. Sequence Planning

### 3.1 plan_episodes

```python
def plan_episodes(
    entries: list[EntrySpec],
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    pair: GeneratedSubjectPair,
    voice_count: int,
    total_bars: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    scope: str,
    development: DevelopmentPlan,
    recap_bar: int,
    ledger: ExhibitionLedger | None = None,
    schedule: DeviceSchedule | None = None,
) -> list[EpisodeSpec]:
```

Gap-finding logic is **unchanged**: find contiguous bar ranges not covered by any EntrySpec or
CadenceSpec. What changed (fingerprints W1) is that **one gap is one walked BLOCK**: the
development's walk gave every panel its own `panel_start` entry, so a ground block's trailing link
and the panel after it are always two gaps, each realising one device.
`split_gaps_at_journeys` stays as a GUARD -- with every arrival on a block boundary it never cuts
-- rather than as the mechanism.

For each gap:

1. **Determine keys**: `from_key` from key_journey at gap start,
   `to_key` at gap end (same logic as old spec).

1b. **Name the device**: `development.device_at_gap(gap_start=, recap_bar=)` -- `link` inside a
   ground block, `dominant_prep` after the peroration, else the panel's own device. Stamped on
   `EpisodeSpec.device`, and it drives steps 2, 7 and the exchange.

2. **Select skeleton BY DEVICE** (`episode_planner_material.skeleton_for`): a PANEL spins the
   subject's tail (`kadenz`, `fortspinnung`, ...) -- a sequence runs on fortspinnung, which is
   what the zone is named for; a LINK after an INVERSION entry stays with the inverted material;
   every other link, a `D.solo` and the preparation answer the HEAD with the head. Each list falls
   through to what the pair actually yields, which is a CAPABILITY (a one-bar subject has no tail
   zone) -- #0033: kopfmotiv may be unavailable and the list then reaches fortspinnung rather than
   aborting. The retired `_SKELETON_CYCLE` rotated the source by the episode INDEX, which is a
   clock (L028) and a rotation no listener can account for.

3. **Compute transposition interval**: `transposition_for(from_key, to_key, bars)` — same algorithm as old spec (§3.4 below).

4. **Compute repetition count**:
   ```python
   base_dur = skeleton.total_duration
   n_reps = max(1, round(bars * bar_length / base_dur))
   ```
   Adjust if augmentation is planned (augmented repetitions consume
   `2 * base_dur`).
   *(Current: `episode_planner_build._fill_schedule` floors whole statement spans, applies the
   drift and prep caps, and descends while `_max_planned` exceeds the gap; its transforms come
   from `episode_planner_schedule.admitted_transforms`, so a two-voice texture plans no augment
   at all -- see §4.)*

5. **Compute fragmentation schedule**: a tuple of `n_reps` integers,
   each the number of upper skeleton notes to use for that
   repetition.

   Rules:
   - First repetition: full skeleton (`len(skeleton.upper_degrees)`).
   - Middle repetitions: full skeleton.
   - Last 1-2 repetitions (if n_reps >= 3): fragment to first
     `max(2, len // 2, _min_upper_for_lower_two(skeleton))` notes. Creates
     acceleration toward cadence; the third term keeps at least two lower-voice
     notes inside the fragment's span, so the solver never meets a one-note lower line.
   - If n_reps >= 4 and scope is "extended": penultimate repetition
     may use full skeleton (for augmentation — broader rhythm needs
     more notes to fill time).
   - Tension acceleration: at an episode tension `>= FRAGMENTATION_TENSION_THRESHOLD`
     (0.6, `episode_planner_schedule.py`) and n_reps >= 2, every repetition after the
     first is fragmented. This rule is checked before the n_reps == 2 and n_reps >= 3 rules.

6. **Compute transform schedule**: a tuple of `n_reps` transform
   names, selected by `rhythm_transform.select_transform` per
   repetition.

7. **Lead voice**: the hand-off, `episode_planner_material.planned_pair` (S3.2): the part
   that did NOT lead the preceding entry, and its companion as the follower.

8. **Register and octaves**: same logic as old spec — derive from
   `arc_planner.register_target` and `entry_planner.assign_octaves`.
   Octaves are assigned for the full skeleton; the renderer uses
   `fragmentation_schedule[r]` to slice them per repetition.
   *(Corrected 2026-09-15: the planner calls neither. The register comes from
   `episode_planner_register._compute_register` and the octaves from
   `episode_planner_octaves._compute_octaves`, both called from `episode_planner_build.py`. The
   register derivation (tension interpolation, the `_PROXIMITY_GAP_MAX` coupling, the #0325
   `_MIN_VOICE_GAP` non-overlap floor) is described in `episode_planner.md` step 7, whose banner
   marks it current.)*

9. **Assemble EpisodeSpec**.

Zero-bar gaps produce no episode. One-bar gaps produce
`repetition_count=1`, `fragmentation_schedule=(len_km,)`,
`transform_schedule=("original",)`.

### 3.2 skeleton_for (`episode_planner_material`); the lead and follower (`common.imitative_parts`)

```python
def preference_for(*, device: str, seams: GapSeams) -> tuple[str, ...]
def skeleton_for(*, device, skeletons, previous_entry: EntrySpec | None, next_entry: EntrySpec | None) -> PairedSkeleton
def planned_pair(*, formation: Formation, previous_entry: EntrySpec | None) -> tuple[int, int]   # (lead, follower)
def episode_lead(formation: Formation, previous_lead: int | None) -> int      # common.imitative_parts
def companion(formation: Formation, lead: int) -> int                           # common.imitative_parts
```

`skeleton_for` returns the first VIABLE source of the gap's preference list (S3.1 step 2) --
chosen by the gap's two SEAMS since S2b (2026-09-19), the walked device deciding only when
neither seam is marked (`fingerprints_w1_form.md` S4.8). `previous_entry` and `next_entry` are the
hook W6's countersubject-led sources will condition on.
The LEAD is the part that did NOT lead the entry this episode answers -- the hand-off, which is what
makes an episode answer its statement instead of continuing it: the formation's foundation, unless
the foundation led that entry, then its first part (the foundation with no preceding entry). It
replaced `layout.bass if gap_idx % 2 == 0 else layout.top`, a parity on the gap's position in a
list (W1's hand-off, rank-read off the dense layout until the parts core's K10). The FOLLOWER is the
lead's companion (the foundation beside the first part, else the first part); `planned_pair` reads
both off the scoring's formation (a scoring with none is refused by name), planned once as
`EpisodeSpec.follower_voice`: the register events, the render and the device recovery read it
(nvoice_parts.md S10.6 item 122). The exchange's ambitus check (`voice_exchange_viable`) orders the
planned pair by `Formation.partner_side` -- the key motive to the lower member's band, the
countersubject to the upper's (item 123).

### 3.3 compute_fragmentation_schedule

```python
def _compute_fragmentation_schedule(
    skeleton: PairedSkeleton,
    repetition_count: int,
    scope: str,
    tension: float = 0.0,
) -> tuple[int, ...]:
```

Returns one integer per repetition: the number of upper skeleton
notes to use. Implements the rules from §3.1 step 5, including the
tension acceleration (`episode_planner_build._schedules` passes the episode's tension).

### 3.4 transposition_for

```python
def transposition_for(
    from_key: str,
    to_key: str,
    bars: int,
) -> int:
```

1. `d = key_distance(from_key, to_key)`.
2. If `d == 0`: return `0`. A same-key gap stays in place; its motion comes from the moving
   local harmony under it. (The old spec's `d == 0 -> +1` clamp made every same-key episode
   climb a step per repetition and walk out of its register over a long gap; it is retired.)
3. `raw = round(d / bars)`.
4. If `raw == 0`: return `+1` if `d > 0` else `-1`, so a slow modulation still takes one
   real step toward its target.
5. If `abs(raw) in {4, 5}`: return `-4` (circle of fifths).
6. Otherwise return `raw`.

Asserts `bars >= 1`.

### 3.5 key_distance

```python
def _key_distance(from_key: str, to_key: str) -> int:
```

Signed diatonic distance between two keys. Positive = ascending on
the circle of fifths. Uses the root pitch classes from
`harmony.parse_key`.

---

## 4. Duration Accounting

> **Current (2026-09-23).** The pseudo-code below is the original design. What ships: every
> episode ends in a directed free run-on (operator ruling on #0499), and the count is sized
> against `episode_planner_schedule._max_planned` -- one statement span per repetition, two
> under an augment -- so the statements never overrun. A transform is admitted only where the
> path that realises the repetition SOUNDS it (`admitted_transforms`): in a two-voice texture a
> certified carrier takes every non-prep repetition in ONE span whatever its transform, so an
> augment there was charged two spans, sounded almost never, and the unconsumed span became a
> run-on long enough to loop (`literal_repeat`). A two-voice texture therefore schedules no
> augment, and the charge equals the carried advance exactly.

The episode planner must verify that the planned repetitions fill the
available bars. After computing `repetition_count`, `fragmentation_schedule`,
and `transform_schedule`:

```python
total_planned = Fraction(0)
for r in range(repetition_count):
    n_notes = fragmentation_schedule[r]
    used_durs = skeleton.upper_durations[:n_notes]
    if transform_schedule[r] starts with "augment":
        total_planned += sum(used_durs) * 2
    else:
        total_planned += sum(used_durs)
available = bars * bar_length
shortfall = available - total_planned
```

If `shortfall > 0`: the last repetition's free Viterbi tail covers it
(no additional planning needed — the renderer extends the rhythm grid).

If `shortfall < 0`: reduce `repetition_count` by 1 and recompute. This
handles cases where augmentation makes the plan too long.

Assert: `total_planned <= available` after adjustment.

---

## 5. Tests

> **The test plan of the original rewrite.** The `test_*` names below were the design's plan;
> the repository's tests use `check_*` names and cover this module in
> `tests/episode_zone_cs_test.py` (the zone's CS span, its levels and viability, the inverted
> zone), `tests/episode_planner_form_test.py` (`check_skeletons_tolerate_unviable_kopfmotiv`,
> `check_extract_skeletons_asserts_when_none_viable`, the register recovery),
> `tests/episode_planned_pair_test.py` (the hand-off lead and its follower, the exchange's
> orientation) and `tests/episode_transposition_test.py` (the per-unit sequence step).
> Two of the planned tests describe retired rules: `test_plan_episodes_alternates_skeletons`
> (the source is now chosen by the gap's seams and device, §3.1 step 2) and
> `test_plan_episodes_lead_voice_alternates` (the lead is now the hand-off, §3.2).

### 5.1 Skeleton Extraction

#### `test_extract_kopfmotiv_skeleton`

```python
pair = make_test_pair()  # helper that builds a GeneratedSubjectPair
skeleton = extract_paired_skeleton(pair=pair, source="kopfmotiv")
km_end = pair.zones.kopfmotiv_end
assert len(skeleton.upper_degrees) == km_end
assert len(skeleton.upper_durations) == km_end
assert len(skeleton.lower_degrees) >= 2
assert skeleton.total_duration > Fraction(0)
assert skeleton.source == "kopfmotiv"
```

#### `test_extract_inverted_kopfmotiv`

```python
skeleton_orig = extract_paired_skeleton(pair=pair, source="kopfmotiv")
skeleton_inv = extract_paired_skeleton(pair=pair, source="inverted_kopfmotiv")
# Pitch levels are negated.
for orig_pl, inv_pl in zip(skeleton_orig.upper_pitch_levels, skeleton_inv.upper_pitch_levels):
    assert inv_pl == -orig_pl
```

#### `test_extract_all_includes_kopfmotiv`

```python
skeletons = extract_all_skeletons(pair=pair)
assert "kopfmotiv" in skeletons
```

#### `test_extract_kadenz_viable`

```python
# Only included if kadenz zone has >= 2 notes in both voices.
skeletons = extract_all_skeletons(pair=pair)
if "kadenz" in skeletons:
    assert len(skeletons["kadenz"].upper_degrees) >= 2
    assert len(skeletons["kadenz"].lower_degrees) >= 2
```

#### `test_extract_skeleton_cs_concurrent`

```python
# CS degrees must cover the same time span as the subject zone.
skeleton = extract_paired_skeleton(pair=pair, source="kopfmotiv")
km_dur = sum(pair.subject_durations[:pair.zones.kopfmotiv_end])
cs_dur = sum(skeleton.lower_durations)
assert cs_dur == km_dur
```

### 5.2 Planning

#### `test_plan_episodes_fills_gap`

Given entries covering bars 1-6 and 11-22, cadences at 22:
`plan_episodes` returns an episode with `start_bar == 7` and
`bars == 4`.

```python
episodes = plan_episodes(
    entries=entries, cadences=cadences,
    key_journey=journey, pair=pair,
    voice_count=2, total_bars=22,
    arc=arc, scoring=scoring, scope="medium",
)
assert len(episodes) >= 1
ep = episodes[0]
assert ep.start_bar == 7
assert ep.bars == 4
```

#### `test_plan_episodes_no_gap_no_episode`

```python
# Adjacent sections, no gap.
episodes = plan_episodes(...)
assert len(episodes) == 0
```

#### `test_plan_episodes_one_bar_gap`

```python
episodes = plan_episodes(...)  # 1-bar gap
assert episodes[0].bars == 1
assert episodes[0].repetition_count == 1
assert episodes[0].fragmentation_schedule == (len(skeleton.upper_degrees),)
assert episodes[0].transform_schedule == ("original",)
```

#### `test_plan_episodes_alternates_skeletons`

```python
# Two episodes: first should use "kopfmotiv", second a different source.
episodes = plan_episodes(...)  # two gaps
assert episodes[0].skeleton.source == "kopfmotiv"
if len(episodes) > 1:
    assert episodes[1].skeleton.source != "kopfmotiv" or (
        # fallback to kopfmotiv is OK if no other skeletons available
        len(extract_all_skeletons(pair)) == 1
    )
```

#### `test_fragmentation_schedule_last_rep_shorter`

```python
schedule = _compute_fragmentation_schedule(
    skeleton=skeleton, repetition_count=3, scope="medium",
)
assert len(schedule) == 3
assert schedule[0] == len(skeleton.upper_degrees)
assert schedule[2] < schedule[0]  # last rep fragmented
assert schedule[2] >= 2           # at least 2 notes
```

#### `test_fragmentation_schedule_single_rep_full`

```python
schedule = _compute_fragmentation_schedule(
    skeleton=skeleton, repetition_count=1, scope="medium",
)
assert schedule == (len(skeleton.upper_degrees),)
```

#### `test_transform_schedule_first_is_original`

```python
episodes = plan_episodes(...)
assert episodes[0].transform_schedule[0] == "original"
```

#### `test_transform_schedule_no_consecutive_repeats`

```python
episodes = plan_episodes(...)
for ep in episodes:
    for i in range(1, len(ep.transform_schedule)):
        assert ep.transform_schedule[i] != ep.transform_schedule[i - 1]
```

#### `test_duration_accounting_fits`

```python
# Verify planned repetitions fit in available bars.
episodes = plan_episodes(...)
for ep in episodes:
    bl = bar_length(pair.metre)
    available = ep.bars * bl
    total = Fraction(0)
    for r in range(ep.repetition_count):
        n = ep.fragmentation_schedule[r]
        used = ep.skeleton.upper_durations[:n]
        if ep.transform_schedule[r].startswith("augment"):
            total += sum(used) * 2
        else:
            total += sum(used)
    assert total <= available
```

#### `test_transposition_for_descending_step`

```python
assert transposition_for("C", "Am", 3) == -1
```

#### `test_transposition_for_circle_of_fifths`

```python
# Large key distance: should return -4.
result = transposition_for("C", "F", 1)
# d = -1 (F is one step below C on circle of fifths).
# raw = round(-1 / 1) = -1. abs(-1) not in {4, 5}. Return -1.
assert result == -1
# For d=4: from C to E (4 sharps).
result2 = transposition_for("C", "E", 1)
# raw = round(4/1) = 4. abs(4) in {4, 5}. Return -4.
assert result2 == -4
```

#### `test_plan_episodes_lead_voice_alternates`

```python
episodes = plan_episodes(...)  # at least 2 episodes
if len(episodes) >= 2:
    assert episodes[0].lead_voice != episodes[1].lead_voice
```

---

## 6. Interaction with Other Modules

### Episode Renderer

The renderer receives an `EpisodeSpec` and iterates over repetitions.
For repetition `r`:
1. Slices the skeleton to `fragmentation_schedule[r]` notes.
2. Transposes by `transposition_interval * r`.
3. Applies `rhythm_transform.apply_transform` using
   `transform_schedule[r]`.
4. Passes the resulting grid + knots to `episode_solver.solve_episode_voice`.

### FormalPlan

`FormalPlan.episodes` changes type from `list[EpisodeSpec]` (old) to
`list[EpisodeSpec]` (new dataclass). At the rewrite every consumer of EpisodeSpec was
updated; those modules have since been renamed and split (the episode render is
`src/episode/episode_renderer.py` and its family).

### Deleted

- `fragment_from()`: replaced by `extract_paired_skeleton`.
- `select_imitation_offset()`: episodes no longer use imitation offset.
  Both voices get their own skeleton; the temporal relationship is
  stored on the paired skeleton as
  `lower_onset_offset`, computed from the voices' rhythmic structure
  at extraction time.
- `imitation_offset_for()`: replaced by `_best_rhythmic_offset`.
- `CellStretchMap` parameter: deleted.
