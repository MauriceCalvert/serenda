"""Collision-dodging opening-octave search for the exordium writer.

Split out of ``exordium_writer`` (M008 size). ``_find_safe_octave`` scores each
candidate octave with ``_score_octave_penalty`` (a pure per-octave cost) and keeps
the cheapest; ``exordium_writer`` re-imports ``_find_safe_octave`` so callers resolve
unchanged. The band constants and the collision/crossing primitives live in
``exordium_octave`` and are imported here."""
from fractions import Fraction

from common.note_event import NoteEvent as _Event
from theory.harmony import degrees_to_midi_with_octave
from exordium.exordium_octave import (
    CEILING_EXCESS_LINEAR,
    CEILING_EXCESS_QUADRATIC,
    FLOOR_DEFICIT_LINEAR,
    SUBJECT_MIDI_CEILING,
    SUBJECT_MIDI_FLOOR,
    _build_onsets,
    _count_crossings,
    _has_collision_with_events,
    _octaves_in_band,
)

# Mean vertical gap to the other voice beyond this many semitones (two octaves)
# is penalised: the old weights happily parked the answer 3-4 octaves below the
# subject to dodge a 3-semitone collision.
_GAP_PENALTY_THRESHOLD_ST: float = 24.0
_COLLISION_PENALTY: float = 1000.0
_CROSSING_PENALTY: float = 500.0
_GAP_EXCESS_PENALTY: float = 100.0


def _score_octave_penalty(
    oct: int,
    degrees: list[int],
    pitch_levels: list[int],
    durations: list[Fraction],
    other_events: list[_Event],
    home_key: str,
    my_onsets: list[Fraction],
    voice_below: bool,
    floor: int,
    ceiling: int,
) -> float:
    """The blended cost of opening this voice at *oct* against *other_events*:
    a fixed collision charge, a per-note crossing charge (only when
    *voice_below*), superlinear ceiling-excess + linear floor-deficit register
    pricing, and a charge for hanging more than two octaves below the other
    voice. Pure -- no caller state is mutated."""
    my_midi: list[int] = degrees_to_midi_with_octave(
        degrees=degrees,
        pitch_levels=pitch_levels,
        home_key=home_key,
        opening_degree=degrees[0],
        opening_octave=oct,
    )
    collision: bool = _has_collision_with_events(
        my_midi=my_midi,
        my_onsets=my_onsets,
        my_durations=durations,
        other_events=other_events,
    )
    crossing: int = 0
    if voice_below:
        crossing = _count_crossings(
            my_midi=my_midi,
            my_onsets=my_onsets,
            my_durations=durations,
            other_events=other_events,
        )
    ceiling_excess: int = max(0, max(my_midi) - ceiling)
    floor_deficit: int = max(0, floor - min(my_midi))
    gaps: list[int] = []
    for i, m_on in enumerate(my_onsets):
        for ev in other_events:
            if ev.onset <= m_on < ev.onset + ev.duration:
                gaps.append(abs(my_midi[i] - ev.pitch))
                break
    mean_gap: float = sum(gaps) / len(gaps) if gaps else 0.0
    gap_excess: float = max(0.0, mean_gap - _GAP_PENALTY_THRESHOLD_ST)
    return (
        _COLLISION_PENALTY * int(collision)
        + _CROSSING_PENALTY * crossing
        + CEILING_EXCESS_LINEAR * ceiling_excess
        + CEILING_EXCESS_QUADRATIC * ceiling_excess * ceiling_excess
        + FLOOR_DEFICIT_LINEAR * floor_deficit
        + _GAP_EXCESS_PENALTY * gap_excess
    )


def _seam_ok_octaves(
    *,
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    seam_prev_pitch: int,
    seam_max_leap: int,
) -> set[int]:
    """The opening octaves whose FIRST note stays within *seam_max_leap*
    semitones of *seam_prev_pitch* (the voice's preceding sounded note).

    The entry seam -- a voice's last note under one event abutting its first
    under the next -- is a melodic move the carrying actuator must physically
    make (#0150). *seam_max_leap* is the actuator's own ceiling
    (VoiceCapability.max_leap, the one the piece checker's physical_leap fault
    enforces), so the octave chooser prevents at source (D010) exactly what the
    guard would otherwise reject (L003 Tier-1 physical bound)."""
    ok: set[int] = set()
    for octave in range(1, 8):
        first: int = degrees_to_midi_with_octave(
            degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
            opening_degree=degrees[0], opening_octave=octave,
        )[0]
        if abs(first - seam_prev_pitch) <= seam_max_leap:
            ok.add(octave)
    return ok


def _allowed_octaves(
    *,
    in_band_octaves: set[int],
    band_is_hard: bool,
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    seam_prev_pitch: int | None,
    seam_max_leap: int | None,
) -> set[int] | None:
    """The hard-constrained octave set the collision dodge may pick from, or
    None when no hard filter applies. Two Tier-1 physical filters compose: the
    consort compass (*band_is_hard*, R014/#0079) and the entry-seam leap
    ceiling (#0150, L003). When both bind, the intersection is used if it is
    non-empty; otherwise the compass wins -- range is never relaxed (R014),
    the seam is the softer of the two hard bounds."""
    allowed: set[int] | None = (
        set(in_band_octaves) if band_is_hard and in_band_octaves else None
    )
    if seam_prev_pitch is None or seam_max_leap is None:
        return allowed
    seam_ok: set[int] = _seam_ok_octaves(
        degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
        seam_prev_pitch=seam_prev_pitch, seam_max_leap=seam_max_leap,
    )
    if not seam_ok:
        return allowed
    if allowed is None:
        return seam_ok
    return (allowed & seam_ok) or allowed


def _find_safe_octave(
    degrees: list[int],
    pitch_levels: list[int],
    durations: list[Fraction],
    other_events: list[_Event],
    home_key: str,
    default_octave: int,
    start: Fraction = Fraction(0),
    voice_below: bool = False,
    floor: int = SUBJECT_MIDI_FLOOR,
    ceiling: int = SUBJECT_MIDI_CEILING,
    band_is_hard: bool = False,
    seam_prev_pitch: int | None = None,
    seam_max_leap: int | None = None,
) -> int:
    """Find an opening octave that avoids collisions with already-rendered events.

    When *voice_below* is True the candidate voice must stay strictly below
    *other_events* (L004).  Crossings are penalised at 500 per crossing note.

    *floor* / *ceiling* are the candidate voice's compass band, defaulting to
    the keyboard-wide tessitura band. When *band_is_hard* (a consort voice
    rides its own instrument, so the band IS its hard compass, #0079/R014),
    any octave whose line leaves [floor, ceiling] is excluded outright as
    long as some octave keeps the line in band -- the collision dodge may
    never drive a consort line off its instrument. The keyboard frame floor
    is a SOFT preference (the left hand lives below it), so the keyboard
    leaves band_is_hard False and the historic soft pricing stands --
    byte-identical. Voice-agnostic (D011).

    *seam_prev_pitch* / *seam_max_leap* (#0150): when the voice continues from
    an earlier event, the chosen octave must keep this event's first note
    within the carrying actuator's physical leap ceiling of that preceding note
    -- a Tier-1 physical bound (L003) the octave chooser honours at source
    (D010) so the exposition seam can never hand the checker an unplayable
    leap. Any octave that keeps SOME candidate within the ceiling excludes the
    ceiling-breaching octaves outright; the soft collision/crossing pricing
    then decides among the survivors."""
    assert floor < ceiling, (
        f"_find_safe_octave: band floor {floor} must be below ceiling "
        f"{ceiling}; fix the instrument compass passed by the caller"
    )
    my_onsets: list[Fraction] = [start + o for o in _build_onsets(durations=durations)]
    in_band_octaves: set[int] = (
        _octaves_in_band(
            degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
            floor=floor, ceiling=ceiling,
        )
        if band_is_hard else set()
    )
    allowed: set[int] | None = _allowed_octaves(
        in_band_octaves=in_band_octaves, band_is_hard=band_is_hard,
        degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
        seam_prev_pitch=seam_prev_pitch, seam_max_leap=seam_max_leap,
    )
    # Default to an allowed octave when a hard filter applies and one exists, so
    # a default_octave that itself breaches a hard bound is never the fallback
    # (R014/#0150). Nearest to the requested default, ties to the lower octave.
    best_oct: int = default_octave
    if allowed is not None and default_octave not in allowed:
        best_oct = min(allowed, key=lambda o: (abs(o - default_octave), o))
    best_penalty: float = float("inf")
    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = default_octave + direction * offset
            if oct < 1 or oct > 7:
                continue
            if allowed is not None and oct not in allowed:
                # A hard bound (consort compass, R014; or the entry-seam leap
                # ceiling, #0150) excludes this octave while a compliant one
                # exists -- never let the collision dodge breach it.
                continue
            penalty: float = _score_octave_penalty(
                oct=oct, degrees=degrees, pitch_levels=pitch_levels,
                durations=durations, other_events=other_events,
                home_key=home_key, my_onsets=my_onsets,
                voice_below=voice_below, floor=floor, ceiling=ceiling,
            )
            if penalty < best_penalty:
                best_penalty = penalty
                best_oct = oct
            if penalty == 0.0:
                return oct
    return best_oct
