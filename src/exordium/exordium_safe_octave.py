"""Collision-dodging opening-octave search for the exordium writer.

Split out of ``exordium_writer`` (M008 size). ``_find_safe_octave`` walks the candidate
octaves, keeps only the SEATS (``_seat_line``: the line sounds on its instrument and keeps
its register order against the voices sharing its body), prices each seat with
``_score_octave_penalty`` (a pure per-octave cost) and keeps the cheapest;
``exordium_writer`` re-imports ``_find_safe_octave`` so callers resolve unchanged. The
pricing constants and the collision/order primitives live in ``exordium_octave`` and are
imported here; the band is always the caller's (a required argument)."""
from fractions import Fraction

from common.note_event import NoteEvent as _Event
from theory.harmony import degrees_to_midi_or_none
from exordium.exordium_octave import (
    CEILING_EXCESS_LINEAR,
    CEILING_EXCESS_QUADRATIC,
    FLOOR_DEFICIT_LINEAR,
    _breaks_register_order,
    _build_onsets,
    _has_collision_with_events,
    _octaves_in_band,
)

# Mean vertical gap to the other voice beyond this many semitones (two octaves)
# is penalised: the old weights happily parked the answer 3-4 octaves below the
# subject to dodge a 3-semitone collision.
_GAP_PENALTY_THRESHOLD_ST: float = 24.0
_COLLISION_PENALTY: float = 1000.0
_GAP_EXCESS_PENALTY: float = 100.0
# How a refusal to seat is fixed: the tail of the exposition's no-seat assert (#0464).
NO_SEAT_FIX: str = (
    "A seat must sound inside valid MIDI and the instrument's compass (L003) and keep its "
    "register order against every voice sharing its body, never on or across one (L004, #0408). "
    "Fix the line or the seat that produced it (the voice it sounds against, the subject draw); "
    "never seat an unplayable or inverted octave (L021, fallback is a sin)"
)


def _seat_line(
    *,
    oct: int,
    degrees: list[int],
    pitch_levels: list[int],
    alteration: list[int] | None,
    durations: list[Fraction],
    home_key: str,
    my_onsets: list[Fraction],
    compass: tuple[int, int],
    events_above: list[_Event],
    events_below: list[_Event],
) -> list[int] | str:
    """The line opened at *oct* when it is a SEAT, else the reason it is not.

    The line is judged as it SOUNDS, its own *alteration* added: the answer and its transported
    countersubject carry the answer key's accidentals (#0436), and a countersubject whose natural F
    sat on the harpsichord's F6 sounded F-sharp 6 over the answer (inventions C/1008 and Am/1001,
    2026-09-30). Not a seat when a note leaves valid MIDI [0, 127] (#0395) or the voice's playable
    *compass* -- a physical bound EXCLUDES an octave, it is never priced (L003) -- or when
    the line leaves its register order against a voice sharing its body
    (`_breaks_register_order`, L004, #0408). The conversion reads the SCREENING
    `degrees_to_midi_or_none`, as the three sibling sweeps in `exordium_octave` do."""
    line: list[int] | None = degrees_to_midi_or_none(
        degrees=degrees,
        pitch_levels=pitch_levels,
        home_key=home_key,
        opening_degree=degrees[0],
        opening_octave=oct,
        alterations=alteration,
    )
    if line is None:
        return "leaves MIDI [0, 127]"
    if min(line) < compass[0] or max(line) > compass[1]:
        return f"spans {min(line)}..{max(line)}, outside the compass"
    if _breaks_register_order(
        my_midi=line, my_onsets=my_onsets, my_durations=durations,
        events_above=events_above, events_below=events_below,
    ):
        return "meets or crosses a voice sharing its body"
    return line


def _score_octave_penalty(
    my_midi: list[int],
    durations: list[Fraction],
    other_events: list[_Event],
    my_onsets: list[Fraction],
    floor: int,
    ceiling: int,
) -> float:
    """The blended cost of a SEAT (a line `_seat_line` admitted) against *other_events*:
    a fixed collision charge, superlinear ceiling-excess + linear floor-deficit register
    pricing, and a charge for hanging more than two octaves below the other voice. Pure --
    no caller state is mutated. The register ORDER is not priced here: a seat that breaks
    it is not a seat (#0408)."""
    collision: bool = _has_collision_with_events(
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
    *,
    alteration: list[int] | None,
    compass: tuple[int, int],
    events_above: list[_Event],
    events_below: list[_Event],
    start: Fraction = Fraction(0),
    floor: int,
    ceiling: int,
    band_is_hard: bool = False,
) -> int | str:
    """The opening octave that avoids collisions with already-rendered events, or -- when no
    octave is a seat -- the refusal naming each octave's reason, which the exposition reads to seat
    itself as one decision before anything refuses (#0464).

    Only a SEAT is ever priced (`_seat_line`): its line sounds inside valid MIDI and the
    voice's playable *compass* (L003), and keeps its register order against every voice
    sharing its body -- strictly below each overlapping note in *events_above*, strictly
    above each in *events_below* (L004, #0408). Those three inputs are REQUIRED: the
    relation this search once took as a defaulted-off `voice_below` flag was never passed,
    and the exposition seated its counter-subject a third under the answer (duetto G/1005).

    *floor* / *ceiling* are the candidate voice's register band, REQUIRED (a default band is a
    fallback, nvoice_parts.md S10.6 item 120): the shared-body frame for a voice sharing its body
    (`exordium_octave.shared_body_frame`), its own instrument's band for a consort line
    (`exordium_span_register.band`). When *band_is_hard* (a consort voice
    rides its own instrument, so the band IS its hard compass, #0079/R014),
    any octave whose line leaves [floor, ceiling] is excluded outright as
    long as some octave keeps the line in band -- the collision dodge may
    never drive a consort line off its instrument. The keyboard frame floor
    is a SOFT preference (the left hand lives below it), so the keyboard
    leaves band_is_hard False and the historic soft pricing stands --
    byte-identical. Voice-agnostic (D011).

    When NO octave in the sweep is a seat, this returns the refusal naming the line and each
    octave's reason, never an unplayable or inverted octave (L021)."""
    assert floor < ceiling, (
        f"_find_safe_octave: band floor {floor} must be below ceiling "
        f"{ceiling}; fix the instrument compass passed by the caller"
    )
    my_onsets: list[Fraction] = [start + o for o in _build_onsets(durations=durations)]
    in_band_octaves: set[int] = (
        _octaves_in_band(
            degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
            floor=floor, ceiling=ceiling, alteration=alteration,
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
    not_seats: list[str] = []
    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = default_octave + direction * offset
            if oct < 1 or oct > 7 or (allowed is not None and oct not in allowed):
                # Outside the octave grid, or excluded by the consort-compass hard
                # bound (R014) while a compliant octave exists.
                continue
            seat: list[int] | str = _seat_line(
                oct=oct, degrees=degrees, pitch_levels=pitch_levels, alteration=alteration,
                durations=durations,
                home_key=home_key, my_onsets=my_onsets, compass=compass,
                events_above=events_above, events_below=events_below,
            )
            if isinstance(seat, str):
                not_seats.append(f"octave {oct} {seat}")
                continue
            penalty: float = _score_octave_penalty(
                my_midi=seat, durations=durations, other_events=other_events,
                my_onsets=my_onsets, floor=floor, ceiling=ceiling,
            )
            if penalty < best_penalty:
                best_penalty = penalty
                best_oct = oct
            if penalty == 0.0:
                return oct
    # Nothing in the sweep is a seat. `allowed` is not None only on the consort path, where
    # `best_oct` was pre-seeded from `in_band_octaves` -- a line inside its own instrument's
    # band sounds, and a voice alone on its body has no register order to keep -- so that
    # seat is viable and this does not fire. Otherwise there is no octave to return, and
    # inventing one would be a fallback (L021): return the refusal, naming each octave's reason.
    # The sweep revisits the default octave at every offset (direction 0), so the message names
    # each reason once.
    if best_penalty < float("inf") or allowed is not None:
        return best_oct
    return (
        f"no opening octave seats this line -- opening degree {degrees[0]}, "
        f"key {home_key}, onset {start}, default octave {default_octave}, compass "
        f"[{compass[0]}, {compass[1]}]: {'; '.join(dict.fromkeys(not_seats))}"
    )
