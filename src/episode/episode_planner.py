"""Plan episodes filling every gap between entries and cadences.

Extracts paired skeletons from the Kopfmotiv+CS, determines sequential
transposition, fragmentation schedule, rhythm transforms, and voice
assignment.  See docs/Tier4_Specs/episode_planner_v2.md.
"""
from __future__ import annotations

import logging
from fractions import Fraction

from common.constants import EPISODE_DRIFT_CAP_DIATONIC, MIDDLE_VOICE_ANCHOR_DEGREE
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    GeneratedSubjectPair,
    PairedSkeleton,
    Scoring,
)
from theory.sg_constants import MAJOR_SEMITONES, MINOR_SEMITONES
from theory.harmony import compute_pitch_levels, parse_key
from theory.metre import bar_length as compute_bar_length, build_onset_list
from episode.rhythm_transform import load_transforms, select_transform

logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Voice exchange viability
# ---------------------------------------------------------------------------


def voice_exchange_viable(
    skeleton: PairedSkeleton,
    register: dict[int, tuple[int, int]],
) -> bool:
    """Check whether voice exchange is feasible for this skeleton and register.

    After exchange KM material goes to voice 1 (lower register) and CS
    material goes to voice 0 (upper register).  Both must fit.
    """
    km_ambitus: int = max(skeleton.upper_pitch_levels) - min(skeleton.upper_pitch_levels)
    cs_ambitus: int = max(skeleton.lower_pitch_levels) - min(skeleton.lower_pitch_levels)
    upper_width: int = (register[0][1] - register[0][0]) * 7 // 12
    lower_width: int = (register[1][1] - register[1][0]) * 7 // 12
    return km_ambitus <= lower_width and cs_ambitus <= upper_width


# ---------------------------------------------------------------------------
# Circle-of-fifths mapping  (pitch class -> signed fifths position)
# ---------------------------------------------------------------------------

_FIFTHS_POS: dict[int, int] = {
    0: 0, 7: 1, 2: 2, 9: 3, 4: 4, 11: 5, 6: 6,
    5: -1, 10: -2, 3: -3, 8: -4, 1: -5,
}


# ---------------------------------------------------------------------------
# Skeleton source cycle for cross-episode variety
# ---------------------------------------------------------------------------

_SKELETON_CYCLE: tuple[str, ...] = (
    "kopfmotiv", "kadenz", "inverted_kopfmotiv", "fortspinnung",
)

_VALID_SKELETON_SOURCES: frozenset[str] = frozenset({
    "kopfmotiv", "kadenz", "fortspinnung", "inverted_kopfmotiv",
})

# Minimum register width in semitones (arc_planner spec)
_MIN_REGISTER_WIDTH: int = 7


# ---------------------------------------------------------------------------
# Key distance
# ---------------------------------------------------------------------------


def _key_distance(from_key: str, to_key: str) -> int:
    """Signed distance on the circle of fifths between two keys.

    Positive = ascending (more sharps).  Minor keys are mapped to their
    relative major's key-signature position.  When from and to share the
    same key signature but differ in mode, returns -1 (major->minor) or
    +1 (minor->major) by convention.
    """
    from_pc, from_mode = parse_key(key=from_key)
    to_pc, to_mode = parse_key(key=to_key)

    from_pos: int = _FIFTHS_POS[from_pc]
    to_pos: int = _FIFTHS_POS[to_pc]

    # Minor keys: shift to relative-major key-signature position
    if from_mode == "minor":
        from_pos -= 3
    if to_mode == "minor":
        to_pos -= 3

    d: int = to_pos - from_pos

    # Same key signature, different mode: resolve by convention
    if d == 0 and from_mode != to_mode:
        return -1 if to_mode == "minor" else 1

    return d


# ---------------------------------------------------------------------------
# Transposition
# ---------------------------------------------------------------------------


def transposition_for(from_key: str, to_key: str, bars: int) -> int:
    """Signed diatonic transposition interval per repetition.

    Returns the transposition (in diatonic steps) to apply per sequential
    repetition so that the episode moves from *from_key* toward *to_key*.
    """
    assert bars >= 1, f"bars must be >= 1, got {bars}"
    d: int = _key_distance(from_key=from_key, to_key=to_key)
    raw: int = round(d / bars)
    if raw == 0:
        return 1 if d >= 0 else -1
    if abs(raw) in {4, 5}:
        return -4
    return raw


# ---------------------------------------------------------------------------
# Skeleton extraction helpers
# ---------------------------------------------------------------------------


def _zone_indices(
    pair: GeneratedSubjectPair,
    source: str,
) -> tuple[int, int]:
    """Return (start, end) note indices for a subject zone."""
    zones = pair.zones
    if source in ("kopfmotiv", "inverted_kopfmotiv"):
        return 0, zones.kopfmotiv_end
    if source == "kadenz":
        return zones.fortspinnung_end, zones.kadenz_end
    if source == "fortspinnung":
        return zones.kopfmotiv_end, zones.fortspinnung_end
    assert False, f"Unknown source: {source!r}"


def _extract_zone_cs(
    pair: GeneratedSubjectPair,
    zone_start: Fraction,
    zone_duration: Fraction,
) -> tuple[tuple[int, ...], tuple[Fraction, ...], tuple[int, ...]]:
    """Extract concurrent CS material for a subject zone.

    Returns (degrees, durations, pitch_levels) for CS notes overlapping
    [zone_start, zone_start + zone_duration).  Notes partially outside
    the zone are clipped.
    """
    cs_onsets: list[Fraction] = build_onset_list(durations=list(pair.cs1_durations))
    zone_end: Fraction = zone_start + zone_duration

    degrees: list[int] = []
    durations: list[Fraction] = []

    for i in range(len(pair.cs1_degrees)):
        note_onset: Fraction = cs_onsets[i]
        note_end: Fraction = note_onset + pair.cs1_durations[i]

        # Skip notes that end before the zone
        if note_end <= zone_start:
            continue
        # Stop at notes that start at or after zone end
        if note_onset >= zone_end:
            break

        clipped_start: Fraction = max(note_onset, zone_start)
        clipped_end: Fraction = min(note_end, zone_end)
        dur: Fraction = clipped_end - clipped_start

        if dur > Fraction(0):
            degrees.append(pair.cs1_degrees[i])
            durations.append(dur)

    assert len(degrees) >= 1, (
        f"No CS notes in zone [{zone_start}, {zone_end}); "
        f"CS onsets: {cs_onsets}"
    )

    pls: list[int] = compute_pitch_levels(degrees=degrees)
    return tuple(degrees), tuple(durations), tuple(pls)


def _zone_cs_note_count(
    pair: GeneratedSubjectPair,
    zone_start: Fraction,
    zone_duration: Fraction,
) -> int:
    """Count CS notes overlapping with a subject zone (for viability check)."""
    cs_onsets: list[Fraction] = build_onset_list(durations=list(pair.cs1_durations))
    zone_end: Fraction = zone_start + zone_duration
    count: int = 0
    for i in range(len(pair.cs1_degrees)):
        note_onset: Fraction = cs_onsets[i]
        note_end: Fraction = note_onset + pair.cs1_durations[i]
        if note_end <= zone_start:
            continue
        if note_onset >= zone_end:
            break
        clipped_dur: Fraction = min(note_end, zone_end) - max(note_onset, zone_start)
        if clipped_dur > Fraction(0):
            count += 1
    return count


def _zone_viable(
    pair: GeneratedSubjectPair,
    source: str,
) -> bool:
    """Check whether a zone can produce a viable skeleton (>= 2 notes each voice)."""
    start, end = _zone_indices(pair=pair, source=source)
    n_subject: int = end - start
    if n_subject < 2:
        return False

    zone_onset: Fraction = sum(pair.subject_durations[:start], Fraction(0))
    zone_dur: Fraction = sum(pair.subject_durations[start:end], Fraction(0))
    if zone_dur <= Fraction(0):
        return False

    n_cs: int = _zone_cs_note_count(
        pair=pair, zone_start=zone_onset, zone_duration=zone_dur,
    )
    return n_cs >= 2


# ---------------------------------------------------------------------------
# Rhythmic offset computation
# ---------------------------------------------------------------------------


def _onset_list(durations: tuple[Fraction, ...]) -> frozenset[Fraction]:
    """Return the set of onset positions for a duration sequence."""
    onsets: set[Fraction] = set()
    pos: Fraction = Fraction(0)
    for d in durations:
        onsets.add(pos)
        pos += d
    return frozenset(onsets)


def _best_rhythmic_offset(
    upper_durations: tuple[Fraction, ...],
    lower_durations: tuple[Fraction, ...],
    metre: tuple[int, int],
) -> Fraction:
    """Choose the metrically valid offset that maximises rhythmic independence.

    Tests every metric subdivision (beat, half-beat) up to half the
    skeleton duration.  Picks the offset with the fewest shared onsets
    between the upper and offset-lower attack patterns.  Falls back to
    the beat unit if all offsets tie.
    """
    beat: Fraction = Fraction(1, metre[1])
    half_beat: Fraction = beat / 2
    half_skel: Fraction = sum(upper_durations, Fraction(0)) / 2

    upper_onsets: frozenset[Fraction] = _onset_list(durations=upper_durations)

    candidates: list[Fraction] = []
    pos: Fraction = half_beat
    max_iterations: int = 50
    iteration: int = 0
    while pos <= half_skel and iteration < max_iterations:
        candidates.append(pos)
        pos += half_beat
        iteration += 1

    # Always include at least the beat unit
    if not candidates:
        candidates.append(beat)

    best_offset: Fraction = candidates[0]
    best_shared: int = len(upper_onsets)  # worst case: all shared

    for offset in candidates:
        shifted_lower: frozenset[Fraction] = frozenset(
            o + offset for o in _onset_list(durations=lower_durations)
        )
        shared: int = len(upper_onsets & shifted_lower)
        if shared < best_shared:
            best_shared = shared
            best_offset = offset

    return best_offset


# ---------------------------------------------------------------------------
# Public: skeleton extraction
# ---------------------------------------------------------------------------


def extract_paired_skeleton(
    pair: GeneratedSubjectPair,
    source: str,
) -> PairedSkeleton:
    """Extract a paired skeleton from the subject+CS at a zone boundary.

    source: "kopfmotiv" | "kadenz" | "fortspinnung" | "inverted_kopfmotiv"

    The concurrent CS is the CS notes whose onset overlaps with the
    subject zone's time span.
    """
    assert source in _VALID_SKELETON_SOURCES, (
        f"source must be one of {sorted(_VALID_SKELETON_SOURCES)}, got {source!r}"
    )

    start, end = _zone_indices(pair=pair, source=source)

    # --- upper voice (subject) ---
    upper_degrees: tuple[int, ...] = tuple(pair.subject_degrees[start:end])
    upper_durations: tuple[Fraction, ...] = tuple(pair.subject_durations[start:end])

    # Rebase pitch levels so first note = 0
    raw_pls: list[int] = pair.subject_pitch_levels[start:end]
    base_pl: int = raw_pls[0]
    upper_pitch_levels: tuple[int, ...] = tuple(pl - base_pl for pl in raw_pls)

    # Zone onset and duration
    zone_start: Fraction = sum(pair.subject_durations[:start], Fraction(0))
    total_duration: Fraction = sum(upper_durations, Fraction(0))

    # --- lower voice (concurrent CS) ---
    lower_degrees, lower_durations, lower_pitch_levels = _extract_zone_cs(
        pair=pair, zone_start=zone_start, zone_duration=total_duration,
    )

    # Invert pitch levels for inverted_kopfmotiv
    if source == "inverted_kopfmotiv":
        upper_pitch_levels = tuple(-pl for pl in upper_pitch_levels)
        lower_pitch_levels = tuple(-pl for pl in lower_pitch_levels)

    assert len(upper_degrees) >= 2, (
        f"Need >= 2 upper degrees for {source}, got {len(upper_degrees)}"
    )
    assert len(lower_degrees) >= 2, (
        f"Need >= 2 lower degrees for {source}, got {len(lower_degrees)}"
    )
    assert total_duration > Fraction(0), (
        f"total_duration must be > 0 for {source}"
    )

    lower_onset_offset: Fraction = _best_rhythmic_offset(
        upper_durations=upper_durations,
        lower_durations=lower_durations,
        metre=pair.metre,
    )

    return PairedSkeleton(
        upper_degrees=upper_degrees,
        upper_durations=upper_durations,
        upper_pitch_levels=upper_pitch_levels,
        lower_degrees=lower_degrees,
        lower_durations=lower_durations,
        lower_pitch_levels=lower_pitch_levels,
        total_duration=total_duration,
        source=source,
        lower_onset_offset=lower_onset_offset,
    )


def extract_all_skeletons(
    pair: GeneratedSubjectPair,
) -> dict[str, PairedSkeleton]:
    """Extract all available skeletons from the pair.

    Returns a dict keyed by source name, including each of "kopfmotiv",
    "kadenz", "fortspinnung", "inverted_kopfmotiv" whose zone boundaries
    produce a viable skeleton (>= 2 notes in each voice). At least one is
    always present; episode selection cycles over whatever is available
    (see _select_skeleton), so no single source is required.

    #0033: kopfmotiv is NOT guaranteed viable. A fast gesture head can fill
    the kopfmotiv zone with < 2 CS notes (e.g. a single sustained CS note
    spans the head), making only that zone's skeleton unviable while
    fortspinnung stays viable. Requiring kopfmotiv specifically aborted the
    whole compose for such pairs; requiring >= 1 viable skeleton does not.
    """
    skeletons: dict[str, PairedSkeleton] = {}

    for source in _SKELETON_CYCLE:
        if _zone_viable(pair=pair, source=source):
            skeletons[source] = extract_paired_skeleton(pair=pair, source=source)

    assert skeletons, (
        "no viable skeleton in any subject zone (need >= 2 notes per voice "
        "in at least one of kopfmotiv/fortspinnung/kadenz); check subject "
        "zones and CS"
    )
    return skeletons


# ---------------------------------------------------------------------------
# Skeleton selection (per episode)
# ---------------------------------------------------------------------------


def _select_skeleton(
    skeletons: dict[str, PairedSkeleton],
    episode_index: int,
) -> PairedSkeleton:
    """Cycle through skeleton sources in priority order from episode_index,
    returning the first one available.

    Falls back to whatever viable skeleton exists when the preferred source
    is absent (#0033: kopfmotiv is not guaranteed -- a fast gesture head can
    leave only fortspinnung viable). extract_all_skeletons guarantees the
    dict is non-empty, so the cycle below always returns.
    """
    for offset in range(len(_SKELETON_CYCLE)):
        source: str = _SKELETON_CYCLE[(episode_index + offset) % len(_SKELETON_CYCLE)]
        if source in skeletons:
            return skeletons[source]
    # Unreachable: the cycle covers every source and skeletons is non-empty.
    return next(iter(skeletons.values()))


# ---------------------------------------------------------------------------
# Fragmentation schedule
# ---------------------------------------------------------------------------


def _min_upper_for_lower_two(skeleton: PairedSkeleton) -> int:
    """Minimum upper note count whose time span covers >= 2 lower notes.

    Without this, aggressive fragmentation can produce a time span
    shorter than the lower voice's first note, leaving the solver with
    a single-note lower voice and no melodic motion (knot stasis).
    """
    lower_onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for d in skeleton.lower_durations:
        lower_onsets.append(pos)
        pos += d

    # We need the upper span to reach at least the onset of the 2nd lower note
    if len(lower_onsets) < 2:
        return len(skeleton.upper_degrees)

    target: Fraction = lower_onsets[1]
    cumulative: Fraction = Fraction(0)
    for i, dur in enumerate(skeleton.upper_durations):
        cumulative += dur
        if cumulative > target:
            return i + 1
    return len(skeleton.upper_degrees)


FRAGMENTATION_TENSION_THRESHOLD: float = 0.6


def _compute_fragmentation_schedule(
    skeleton: PairedSkeleton,
    repetition_count: int,
    scope: str,
    tension: float = 0.0,
) -> tuple[int, ...]:
    """Return one integer per repetition: skeleton notes to use.

    - First repetition: full skeleton.
    - Middle repetitions: full skeleton.
    - Last 1-2 repetitions (n_reps >= 3): fragmented to max(2, len // 2),
      but never below the minimum that gives the lower voice >= 2 notes.
    - n_reps >= 4, scope "extended": penultimate stays full (for augmentation).
    - Tension acceleration (v1.1 item 3b): at tension >=
      FRAGMENTATION_TENSION_THRESHOLD every repetition after the first
      is fragmented -- shorter cells, more frequent restarts, rising
      urgency toward the climax.
    """
    full: int = len(skeleton.upper_degrees)
    min_for_lower: int = _min_upper_for_lower_two(skeleton=skeleton)
    fragmented: int = max(2, full // 2, min_for_lower)

    if repetition_count <= 0:
        return ()

    if repetition_count == 1:
        return (full,)

    if tension >= FRAGMENTATION_TENSION_THRESHOLD and repetition_count >= 2:
        return (full,) + (fragmented,) * (repetition_count - 1)

    if repetition_count == 2:
        return (full, full)

    # n_reps >= 3
    schedule: list[int] = [full] * repetition_count

    # Last rep is always fragmented
    schedule[-1] = fragmented

    # n_reps >= 4: penultimate also fragmented, unless extended scope
    if repetition_count >= 4 and scope != "extended":
        schedule[-2] = fragmented

    return tuple(schedule)


# ---------------------------------------------------------------------------
# Duration accounting
# ---------------------------------------------------------------------------


def _statement_span(
    skeleton: PairedSkeleton,
    metre: tuple[int, int],
) -> Fraction:
    """Skeleton duration rounded up to the next beat.

    Every repetition occupies this metrically regular span so that
    repetition boundaries fall on beats, not between them.
    """
    beat: Fraction = Fraction(1, metre[1])
    raw: Fraction = skeleton.total_duration
    remainder: Fraction = raw % beat
    if remainder == Fraction(0):
        return raw
    return raw + (beat - remainder)


def _compute_total_planned(
    skeleton: PairedSkeleton,
    frag_schedule: tuple[int, ...],
    transform_schedule: tuple[str, ...],
    metre: tuple[int, int],
) -> Fraction:
    """Total duration consumed by all repetitions (beat-aligned spans)."""
    span: Fraction = _statement_span(skeleton=skeleton, metre=metre)
    total: Fraction = Fraction(0)
    for r in range(len(frag_schedule)):
        if transform_schedule[r].startswith("augment"):
            total += span * 2
        else:
            total += span
    return total


# ---------------------------------------------------------------------------
# Gap finding
# ---------------------------------------------------------------------------


def _find_gaps(
    entries: list[EntrySpec],
    cadences: list[CadenceSpec],
    total_bars: int,
) -> list[tuple[int, int]]:
    """Find contiguous bar ranges not covered by entries or cadences.

    Returns list of (start_bar, bars) tuples, sorted by start_bar.
    """
    covered: set[int] = set()

    for entry in entries:
        for b in range(entry.bar, entry.bar + entry.entry_bars):
            covered.add(b)

    for cadence in cadences:
        # Cadence resolution at bar; approach occupies preceding bars.
        cad_start: int = max(1, cadence.bar - cadence.bars + 1)
        for b in range(cad_start, cadence.bar + 1):
            covered.add(b)

    gaps: list[tuple[int, int]] = []
    gap_start: int | None = None

    for bar in range(1, total_bars + 1):
        if bar not in covered:
            if gap_start is None:
                gap_start = bar
        else:
            if gap_start is not None:
                gaps.append((gap_start, bar - gap_start))
                gap_start = None

    if gap_start is not None:
        gaps.append((gap_start, total_bars - gap_start + 1))

    return gaps


# ---------------------------------------------------------------------------
# Key lookup
# ---------------------------------------------------------------------------


def split_gaps_at_journeys(
    gaps: list[tuple[int, int]],
    key_journey: list[tuple[int, str]],
) -> list[tuple[int, int]]:
    """Split every gap at the journey arrivals inside it (v1_5 N4).

    A demoted arrival (OD-B passing modulation) leaves a gap
    STRADDLING a key change. One episode renders in ONE diatonic
    frame (#0013), so a cross-key span sounds its frame's naturals
    against the other key's grid slots (unwarranted_chromatic
    batch-wide on the Am pieces when first observed). Each
    sub-episode gets its own frame, register anchor and drift
    budget -- the fabric runs through the joint, re-anchored, with no
    cadence and no entry, which is what a passing modulation IS.
    """
    out: list[tuple[int, int]] = []
    for gap_start, gap_bars in gaps:
        cuts: list[int] = [
            jb for jb, _k in key_journey
            if gap_start < jb < gap_start + gap_bars
        ]
        bounds: list[int] = [gap_start] + sorted(set(cuts)) + [
            gap_start + gap_bars
        ]
        for seg_start, seg_end in zip(bounds, bounds[1:]):
            out.append((seg_start, seg_end - seg_start))
    return out


def _key_at_bar(key_journey: list[tuple[int, str]], bar: int) -> str:
    """Return the key active at *bar* from the key journey."""
    result: str = key_journey[0][1]
    for journey_bar, key in key_journey:
        if journey_bar <= bar:
            result = key
        else:
            break
    return result


# ---------------------------------------------------------------------------
# Register and octave helpers
# ---------------------------------------------------------------------------


def _compute_register(
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    voice_count: int,
    bar: int,
) -> dict[int, tuple[int, int]]:
    """Simplified register targets for all voices at *bar*.

    Interpolates between instrument mid-register at bar 1 and apex at
    climax bar.  Ensures minimum _MIN_REGISTER_WIDTH semitones.
    """
    register: dict[int, tuple[int, int]] = {}

    for voice in range(voice_count):
        inst = scoring.assignments.get(voice)
        if inst is None:
            continue
        # Registers budget against the tessitura band (#0018 ceiling,
        # v1_5 OD-C floor), not the absolute compass; the hard range
        # stays the checker's.
        lo: int = inst.planning_low()
        hi: int = inst.planning_high()
        rng: int = hi - lo
        centre: int = (lo + hi) // 2
        # Pull each voice's centre a sixth of its range toward the
        # texture middle: with per-hand instruments the raw centres sit
        # two octaves apart and the solver decouples the voices.
        if voice_count == 2:
            centre += -(rng // 6) if voice == 0 else (rng // 6)

        bar_idx: int = max(0, min(bar - 1, len(arc.tension_curve) - 1))
        tension: float = arc.tension_curve[bar_idx]

        width: int = max(_MIN_REGISTER_WIDTH, int(rng * (0.3 + 0.4 * tension)))
        half_w: int = width // 2

        reg_lo: int = max(lo, centre - half_w)
        reg_hi: int = min(hi, centre + half_w)

        # Enforce minimum width
        if reg_hi - reg_lo < _MIN_REGISTER_WIDTH:
            reg_hi = min(hi, reg_lo + _MIN_REGISTER_WIDTH)
            if reg_hi - reg_lo < _MIN_REGISTER_WIDTH:
                reg_lo = max(lo, reg_hi - _MIN_REGISTER_WIDTH)

        register[voice] = (reg_lo, reg_hi)

    # Proximity coupling (entry_planner S11, register level): compress
    # adjacent voices toward each other until the floor of the upper
    # register is within 16 semitones of the ceiling of the lower one,
    # without narrowing either below the minimum width. Uncoupled
    # registers let the solver place the voices a 3rd octave apart.
    voices_sorted: list[int] = sorted(register)
    for hi_v, lo_v in zip(voices_sorted, voices_sorted[1:]):
        gap: int = register[hi_v][0] - register[lo_v][1]
        while gap > 16:
            new_lo: tuple[int, int] = (register[lo_v][0], register[lo_v][1] + 1)
            new_hi: tuple[int, int] = (register[hi_v][0] - 1, register[hi_v][1])
            if (
                new_lo[1] - new_lo[0] < _MIN_REGISTER_WIDTH
                or new_hi[1] - new_hi[0] < _MIN_REGISTER_WIDTH
            ):
                break
            register[lo_v] = new_lo
            register[hi_v] = new_hi
            gap = register[hi_v][0] - register[lo_v][1]

    return register


def _assign_octaves(
    degrees: list[int] | tuple[int, ...],
    key: str,
    register: tuple[int, int],
) -> list[int]:
    """Assign octaves so notes fall within register (L025-compliant).

    First note: octave nearest register centre.
    Subsequent: octave nearest previous MIDI, within register.
    """
    assert len(degrees) > 0, "degrees must not be empty"
    reg_lo, reg_hi = register
    centre: float = (reg_lo + reg_hi) / 2.0
    root_pc, mode = parse_key(key=key)
    sem_table: dict[int, int] = (
        MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    )

    octaves: list[int] = []
    prev_midi: int = 0

    # Octave convention: midi = root_pc + semitones + 12 * (octave + 1),
    # matching diatonic_pos_to_midi (the renderer, exordium writer, and
    # all planners). The earlier 12 * octave formula here was one octave
    # off from the renderer's interpretation of EpisodeSpec.opening_octave
    # -- masked while demo registers were wide, exposed by per-hand
    # registers asserting in compute_diatonic_bounds.
    for i, deg in enumerate(degrees):
        sem_off: int = root_pc + sem_table[deg]
        if i == 0:
            # Nearest to register centre, within bounds
            best_oct: int = -1
            best_dist: float = float("inf")
            for o in range(0, 10):
                midi: int = sem_off + 12 * (o + 1)
                if reg_lo <= midi <= reg_hi:
                    dist: float = abs(midi - centre)
                    if dist < best_dist or (dist == best_dist and o < best_oct):
                        best_dist = dist
                        best_oct = o
            # Extended search if in-register failed: a register narrower than an
            # octave -- a tight instrument compass clamped by _compute_register,
            # whose width floor _MIN_REGISTER_WIDTH is only 7 -- need not contain
            # every diatonic degree, so the strict-bounds scan can find no octave
            # (a 10-semitone band omits one pitch class; for a recorder duo in C
            # the lead register (68, 78) excluded G, and degree 5 IS G). Widen to
            # reg +/-12 and take the octave nearest the centre, exactly as the
            # i>0 branch widens around prev_midi; the hard compass stays the
            # checker's. Without this the first note alone could not recover from
            # a tight register, while every later note already could.
            if best_oct < 0:
                for o in range(0, 10):
                    midi = sem_off + 12 * (o + 1)
                    if reg_lo - 12 <= midi <= reg_hi + 12:
                        dist = abs(midi - centre)
                        if dist < best_dist or (dist == best_dist and o < best_oct):
                            best_dist = dist
                            best_oct = o
            assert best_oct >= 0, (
                f"No octave places degree {deg} "
                f"within extended register ({reg_lo - 12}, {reg_hi + 12})"
            )
            octaves.append(best_oct)
            prev_midi = sem_off + 12 * (best_oct + 1)
        else:
            # Nearest to previous MIDI, within register
            best_oct = -1
            best_dist = float("inf")
            for o in range(0, 10):
                midi = sem_off + 12 * (o + 1)
                if reg_lo <= midi <= reg_hi:
                    dist = abs(midi - prev_midi)
                    if dist < best_dist or (dist == best_dist and o < best_oct):
                        best_dist = dist
                        best_oct = o
            # Extended search if in-register failed
            if best_oct < 0:
                for o in range(0, 10):
                    midi = sem_off + 12 * (o + 1)
                    if reg_lo - 12 <= midi <= reg_hi + 12:
                        dist = abs(midi - prev_midi)
                        if dist < best_dist or (dist == best_dist and o < best_oct):
                            best_dist = dist
                            best_oct = o
            assert best_oct >= 0, (
                f"No octave places degree {deg} near MIDI {prev_midi} "
                f"within extended register ({reg_lo - 12}, {reg_hi + 12})"
            )
            octaves.append(best_oct)
            prev_midi = sem_off + 12 * (best_oct + 1)

    return octaves


def _compute_octaves(
    skeleton: PairedSkeleton,
    key: str,
    register: dict[int, tuple[int, int]],
    voice_count: int,
    lead_voice: int,
) -> dict[int, list[int]]:
    """Assign octaves for both voices of the skeleton."""
    octaves: dict[int, list[int]] = {}
    # The skeleton's two lines ride the OUTER pair: lead and its opposite
    # outer voice (three_voice_texture.md T1b). For two voices this is
    # 1 - lead_voice; for three it maps 0<->2, matching the renderer's
    # _pair_other. Requires lead_voice to be an outer voice {0, n-1}.
    follower: int = (voice_count - 1) - lead_voice

    if lead_voice in register:
        octaves[lead_voice] = _assign_octaves(
            degrees=list(skeleton.upper_degrees),
            key=key,
            register=register[lead_voice],
        )

    if follower in register:
        octaves[follower] = _assign_octaves(
            degrees=list(skeleton.lower_degrees),
            key=key,
            register=register[follower],
        )

    # Interior (middle) voices have no skeleton line -- they are layered as a
    # computed free line against the frozen outer pair (three_voice_texture.md
    # T1b sub-step 3, D005). They still need an anchor octave for the layering
    # solve's pl-zero reference; anchor each on the tonic (degree 1) inside its
    # own register. For two voices this loop is empty (lead + follower already
    # cover {0, 1}), so two-voice octaves are unchanged.
    for voice in sorted(register):
        if voice in octaves:
            continue
        octaves[voice] = _assign_octaves(
            degrees=[MIDDLE_VOICE_ANCHOR_DEGREE], key=key,
            register=register[voice],
        )

    return octaves


# ---------------------------------------------------------------------------
# Shared spec assembly (one span -> one EpisodeSpec)
# ---------------------------------------------------------------------------


def _assemble_spec(
    *,
    skeleton: PairedSkeleton,
    start_bar: int,
    bars: int,
    from_key: str,
    to_key: str,
    lead_voice: int,
    trans_interval: int,
    voice_count: int,
    total_bars: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    metre: tuple[int, int],
    scope: str,
    transforms: object,
) -> EpisodeSpec:
    """Assemble one EpisodeSpec for a single span from a chosen skeleton,
    keys, lead voice and transposition. This is the per-span body shared by
    the imitative gap filler (plan_episodes) and the Fortspinnung development
    treatment (plan_development_episode): repetition count + sequential drift
    cap, fragmentation and rhythm-transform schedules, register/octave
    seating, voice-exchange and the directed free-tail decision. The two
    callers differ only in how they choose the skeleton, keys, lead and
    transposition (the imitative one from a subject pair over a gap; the
    development one from hand-built material over a body span) -- everything
    downstream is identical, so it lives here once (A007)."""
    bl: Fraction = compute_bar_length(metre=metre)

    # 4. Repetition count
    available: Fraction = bars * bl
    # floor: guarantees total_planned <= available.  The renderer
    # extends the last repetition's grid to fill any remainder --
    # the solver stretches the final statement naturally.
    n_reps: int = max(1, int(available / skeleton.total_duration))

    # Sequential drift cap (v1_5 N4): every repetition transposes
    # by trans_interval, so the cumulative drift is
    # |trans| * (n_reps - 1) -- unbounded on the long gaps the
    # OD-B cadence demotion creates, and a long sequence dove a
    # fifth below the instrument (knots widen the solver's range).
    # Bach sequences run 2-4 statements and then change fabric:
    # cap the drift and hand the remaining bars to the directed
    # free tail, which recenters on the last statement's frame.
    max_drift_reps: int = (
        EPISODE_DRIFT_CAP_DIATONIC // abs(trans_interval) + 1
        if trans_interval != 0
        else n_reps
    )
    drift_capped: bool = n_reps > max_drift_reps
    n_reps = min(n_reps, max_drift_reps)

    # Episode tension (v1.1 item 3): the arc value at the span's
    # first bar drives fragmentation acceleration and rhythm
    # transform density.
    tension_idx: int = min(max(start_bar - 1, 0), len(arc.tension_curve) - 1)
    episode_tension: float = arc.tension_curve[tension_idx]

    # 5. Fragmentation schedule
    frag_schedule: tuple[int, ...] = _compute_fragmentation_schedule(
        skeleton=skeleton, repetition_count=n_reps, scope=scope,
        tension=episode_tension,
    )

    # 6. Transform schedule
    transform_names: list[str] = []
    prev_name: str | None = None
    for r in range(n_reps):
        t = select_transform(
            repetition_index=r,
            total_repetitions=n_reps,
            base_durations=skeleton.upper_durations[:frag_schedule[r]],
            scope=scope,
            previous_transform=prev_name,
            transforms=transforms,
            tension=episode_tension,
        )
        transform_names.append(t.name)
        prev_name = t.name
    transform_schedule: tuple[str, ...] = tuple(transform_names)

    # Duration accounting (spec section 4)
    total_planned: Fraction = _compute_total_planned(
        skeleton=skeleton,
        frag_schedule=frag_schedule,
        transform_schedule=transform_schedule,
        metre=metre,
    )

    # Reduce repetitions if plan exceeds available bars
    max_iterations: int = 10
    iteration: int = 0
    while total_planned > available and n_reps > 1 and iteration < max_iterations:
        n_reps -= 1
        frag_schedule = _compute_fragmentation_schedule(
            skeleton=skeleton, repetition_count=n_reps, scope=scope,
            tension=episode_tension,
        )
        transform_names = []
        prev_name = None
        for r in range(n_reps):
            t = select_transform(
                repetition_index=r,
                total_repetitions=n_reps,
                base_durations=skeleton.upper_durations[:frag_schedule[r]],
                scope=scope,
                previous_transform=prev_name,
                transforms=transforms,
                tension=episode_tension,
            )
            transform_names.append(t.name)
            prev_name = t.name
        transform_schedule = tuple(transform_names)
        total_planned = _compute_total_planned(
            skeleton=skeleton,
            frag_schedule=frag_schedule,
            transform_schedule=transform_schedule,
            metre=metre,
        )
        iteration += 1

    # A span shorter than a single statement span arises when a longer
    # subject grows entry_bars and the tiling leaves a 1-bar connective
    # between an entry and a cadence. One statement is the floor (the
    # span is fixed and n_reps cannot drop below 1), so it cannot be
    # reduced further; the renderer clips the statement to the episode
    # boundary via R016 truncation (rep_end = min(episode_end, ...)),
    # exactly as it clips episode tails. D015: a short span is a
    # fillable connective, not an instability -- emit the single
    # statement and let the boundary truncate it.
    if total_planned > available:
        logger.info(
            "episode at bar %d: span %s shorter than one statement span "
            "%s; the single statement is truncated to the span boundary "
            "(R016)",
            start_bar, available, total_planned,
        )

    # 8. Register and octaves
    register: dict[int, tuple[int, int]] = _compute_register(
        arc=arc, scoring=scoring, total_bars=total_bars,
        voice_count=voice_count, bar=start_bar,
    )
    octaves: dict[int, list[int]] = _compute_octaves(
        skeleton=skeleton, key=from_key, register=register,
        voice_count=voice_count, lead_voice=lead_voice,
    )

    # Follower schedule: placeholder -- mirrors leader for now.
    # The planner should eventually choose complementary transforms.
    follower_schedule: tuple[str, ...] = transform_schedule

    exchange: int | None = (
        n_reps // 2
        if n_reps >= 3 and voice_exchange_viable(skeleton=skeleton, register=register)
        else None
    )

    opening_oct: dict[int, int] = {
        v: octaves[v][0] for v in octaves
    }

    return EpisodeSpec(
        start_bar=start_bar,
        bars=bars,
        from_key=from_key,
        to_key=to_key,
        lead_voice=lead_voice,
        skeleton=skeleton,
        transposition_interval=trans_interval,
        repetition_count=n_reps,
        fragmentation_schedule=frag_schedule,
        transform_schedule=transform_schedule,
        follower_transform_schedule=follower_schedule,
        register=register,
        opening_octave=opening_oct,
        exchange_at=exchange,
        # Drift-capped episodes end in a directed free tail that
        # settles near the final statement's own anchor (the next
        # section re-anchors independently).
        target_pitch_level=(0, 0) if drift_capped else None,
    )


# ---------------------------------------------------------------------------
# Public: plan_episodes
# ---------------------------------------------------------------------------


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
) -> list[EpisodeSpec]:
    """Return EpisodeSpecs filling every gap between entries and cadences.

    A gap is a contiguous bar range not covered by any EntrySpec or
    CadenceSpec.  Zero-bar gaps produce no episode.
    """
    assert len(key_journey) >= 1, "key_journey must have at least one entry"
    assert total_bars >= 1, f"total_bars must be >= 1, got {total_bars}"
    assert voice_count >= 2, f"voice_count must be >= 2, got {voice_count}"

    gaps: list[tuple[int, int]] = _find_gaps(
        entries=entries, cadences=cadences, total_bars=total_bars,
    )

    gaps = split_gaps_at_journeys(gaps=gaps, key_journey=key_journey)

    if not gaps:
        return []

    skeletons: dict[str, PairedSkeleton] = extract_all_skeletons(pair=pair)
    transforms = load_transforms()

    episodes: list[EpisodeSpec] = []

    for gap_idx, (gap_start, gap_bars) in enumerate(gaps):
        if gap_bars <= 0:
            continue

        # 1. Determine keys
        from_key: str = _key_at_bar(key_journey=key_journey, bar=gap_start)
        to_key: str = _key_at_bar(
            key_journey=key_journey, bar=gap_start + gap_bars - 1,
        )

        # 2. Select skeleton
        skeleton: PairedSkeleton = _select_skeleton(
            skeletons=skeletons, episode_index=gap_idx,
        )

        # 3. Transposition interval
        trans_interval: int = transposition_for(
            from_key=from_key, to_key=to_key, bars=gap_bars,
        )

        # 4. Lead of the skeleton's outer pair alternates between the two
        # outer voices, starting at the bottom voice. For two voices that is
        # {1, 0}; for a three-voice consort {2, 0} (the middle voice is
        # layered, not a skeleton line -- three_voice_texture.md T1b). It
        # varies per gap, so it is chosen here; every per-span mechanic that
        # does NOT depend on the gap (rep count, drift cap, fragmentation and
        # transform schedules, register/octave seating, exchange, free tail)
        # lives in the shared _assemble_spec.
        lead_voice: int = (voice_count - 1) if gap_idx % 2 == 0 else 0

        episodes.append(_assemble_spec(
            skeleton=skeleton, start_bar=gap_start, bars=gap_bars,
            from_key=from_key, to_key=to_key, lead_voice=lead_voice,
            trans_interval=trans_interval, voice_count=voice_count,
            total_bars=total_bars, arc=arc, scoring=scoring,
            metre=pair.metre, scope=scope, transforms=transforms,
        ))

    return episodes


# ---------------------------------------------------------------------------
# Public: plan_development_episode (the Fortspinnung content generator, I1)
# ---------------------------------------------------------------------------


def plan_development_episode(
    *,
    skeleton: PairedSkeleton,
    start_bar: int,
    bars: int,
    from_key: str,
    to_key: str,
    lead_voice: int,
    transposition_interval: int,
    voice_count: int,
    total_bars: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    metre: tuple[int, int],
    scope: str,
) -> EpisodeSpec:
    """Build ONE development EpisodeSpec from hand-built material, with NO
    subject pair (component_refactor_plan.md Part B, I1 -- the genre_pluralism
    S11 'content generator' a non-imitative model needs to reuse the freed
    episode machinery). The caller supplies the skeleton (its own motivic
    cell), the span, the keys, the lead voice and the per-repetition
    transposition; the shared _assemble_spec then applies the identical
    rep-count / drift-cap / fragmentation / transform / register / octave /
    exchange / free-tail machinery the imitative gap filler uses. This is a
    SURFACE treatment, not a composition_model: the caller's spine and
    time-governor are untouched (genre_pluralism.md S6)."""
    assert bars >= 1, f"development span must span >= 1 bar, got {bars}"
    assert voice_count >= 2, f"voice_count must be >= 2, got {voice_count}"
    assert 0 <= lead_voice < voice_count, (
        f"lead_voice {lead_voice} out of range for {voice_count} voices"
    )
    return _assemble_spec(
        skeleton=skeleton, start_bar=start_bar, bars=bars,
        from_key=from_key, to_key=to_key, lead_voice=lead_voice,
        trans_interval=transposition_interval, voice_count=voice_count,
        total_bars=total_bars, arc=arc, scoring=scoring,
        metre=metre, scope=scope, transforms=load_transforms(),
    )
