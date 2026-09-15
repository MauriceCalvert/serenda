"""Collision-dodging opening-octave search for the exordium writer.

Split out of ``exordium_writer`` (M008 size). ``_find_safe_octave`` scores each
candidate octave with ``_score_octave_penalty`` (a pure per-octave cost) and keeps
the cheapest; ``exordium_writer`` re-imports ``_find_safe_octave`` so callers resolve
unchanged. The band constants and the collision/crossing primitives live in
``exordium_octave`` and are imported here."""
from fractions import Fraction

from common.note_event import NoteEvent as _Event
from theory.harmony import degrees_to_midi_or_none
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
) -> float | None:
    """The blended cost of opening this voice at *oct* against *other_events*:
    a fixed collision charge, a per-note crossing charge (only when
    *voice_below*), superlinear ceiling-excess + linear floor-deficit register
    pricing, and a charge for hanging more than two octaves below the other
    voice. Pure -- no caller state is mutated.

    None when the line does not FIT at *oct* -- some note leaves valid MIDI
    [0, 127]. That is a physical bound, so it excludes the octave from the
    search rather than pricing it (L003, #0395): a seat that cannot sound is
    not a cheap seat, it is not a seat. The conversion therefore reads the
    SCREENING `degrees_to_midi_or_none`, the variant written for exactly this
    octave-fit probe, as the three sibling sweeps in `exordium_octave`
    (`_least_breach_octave`, `_pick_voice_octave`, `_octaves_in_band`) already
    do; the strict converter asserted here and aborted the compose instead
    (duetto G/1005: the counter-subject transported against the answer,
    probed at octave 7)."""
    my_midi: list[int] | None = degrees_to_midi_or_none(
        degrees=degrees,
        pitch_levels=pitch_levels,
        home_key=home_key,
        opening_degree=degrees[0],
        opening_octave=oct,
    )
    if my_midi is None:
        return None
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


def _allowed_octaves(
    *,
    in_band_octaves: set[int],
    band_is_hard: bool,
) -> set[int] | None:
    """The hard-constrained octave set the collision dodge may pick from, or
    None when no hard filter applies. The one Tier-1 physical filter is the
    consort compass (*band_is_hard*, R014/#0079): range is never relaxed."""
    return set(in_band_octaves) if band_is_hard and in_band_octaves else None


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

    Separately from that band, an octave whose line leaves valid MIDI [0, 127]
    is EXCLUDED from the sweep at every call, hard band or not (L003, #0395):
    `_score_octave_penalty` returns None for it. This cannot change a piece that
    composes today -- pricing such an octave asserted and aborted the compose, so
    no surviving output ever depended on one -- and when NO octave in the sweep
    can sound, this refuses naming the seat rather than returning an unplayable
    one."""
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
    )
    # Default to an allowed octave when a hard filter applies and one exists, so
    # a default_octave that itself breaches a hard bound is never the fallback
    # (R014). Nearest to the requested default, ties to the lower octave.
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
                # The consort-compass hard bound (R014) excludes this octave
                # while a compliant one exists -- never let the dodge breach it.
                continue
            penalty: float | None = _score_octave_penalty(
                oct=oct, degrees=degrees, pitch_levels=pitch_levels,
                durations=durations, other_events=other_events,
                home_key=home_key, my_onsets=my_onsets,
                voice_below=voice_below, floor=floor, ceiling=ceiling,
            )
            if penalty is None:
                # The line leaves valid MIDI at this octave: a physical bound
                # EXCLUDES the candidate, it does not price it (L003, #0395).
                continue
            if penalty < best_penalty:
                best_penalty = penalty
                best_oct = oct
            if penalty == 0.0:
                return oct
    # Nothing in the sweep could sound. `allowed` is not None only on the consort
    # path, where `best_oct` was pre-seeded from `in_band_octaves` -- a line inside
    # [floor, ceiling] is inside MIDI by construction, so that seat is viable and
    # this does not fire. Otherwise there is no octave to return, and inventing one
    # would be a fallback (L021): refuse, naming the seat.
    assert best_penalty < float("inf") or allowed is not None, (
        f"_find_safe_octave: no opening octave seats this line in valid MIDI -- "
        f"opening degree {degrees[0]}, key {home_key}, default octave "
        f"{default_octave}, band [{floor}, {ceiling}]; every octave of "
        f"{default_octave - 3}..{default_octave + 3} (clamped to 1..7) drives a note "
        f"outside [0, 127]. Fix the line or the seat that produced it; never price an "
        f"unplayable octave, and never seat one (L003/L021, fallback is a sin)"
    )
    return best_oct
