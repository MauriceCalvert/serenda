# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Interior cadences on the woven path (`weave.weave_stamp`): the plan's interior stamps as fixed blocks of the search.

A stamp is its cadence's rendered notes inside its own bars; the search places the first one not yet on the surface
before the next station; its candidates seat the stamp's parts at the octave nearest each part's previous pitch, and
fill the cadence's chord (V, then I over the clausula's bass) in every part the stamp leaves free; a planned rest
never cuts the stamp.

REJECT halves (E007): a cadence rendering a note outside its bars; a stamp the block before it already ran into (no
candidate: the search backtracks); a seating that would cross the stamp's own parts; a support off the chord; a resolution sounding no third of the
tonic (his R7, 2026-10-05: `thirdless_arrival` names its arrival and the seating is never offered).
"""
from fractions import Fraction

import pytest

from common.domain import Note
from common.domain_presence import PresenceRest
from weave.weave_complex import example_a
from weave.weave_note import Placed
from weave.weave_stamp import _seatings, as_heard, pending_stamp, stamp_candidates, woven_stamp
from weave.weave_stamp_chord import chord_support, thirdless_arrival

_Q = Fraction(1, 4)


def _comma() -> list[Note]:
    """A one-bar cadence at bar 5 (4/4) in C: soprano E5 D5 C5 in part 0, bass G3 C3 in part 2."""
    return [Note(pitch=76, onset=Fraction(4), duration=_Q, voice=0, degree=3),
            Note(pitch=74, onset=Fraction(4) + _Q, duration=_Q, voice=0, degree=2),
            Note(pitch=72, onset=Fraction(4) + 2 * _Q, duration=Fraction(3, 8), voice=0, degree=1),
            Note(pitch=55, onset=Fraction(4), duration=Fraction(1, 2), voice=2, degree=5),
            Note(pitch=48, onset=Fraction(9, 2), duration=Fraction(3, 8), voice=2, degree=1)]


def _stamp():
    return woven_stamp(bar=5, bars=1, notes=_comma(), metre=(4, 4), key="C")


def check_a_stamp_is_its_cadence_inside_its_bars() -> None:
    stamp = _stamp()
    assert (stamp.start, stamp.end, stamp.key) == (Fraction(4), Fraction(5), "C")
    assert {p.role for p in stamp.notes} == {"stamp"} and len(stamp.notes) == 5
    late = _comma() + [Note(pitch=60, onset=Fraction(5), duration=_Q, voice=1, degree=1)]
    with pytest.raises(AssertionError, match="outside its bars"):
        woven_stamp(bar=5, bars=1, notes=late, metre=(4, 4), key="C")


def check_the_next_stamp_is_the_first_one_not_yet_placed() -> None:
    first = _stamp()
    assert pending_stamp((first,), [], before=Fraction(6)) == first
    assert pending_stamp((first,), [], before=Fraction(4)) is None, "it starts at the next station, not before"
    assert pending_stamp((first,), list(first.notes), before=Fraction(6)) is None, "already on the surface"


def check_each_part_is_seated_nearest_its_own_line_and_never_crossed() -> None:
    seats = _seatings(_stamp(), {0: 74, 2: 42})   # the bass's line (F#2) is an octave under the planned G3
    bass = [p.pitch for p in seats[0] if p.voice == 2]
    assert bass == [43, 36], "the bass seats an octave down, on its own line"
    for notes in seats:
        assert min(p.pitch for p in notes if p.voice == 0) > max(p.pitch for p in notes if p.voice == 2)


def check_the_free_part_fills_the_cadence_chord() -> None:
    stamp = _stamp()
    block, coord = next(stamp_candidates(cx=example_a(), stamp=stamp, cursor=Fraction(4), last={}, grid=None))
    assert coord[:2] == ("stamp", 5)
    support = sorted((p for p in block if p.role != "stamp"), key=lambda p: p.onset)
    assert support and {p.voice for p in support} == {1}, "only the part the stamp leaves free"
    v_chord, i_chord = {7, 11, 2}, {0, 4, 7}   # G B D, then C E G
    assert all(p.pitch % 12 in (v_chord if p.onset < Fraction(9, 2) else i_chord) for p in support)
    assert not list(stamp_candidates(cx=example_a(), stamp=stamp, cursor=Fraction(4) + _Q, last={}, grid=None)), (
        "a block that ran into the cadence's bars leaves the stamp no candidate")


def check_a_planned_rest_never_cuts_the_stamp_but_cuts_a_woven_note() -> None:
    stamp = _stamp()
    woven = Placed(pitch=64, onset=Fraction(4), duration=Fraction(1), voice=1, degree=1, role="dwell", prov="t",
                   local_key="C")
    rests = (PresenceRest(part=0, start=Fraction(19, 4), end=Fraction(5), cause="entry"),
             PresenceRest(part=1, start=Fraction(19, 4), end=Fraction(5), cause="entry"))
    heard = as_heard([*stamp.notes, woven], grid=None, rests=rests)
    assert [p for p in heard if p.role == "stamp"] == list(stamp.notes), "the cadence sounds as rendered"
    assert [p.duration for p in heard if p.role == "dwell"] == [Fraction(3, 4)], "a woven note keeps its rest"


def check_a_minor_key_dominant_takes_its_leading_tone() -> None:
    """In A minor the V under the clausula's E needs G#, which the natural scale never offers (Bob, AR: a dominant
    with 'no D# at all ... not a cadence'); the support takes the chord's third first."""
    notes = [Note(pitch=71, onset=Fraction(4), duration=Fraction(1, 2), voice=0, degree=2),
             Note(pitch=69, onset=Fraction(9, 2), duration=Fraction(3, 8), voice=0, degree=1),
             Note(pitch=52, onset=Fraction(4), duration=Fraction(1, 2), voice=2, degree=5),
             Note(pitch=45, onset=Fraction(9, 2), duration=Fraction(3, 8), voice=2, degree=1)]
    stamp = woven_stamp(bar=5, bars=1, notes=notes, metre=(4, 4), key="Am")
    support = chord_support(cx=example_a(), block=list(stamp.notes), voice=1, key="Am", prev=None)
    assert support and support[0].pitch % 12 == 8, "the V chord's third is the raised leading tone G#"


def _clausula_on_the_leading_tone() -> list[Note]:
    """A minor at bar 5: the soprano reaches the leading tone G#5 on beat 2.5 over the bass's E (V), then A5 over A (i)."""
    return [Note(pitch=71, onset=Fraction(4), duration=Fraction(3, 8), voice=0, degree=2),
            Note(pitch=80, onset=Fraction(4) + Fraction(3, 8), duration=Fraction(1, 8), voice=0, degree=7),
            Note(pitch=81, onset=Fraction(9, 2), duration=Fraction(3, 8), voice=0, degree=1),
            Note(pitch=52, onset=Fraction(4), duration=Fraction(1, 2), voice=2, degree=5),
            Note(pitch=45, onset=Fraction(9, 2), duration=Fraction(3, 8), voice=2, degree=1)]




def check_a_support_takes_the_leading_tone_and_leaves_it_when_the_clausula_reaches_it() -> None:
    """MUST REJECT both faults: the doubled leading tone (Bob, fugue4 Dm 3 bar 24) -- the support never sounds G# while
    the soprano does -- and the bare-fifth dominant (Bob, C 1 bar 16: "it halts") -- the support takes G# on the
    dominant's downbeat and moves to another tone of the chord where the soprano reaches it."""
    stamp = woven_stamp(bar=5, bars=1, notes=_clausula_on_the_leading_tone(), metre=(4, 4), key="Am")
    support = chord_support(cx=example_a(), block=list(stamp.notes), voice=1, key="Am", prev=None)
    reached = Fraction(4) + Fraction(3, 8)
    assert support[0].onset == Fraction(4) and support[0].pitch % 12 == 8, "V keeps its third G# on its downbeat"
    assert support[0].onset + support[0].duration == reached, "the support leaves G# where the soprano reaches it"
    assert support[1].onset == reached and support[1].pitch % 12 in (4, 11), "then another tone of E-G#-B"
    assert not any(n.pitch % 12 == 8 and n.onset <= reached < n.onset + n.duration for n in support), "no G# twice"


def check_a_leading_tone_already_sounding_is_never_taken() -> None:
    """MUST REJECT: another part sounds G# at the dominant's onset, so the support takes another tone."""
    notes = [Note(pitch=80, onset=Fraction(4), duration=Fraction(1, 2), voice=0, degree=7),
             Note(pitch=81, onset=Fraction(9, 2), duration=Fraction(3, 8), voice=0, degree=1),
             Note(pitch=52, onset=Fraction(4), duration=Fraction(1, 2), voice=2, degree=5),
             Note(pitch=45, onset=Fraction(9, 2), duration=Fraction(3, 8), voice=2, degree=1)]
    stamp = woven_stamp(bar=5, bars=1, notes=notes, metre=(4, 4), key="Am")
    support = chord_support(cx=example_a(), block=list(stamp.notes), voice=1, key="Am", prev=None)
    assert support and support[0].pitch % 12 != 8


def check_a_resolution_with_no_third_is_named_and_one_with_it_is_not() -> None:
    """The comma resolves on C3 at 9/2: a support G4 over it is thirdless (its arrival named), an E4 is not; a third
    sounding only BEFORE the arrival does not count."""
    stamp = _stamp()
    def heard(*support: tuple[int, Fraction, Fraction]) -> list[Placed]:
        return list(stamp.notes) + [Placed(pitch=m, onset=t, duration=d, voice=1, degree=1, role="dwell", prov="s")
                                    for m, t, d in support]
    def arrival(*support: tuple[int, Fraction, Fraction]) -> Fraction | None:
        return thirdless_arrival(key="C", stamp_notes=stamp.notes, end=stamp.end, heard=heard(*support))
    assert arrival((67, Fraction(9, 2), Fraction(1, 2))) == Fraction(9, 2)
    assert arrival((64, Fraction(4), Fraction(1, 2))) == Fraction(9, 2), "a third over V only"
    assert arrival((64, Fraction(9, 2), Fraction(1, 2))) is None
    assert arrival((76, Fraction(19, 4), Fraction(1, 4))) is None, "a third struck inside the resolution"
