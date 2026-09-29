"""#0408: the exposition's octave dodge keeps the register order of a shared-body pair.

`dodge_octave` used to price its candidate octaves with no register relation at all (the
`voice_below` flag that enabled a crossing charge defaulted to False and was never passed), so the
counter-subject of duetto G/1005 was seated a minor third UNDER the entering answer -- the cheapest
price, and an inverted pair. Bach never does it: in the four bars from the second voice's entry of
all 21 two-voice movements his 1,035 verticals hold no crossing and no unison, and at the answer's
entry the counter-subject is on its own side in 54 of 54 expositions (the finding's measurement).

The fixtures use that piece's own numbers. Each asserts its precondition -- the crossed octave IS
the cheaper price -- so a pass proves the SCREEN decided, not the pricing: remove the screen, or stop
passing the relation, and the crossed seat wins again.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

import exordium.exordium_span_octave as span_octave
from common.domain import ExordiumEvent, Instrument, Scoring
from common.note_event import NoteEvent
from common.testing.scoring_builders import a_keyboard_scoring
from exordium.exordium_octave import (
    _breaks_register_order,
    _build_onsets,
    shared_body_frame,
)
from exordium.exordium_safe_octave import _find_safe_octave, _score_octave_penalty
from exordium.exordium_span_octave import dodge_octave
from tests.formed_scoring import formed, with_bodies_reversed
from theory.harmony import degrees_to_midi_with_octave

_KEY: str = "G"
_ENTRY: Fraction = Fraction(1)
_DEFAULT_OCTAVE: int = 4


def _events(notes: list[tuple[Fraction, Fraction, int]], voice: int) -> list[NoteEvent]:
    return [NoteEvent(onset=on, duration=dur, pitch=p, channel=voice, velocity=80)
            for on, dur, p in notes]


def _line(event: ExordiumEvent, octave: int) -> list[int]:
    return degrees_to_midi_with_octave(
        degrees=event.degrees, pitch_levels=event.pitch_levels, home_key=_KEY,
        opening_degree=event.degrees[0], opening_octave=octave)


def _price(event: ExordiumEvent, octave: int, answer: list[NoteEvent]) -> float:
    onsets: list[Fraction] = [event.onset + o for o in _build_onsets(durations=event.durations)]
    floor, ceiling = shared_body_frame()
    return _score_octave_penalty(
        my_midi=_line(event, octave), durations=event.durations, other_events=answer,
        my_onsets=onsets, floor=floor, ceiling=ceiling)


# duetto G/1005, bar 2: the tonal answer (voice 1) as the exordium seats it, and the counter-subject
# (voice 0) transported against it -- E D A D over two octaves and a sixth.
_ANSWER_1005: list[NoteEvent] = _events([
    (Fraction(1), Fraction(1, 16), 55), (Fraction(17, 16), Fraction(1, 16), 57),
    (Fraction(9, 8), Fraction(1, 8), 55), (Fraction(5, 4), Fraction(1, 8), 43),
    (Fraction(11, 8), Fraction(1, 8), 42), (Fraction(3, 2), Fraction(1, 4), 42),
    (Fraction(7, 4), Fraction(1, 8), 50), (Fraction(15, 8), Fraction(1, 8), 45),
], voice=1)
_CS_1005: ExordiumEvent = ExordiumEvent(
    voice=0, material="counter_subject_with_answer", onset=_ENTRY,
    degrees=[6, 5, 2, 5], durations=[Fraction(1, 8), Fraction(1, 4), Fraction(1, 8), Fraction(1, 2)],
    pitch_levels=[0, 6, 10, 13])

# duetto G/1004, bar 2: a tonal answer whose head leaps to A5, and a counter-subject that would have
# to sit above it -- no octave keeps the order inside the harpsichord.
_ANSWER_1004: list[NoteEvent] = _events([
    (Fraction(1), Fraction(1, 4), 62), (Fraction(5, 4), Fraction(1, 16), 67),
    (Fraction(21, 16), Fraction(1, 16), 81), (Fraction(11, 8), Fraction(1, 16), 79),
    (Fraction(23, 16), Fraction(1, 4), 69), (Fraction(27, 16), Fraction(1, 16), 69),
    (Fraction(7, 4), Fraction(1, 4), 74),
], voice=1)
_CS_1004: ExordiumEvent = ExordiumEvent(
    voice=0, material="counter_subject_with_answer", onset=_ENTRY,
    degrees=[3, 4, 5, 6, 5, 6, 7, 1],
    durations=[Fraction(1, 8), Fraction(1, 16), Fraction(1, 4), Fraction(1, 8), Fraction(1, 4),
               Fraction(1, 16), Fraction(1, 16), Fraction(1, 16)],
    pitch_levels=[0, 1, 2, 3, 2, 3, 4, 5])


def _consort(low: int, high: int) -> Scoring:
    """Two single-line instruments, each its own body, sharing one wide compass: on `duo_2`, whose two
    bodies are the instruments' (the dodge reads the formation's body order, the parts core's K10)."""
    def inst(name: str, body: str) -> Instrument:
        return Instrument(name=name, sounding_low=low, sounding_high=high, written_low=low,
                          written_high=high, transposition=0, monophonic=True, body=body, stem=name,
                          gm_program=6)
    return formed(Scoring(assignments={0: inst("upper", "player_1"), 1: inst("lower", "player_2")},
                          preferences={0: "high", 1: "low"}), formation="duo_2")


def _dodge(event: ExordiumEvent, answer: list[NoteEvent], scoring: Scoring) -> int | str:
    """The keyboard dodge of *event* (voice 0) against *answer* (voice 1), in the shared-body frame."""
    floor, ceiling = shared_body_frame()
    return dodge_octave(
        rev=event, key=_KEY, octave=_DEFAULT_OCTAVE, voice_events={1: answer},
        floor=floor, ceiling=ceiling, is_own_body=False, scoring=scoring)


def check_order_predicate_rejects_a_crossing_and_a_unison_against_either_side() -> None:
    """The truth table, both directions: a crossing or a unison with an overlapping note of a voice
    seated below (or above) breaks the order; clearing it, or not overlapping it, does not."""
    at: Fraction = Fraction(0)
    quarter: Fraction = Fraction(1, 4)
    one: list[Fraction] = [at]
    dur: list[Fraction] = [quarter]
    below: list[NoteEvent] = _events([(at, quarter, 57)], voice=1)
    above: list[NoteEvent] = _events([(at, quarter, 64)], voice=0)
    later_high: list[NoteEvent] = _events([(quarter, quarter, 72)], voice=1)

    def breaks(pitch: int, *, a: list[NoteEvent], b: list[NoteEvent]) -> bool:
        return _breaks_register_order(
            my_midi=[pitch], my_onsets=one, my_durations=dur, events_above=a, events_below=b)

    assert not breaks(60, a=[], b=below)
    assert breaks(57, a=[], b=below), "a unison with the voice below must break the order"
    assert breaks(55, a=[], b=below), "sounding under the voice below must break the order"
    assert not breaks(60, a=[], b=later_high), "a note that never overlaps constrains nothing"
    assert not breaks(60, a=above, b=[])
    assert breaks(64, a=above, b=[]), "a unison with the voice above must break the order"
    assert breaks(67, a=above, b=[]), "sounding over the voice above must break the order"


def check_shared_body_counter_subject_is_seated_above_the_answer() -> None:
    """Keyboard hands (one body): the cheapest octave, 2, puts E3 under the answer's G3; the dodge
    must seat octave 3 instead, E4 D5 A5 D6, the only octave that keeps the order in compass."""
    assert _line(_CS_1005, 2) == [52, 62, 69, 74] and _line(_CS_1005, 3) == [64, 74, 81, 86]
    assert _price(_CS_1005, 2, _ANSWER_1005) < _price(_CS_1005, 3, _ANSWER_1005), (
        "precondition: the inverted seat must be the cheaper price, or this fixture has no teeth")
    chosen: int | str = _dodge(_CS_1005, _ANSWER_1005, a_keyboard_scoring(voice_count=2))
    assert chosen == 3, f"the counter-subject was seated at octave {chosen}, not above the answer"


def check_distinct_bodies_may_cross() -> None:
    """Two instruments (two bodies): register inversion is idiomatic (L004), so nothing screens the
    order and the cheaper crossed seat stands. Proves the screen is keyed by body, not applied to
    every pair."""
    consort: Scoring = _consort(low=36, high=100)
    chosen: int | str = dodge_octave(
        rev=_CS_1005, key=_KEY, octave=_DEFAULT_OCTAVE, voice_events={1: _ANSWER_1005},
        floor=36, ceiling=100, is_own_body=True, scoring=consort)
    assert chosen == 2, f"a distinct-body pair was screened: octave {chosen}, expected the crossed 2"


def check_no_seat_refuses_by_name() -> None:
    """Keyboard hands against an answer that climbs to A5: octaves 1-4 meet or cross it and 5-7
    leave the harpsichord, so there is no seat -- the search returns its refusal, naming each
    octave's reason, rather than the inverted octave 2 it used to pick (L021); the exposition then
    tries its next register before it refuses (#0464)."""
    onsets: list[Fraction] = [_ENTRY + o for o in _build_onsets(durations=_CS_1004.durations)]
    assert _breaks_register_order(
        my_midi=_line(_CS_1004, 2), my_onsets=onsets, my_durations=_CS_1004.durations,
        events_above=[], events_below=_ANSWER_1004), "precondition: the old seat inverts the pair"
    refusal: int | str = _dodge(_CS_1004, _ANSWER_1004, a_keyboard_scoring(voice_count=2))
    assert isinstance(refusal, str) and "no opening octave seats this line" in refusal, refusal


def check_the_register_relation_cannot_be_omitted() -> None:
    """The defect was a relation defaulted OFF and never passed. The compass and both order lists are
    required (L031), so a caller that forgets them fails at the call instead of seating blind."""
    floor, ceiling = shared_body_frame()
    with pytest.raises(TypeError):
        _find_safe_octave(  # type: ignore[call-arg]
            degrees=[1, 1], pitch_levels=[0, 7], durations=[Fraction(1, 4), Fraction(1, 4)],
            other_events=[], home_key="C", default_octave=4)
    with pytest.raises(TypeError):
        dodge_octave(  # type: ignore[call-arg]
            rev=_CS_1005, key=_KEY, octave=_DEFAULT_OCTAVE, voice_events={1: _ANSWER_1005},
            floor=floor, ceiling=ceiling, is_own_body=False)


def check_the_band_cannot_be_omitted() -> None:
    """The band is REQUIRED (nvoice_parts.md S10.6 item 120: a default band is a fallback): a caller that
    passes the compass and both order lists but no floor or ceiling fails at the call."""
    floor, ceiling = shared_body_frame()
    common: dict = dict(
        degrees=[1, 1], pitch_levels=[0, 7], durations=[Fraction(1, 4), Fraction(1, 4)], other_events=[],
        home_key="C", default_octave=4, compass=(0, 127), events_above=[], events_below=[])
    assert isinstance(_find_safe_octave(**common, floor=floor, ceiling=ceiling), int), "precondition: a seat"
    with pytest.raises(TypeError):
        _find_safe_octave(**common, ceiling=ceiling)  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        _find_safe_octave(**common, floor=floor)  # type: ignore[call-arg]


def _sides(monkeypatch: pytest.MonkeyPatch, scoring: Scoring) -> tuple[list[NoteEvent], list[NoteEvent]]:
    """The (events_above, events_below) the dodge hands the octave search for the counter-subject (voice 0)
    against the answer (voice 1) on *scoring*: the side each same-body voice is seated on."""
    seen: dict[str, list[NoteEvent]] = {}

    def capture(**kwargs: object) -> int:
        seen["above"], seen["below"] = kwargs["events_above"], kwargs["events_below"]  # type: ignore[assignment]
        return _DEFAULT_OCTAVE

    monkeypatch.setattr(span_octave, "_find_safe_octave", capture)
    _dodge(_CS_1005, _ANSWER_1005, scoring)
    return seen["above"], seen["below"]


def check_the_side_comes_from_the_body_order_not_the_voice_index(monkeypatch: pytest.MonkeyPatch) -> None:
    """S69 (the parts core's K10): a voice sharing the line's body sits ABOVE it when the body's declared
    order seats it higher (`Formation.partner_side`), never because its index is lower. On keyboard_2 the
    answer (voice 1) is below the counter-subject; read bottom to top, the same body seats it above.
    Falsifiable: the index rule gives the reversed body the keyboard's sides."""
    keyboard: Scoring = a_keyboard_scoring(voice_count=2)
    assert _sides(monkeypatch, keyboard) == ([], _ANSWER_1005)
    assert keyboard.formation is not None
    reversed_body: Scoring = replace(keyboard, formation=with_bodies_reversed(keyboard.formation))
    assert _sides(monkeypatch, reversed_body) == (_ANSWER_1005, [])


def check_a_formation_less_scoring_is_refused_where_bodies_are_read() -> None:
    """The side comes from the scoring's formation, so a scoring with none is refused by name once the
    line overlaps another voice, never read by index."""
    bare: Scoring = replace(a_keyboard_scoring(voice_count=2), formation=None)
    with pytest.raises(AssertionError, match="carries no formation"):
        _dodge(_CS_1005, _ANSWER_1005, bare)
