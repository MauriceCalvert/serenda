"""Falsifiable tests for the shared inner-fill core (finding #0156, A007).

Both inner fills (the arpeggio's 846 held voice and the fortspinnung Vordersatz)
now run this one loop, so the loop's four decisions are pinned here with fixtures
it must REJECT: a candidate that would parallel is refused and the next degree
tried; a unit where nothing clears is OMITTED rather than voiced dirty; a sibling's
pitch is never doubled in unison; and a pitch class with no octave in the window is
skipped. The last test pins the voice-leading anchor -- the previous placement, not
a fixed centre -- because that is what makes the arpeggio's windowed seat work.
"""

from fractions import Fraction

from common.domain import Note
from figuration.inner_fill_core import FillPlacement, FillUnit, realise_inner_fill

# Two units a whole note apart; the fill sounds one tone through each.
_UNITS: tuple[FillUnit, ...] = (
    FillUnit(onset=Fraction(0), span=Fraction(1), degree=1),
    FillUnit(onset=Fraction(1), span=Fraction(1), degree=2),
)
# A fixed line rising a whole tone: a fill doubling it at the octave and rising with
# it is a parallel octave, which is exactly what the D013 veto must catch.
_RISING_LINE: list[Note] = [
    Note(pitch=60, onset=Fraction(0), duration=Fraction(1), voice=9, degree=1),
    Note(pitch=62, onset=Fraction(1), duration=Fraction(1), voice=9, degree=2),
]
# Per (degree, unit index) seats. Degree 1 tracks the fixed line in octaves (the
# parallel); degree 2 is a clean alternative; degree 3 has no seat at all.
_SEATS: dict[tuple[int, int], int | None] = {
    (1, 0): 72, (1, 1): 74,
    (2, 0): 72, (2, 1): 73,
    (3, 0): None, (3, 1): None,
}


def _run(*, degrees: tuple[int, ...], others: tuple[list[Note], ...],
         fill_voices: tuple[int, ...] = (5,)) -> list[FillPlacement]:
    """Realise the fixture units with a table-driven seat and a fixed veto set."""
    def _degrees_for(*, unit: FillUnit, index: int, voice: int) -> tuple[int, ...]:
        return degrees

    def _seat(*, unit: FillUnit, index: int, degree: int,
              prev_midi: int | None) -> int | None:
        return _SEATS[(degree, index)]

    def _veto(*, voice: int, emitted: dict[int, list[Note]]) -> tuple[list[Note], ...]:
        return others

    return realise_inner_fill(units=_UNITS, fill_voices=fill_voices,
                              degrees_for=_degrees_for, seat=_seat, veto_against=_veto)


def check_a_clean_fill_sounds_its_first_candidate_in_every_unit() -> None:
    """With nothing to veto against, the best-first degree wins everywhere."""
    placed = _run(degrees=(1, 2), others=())
    assert [(p.midi, p.degree, p.voice) for p in placed] == [(72, 1, 5), (74, 1, 5)]


def check_a_paralleling_candidate_falls_through_to_the_next_degree() -> None:
    """REJECT: degree 1 would move in parallel octaves with the fixed line at the
    second unit, so the fill must sound degree 2 there instead."""
    placed = _run(degrees=(1, 2), others=(_RISING_LINE,))
    assert [(p.midi, p.degree) for p in placed] == [(72, 1), (73, 2)]


def check_a_unit_with_no_clean_candidate_is_omitted() -> None:
    """REJECT: offered ONLY the paralleling degree, the second unit rests -- the
    textbook incomplete chord -- rather than being voiced dirty."""
    placed = _run(degrees=(1,), others=(_RISING_LINE,))
    assert [(str(p.onset), p.midi) for p in placed] == [("0", 72)]


def check_a_degree_with_no_seat_is_skipped() -> None:
    """REJECT: a pitch class with no octave in the window is passed over, not
    emitted as None."""
    placed = _run(degrees=(3, 2), others=())
    assert [(p.midi, p.degree) for p in placed] == [(72, 2), (73, 2)]


def check_a_sibling_pitch_is_never_doubled_in_unison() -> None:
    """REJECT: both fill voices are offered the SAME seat (72) for every degree of
    the first unit, so the second voice rests there rather than doubling the first
    in unison -- and the second unit, where the seats differ, sounds both."""
    placed = _run(degrees=(1, 2), others=(), fill_voices=(5, 6))
    first_unit = [(p.voice, p.midi) for p in placed if p.onset == Fraction(0)]
    second_unit = [(p.voice, p.midi) for p in placed if p.onset == Fraction(1)]
    assert first_unit == [(5, 72)]
    assert second_unit == [(5, 74), (6, 73)]


def check_the_anchor_is_the_previous_placement() -> None:
    """The seat is voice-led: each unit is offered the voice's OWN last sounded
    pitch as its anchor, and None before it has sounded."""
    seen: list[int | None] = []

    def _degrees_for(*, unit: FillUnit, index: int, voice: int) -> tuple[int, ...]:
        return (1,)

    def _seat(*, unit: FillUnit, index: int, degree: int,
              prev_midi: int | None) -> int | None:
        seen.append(prev_midi)
        return _SEATS[(degree, index)]

    def _veto(*, voice: int, emitted: dict[int, list[Note]]) -> tuple[list[Note], ...]:
        return ()

    realise_inner_fill(units=_UNITS, fill_voices=(5,), degrees_for=_degrees_for,
                       seat=_seat, veto_against=_veto)
    assert seen == [None, 72]
