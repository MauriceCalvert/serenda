"""tools/nvoice_s1_5b_seams: S1.5b's seam rows, read off hand-built pieces.

The fixture piece is a two-bar spun dialogue span on bars 1-2 (soprano-led: the figure v0 over its peer v1, four half
notes each) and a two-bar pedal span on bars 3-4 in C, soprano-led (the arpeggio v0 in crotchets over the holder v1,
pedal degree 1), each of its bars a WALK (one held note) or a DRONE (the pitch struck every half note) as the fixture
names; a second pedal span on bars 5-6 is added where a seam downstream is read. The spun span's close is one of
three: its last vertical an octave D5/D3 the entry falls from in similar motion onto C5/C3 (`_OCTAVE`); a parallel
octave INSIDE it, E5/E3 -> D5/D3 at 3/2, then an entry onto a fifth (`_INSIDE`); or a fifth G4/C3 whose C3 the holder
re-strikes under a G5 (`_OBLIQUE`). The checker read is the checker's own D013 walk over the whole piece
(`find_pair_parallels`, the authority `check_piece` applies to the voice pair), plus any fault a fixture adds.

Falsifiers (E007), each read as such: an entry in similar motion into an octave ACTS under a walk and is a REFUSAL
under a drone; a parallel inside the previous span alone does not act (only an ADDED parallel counts -- the "any
parallel" reading, the raw seam check, would act); an oblique entry into a fifth does not act; a seam after an acting
pedal span is DOWNSTREAM, a drone there a possible refusal, and its holder is in the ceiling -- and so is one after a
quiet but downstream span (the one-link reading would clear it); a non-adjacent pair fires `gap`; a checker fault with
no seam twin, and a seam parallel the checker lacks, each fire `disagree`; a checker parallel past the span's first bar
is not the seam's; a walk entry off the planned pedal fires `off_pedal` (a drone's does not); a fault of another kind
in the first bar is ignored; a bass-led pedal span is REFUSED; and a refused compose yields its refusal alone.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_s1_5b_seams as seams  # noqa: E402
import plan_census_candidates as candidates  # noqa: E402
from checker.piece_checker_faults import PieceFault  # noqa: E402
from checker.piece_checker_parallels import find_pair_parallels  # noqa: E402
from common.constants import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PEDAL  # noqa: E402
from common.domain import FigurationSpec, GestureCell, Note  # noqa: E402
from common.testing.dto_builders import a_figuration_spec, a_note, a_plan, a_scoring, a_textured  # noqa: E402
from nvoice_s1_5a_render import Piece  # noqa: E402
from realizer.realize_companion_draw import HOLDER_DRONE, HOLDER_WALK  # noqa: E402
from realizer.seam_carry import seam_parallels, span_close  # noqa: E402

_Q, _H = Fraction(1, 4), Fraction(1, 2)
_CELL = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)
WALKS, DRONES = (HOLDER_WALK, HOLDER_WALK), (HOLDER_DRONE, HOLDER_DRONE)
C3, E3 = 48, 52
# (the spun span's top line, its low line, the pedal runner's crotchets per bar) -- module docstring.
_OCTAVE = ((76, 77, 76, 74), (C3, C3, 55, 50), (72, 76, 79, 84))
_INSIDE = ((79, 77, 76, 74), (C3, 55, E3, 50), (67, 72, 76, 79))
_OBLIQUE = ((72, 74, 71, 67), (C3, 55, 55, C3), (79, 84, 88, 91))
Close = tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]


def _spun_spec(*, start: int) -> FigurationSpec:
    return a_textured(spec=replace(a_figuration_spec(start_bar=start, bars=2), figure_family=FIGURE_FAMILY_DIALOGUE,
                                   spun_cell=_CELL), scoring=a_scoring())


def _pedal_spec(*, start: int, holders: tuple[str, ...], lead: int = 0) -> FigurationSpec:
    """A pedal span led by part *lead* (0 the soprano, 1 the bass on the two-part fixture scoring)."""
    spec = a_textured(spec=replace(a_figuration_spec(start_bar=start, bars=len(holders), lead_part=lead),
                                   figure_family=FIGURE_FAMILY_PEDAL), scoring=a_scoring())
    assert spec.texture is not None
    return replace(spec, texture=replace(spec.texture, holder_by_bar=holders))


def _spun_notes(*, close: Close, start: int = 1) -> list[Note]:
    """The spun span's four half notes per voice from bar *start*."""
    top, low, _runner = close
    return [a_note(pitch=p, onset=start - 1 + k * _H, duration=_H, voice=v)
            for v, line in ((0, top), (1, low)) for k, p in enumerate(line)]


def _pedal_notes(*, start: int, holders: tuple[str, ...], runner: tuple[int, ...], holder: int = C3) -> list[Note]:
    """The pedal span's notes from bar *start*: four runner crotchets per bar over the holder -- one whole-bar note
    under a walk, two half notes under a drone."""
    notes: list[Note] = []
    for i, klass in enumerate(holders):
        bar = Fraction(start - 1 + i)
        strikes = 1 if klass == HOLDER_WALK else 2
        notes += [a_note(pitch=p, onset=bar + k * _Q, duration=_Q, voice=0) for k, p in enumerate(runner)]
        notes += [a_note(pitch=holder, onset=bar + Fraction(k, strikes), duration=Fraction(1, strikes), voice=1)
                  for k in range(strikes)]
    return notes


def _piece(*, spans: list[tuple[FigurationSpec, list[Note]]], extra: tuple[PieceFault, ...] = (),
           checked: bool = True) -> Piece:
    """The piece of *spans*, its faults the checker's D013 walk over the whole piece (none where not *checked*) plus
    *extra*."""
    notes = [n for _spec, span in spans for n in span]
    walked = find_pair_parallels(a_notes=[n for n in notes if n.voice == 0], b_notes=[n for n in notes if n.voice == 1],
                                 va=0, vb=1)
    plan = a_plan(genre="fixture_genre", figurations=[spec for spec, _span in spans],
                  total_bars=max(s.start_bar + s.bars - 1 for s, _n in spans))
    return Piece(notes=tuple(notes), faults=(*(walked if checked else ()), *extra), trace="", plan=plan,
                 scoring=a_scoring(), metre=(4, 4), stem="fixture_genre_C_1", tally={},
                 spans={spec.start_bar: tuple(span) for spec, span in spans}, refusal=None)


def _entry(*, close: Close, holders: tuple[str, ...] = WALKS, holder: int = C3, start: int = 3,
           extra: tuple[PieceFault, ...] = (), checked: bool = True) -> Piece:
    """The fixture piece: the spun span with *close* on bars 1-2 and a pedal span of *holders* from bar *start*."""
    return _piece(spans=[(_spun_spec(start=1), _spun_notes(close=close)),
                         (_pedal_spec(start=start, holders=holders),
                          _pedal_notes(start=start, holders=holders, runner=close[2], holder=holder))],
                  extra=extra, checked=checked)


def _fault(*, kind: str = seams.PARALLEL, detail: str = "only the checker reports it",
           onset: Fraction = Fraction(2)) -> PieceFault:
    """A fault only the checker reports; by default at the fixture's pedal entry (bar 3)."""
    return PieceFault(kind=kind, onset=onset, voices=(0, 1), detail=detail)


# ---- the entry vertical ------------------------------------------------------------------------------------------

def check_an_entry_in_similar_motion_into_an_octave_acts_under_a_walk() -> None:
    (row,) = seams.seam_rows(piece=_entry(close=_OCTAVE))
    assert (row["class"], row["adjacent"], row["holder_classes"], row["on_pedal"]) == (
        candidates.SPUN_PEDAL, True, list(WALKS), True)
    assert row["checker_parallel"] == row["seam_parallel"] == [
        ["2", [0, 1], "parallel octaves/unisons: D5/D3 -> C5/C3"]]
    assert (row["agree"], row["acts"], row["refusal"], row["downstream"], row["possible_refusal"]) == (
        True, True, False, False, False)
    assert (row["ceiling"], row["loose_ceiling"], row["stops"]) == (2, 10, []), "two walk notes, eight runner notes"


def check_the_same_entry_under_a_drone_is_a_refusal_and_refuses_the_plan() -> None:
    (row,) = seams.seam_rows(piece=_entry(close=_OCTAVE, holders=DRONES))
    assert (row["acts"], row["refusal"], row["ceiling"], row["stops"]) == (False, True, 0, [seams.STOP_REFUSAL])
    got = seams.plan_rows(piece=_entry(close=_OCTAVE, holders=DRONES))
    assert (got["reachable"], got["refused"], got["ceiling"]) == (True, True, 0)
    walked = seams.plan_rows(piece=_entry(close=_OCTAVE))
    assert (walked["notes"], walked["reachable"], walked["refused"], walked["ceiling"], walked["loose_ceiling"]) == (
        18, True, False, 2, 10)


def check_a_parallel_inside_the_previous_span_alone_does_not_act() -> None:
    """Must-reject the "any parallel" reading: the raw seam check finds the close's own parallel octave at 3/2, but
    only a parallel the entry ADDS is this seam's."""
    piece = _entry(close=_INSIDE)
    assert piece.plan is not None
    raw = seam_parallels(close=span_close(notes=list(piece.spans[1]), spec=piece.plan.figurations[0], voice_count=2),
                         notes=list(piece.spans[3]), runner_voice=0, holder_voice=1)
    assert [f.onset for f in raw] == [Fraction(3, 2)], "the fixture's close carries its own parallel"
    (row,) = seams.seam_rows(piece=piece)
    assert (row["seam_parallel"], row["checker_parallel"], row["acts"], row["stops"]) == ([], [], False, [])


def check_an_oblique_entry_into_a_fifth_does_not_act() -> None:
    """The holder re-strikes its carried C3 while the runner leaps G4 -> G5: fifth to fifth, one voice moving."""
    for holders in (WALKS, DRONES):
        (row,) = seams.seam_rows(piece=_entry(close=_OBLIQUE, holders=holders))
        assert (row["seam_parallel"], row["agree"], row["acts"], row["refusal"], row["ceiling"], row["stops"]) == (
            [], True, False, False, 0, [])


# ---- downstream, gap, off-pedal -----------------------------------------------------------------------------------

@pytest.mark.parametrize("holders, stops, ceiling", [(WALKS, [], 2), (DRONES, [seams.STOP_POSSIBLE_REFUSAL], 4)])
def check_a_seam_after_an_acting_pedal_span_is_downstream(holders: tuple[str, ...], stops: list[str],
                                                          ceiling: int) -> None:
    """The second pedal span enters obliquely (C6/C3 -> C5/C3), so in A it does not act; but a veto would move the
    first span's holder, so its verdict is unknown: downstream, a drone a possible refusal, its holder in the
    ceiling."""
    runner = _OCTAVE[2]
    piece = _piece(spans=[(_spun_spec(start=1), _spun_notes(close=_OCTAVE)),
                          (_pedal_spec(start=3, holders=WALKS), _pedal_notes(start=3, holders=WALKS, runner=runner)),
                          (_pedal_spec(start=5, holders=holders),
                           _pedal_notes(start=5, holders=holders, runner=runner))])
    first, second = seams.seam_rows(piece=piece)
    assert (first["acts"], first["downstream"], second["class"]) == (True, False, candidates.PEDAL_PEDAL)
    assert (second["acts"], second["refusal"], second["downstream"], second["possible_refusal"]) == (
        False, False, True, holders == DRONES)
    assert (second["ceiling"], second["loose_ceiling"], second["stops"]) == (ceiling, ceiling + 8, stops)
    assert seams.plan_rows(piece=piece)["ceiling"] == 2 + ceiling


@pytest.mark.parametrize("holders, ceiling", [(WALKS, 2), (DRONES, 4)])
def check_downstream_carries_through_a_quiet_pedal_span(holders: tuple[str, ...], ceiling: int) -> None:
    """Must-reject the one-link reading (downstream only where the PREVIOUS span acts): the first pedal span acts, the
    second enters obliquely and is downstream but quiet, and the third is STILL downstream -- the second's close is the
    one a veto upstream may move."""
    runner = _OCTAVE[2]
    piece = _piece(spans=[(_spun_spec(start=1), _spun_notes(close=_OCTAVE)),
                          (_pedal_spec(start=3, holders=WALKS), _pedal_notes(start=3, holders=WALKS, runner=runner)),
                          (_pedal_spec(start=5, holders=WALKS), _pedal_notes(start=5, holders=WALKS, runner=runner)),
                          (_pedal_spec(start=7, holders=holders),
                           _pedal_notes(start=7, holders=holders, runner=runner))])
    first, second, third = seams.seam_rows(piece=piece)
    assert [(r["acts"], r["downstream"]) for r in (first, second)] == [(True, False), (False, True)]
    assert (third["acts"], third["downstream"], third["possible_refusal"], third["ceiling"]) == (
        False, True, holders == DRONES, ceiling)
    assert seams.plan_rows(piece=piece)["ceiling"] == 2 + 2 + ceiling


def check_a_seam_after_a_quiet_pedal_span_is_not_downstream() -> None:
    runner = _OBLIQUE[2]
    piece = _piece(spans=[(_spun_spec(start=1), _spun_notes(close=_OBLIQUE)),
                          (_pedal_spec(start=3, holders=WALKS), _pedal_notes(start=3, holders=WALKS, runner=runner)),
                          (_pedal_spec(start=5, holders=DRONES), _pedal_notes(start=5, holders=DRONES, runner=runner))])
    assert [(r["acts"], r["downstream"], r["possible_refusal"], r["stops"]) for r in seams.seam_rows(piece=piece)] == [
        (False, False, False, []), (False, False, False, [])]


def check_a_non_adjacent_pair_fires_the_gap_stop() -> None:
    (row,) = seams.seam_rows(piece=_entry(close=_OBLIQUE, start=4))
    assert (row["prev_start"], row["bar"], row["adjacent"], row["stops"]) == (1, 4, False, [seams.STOP_GAP])


def check_a_walk_entry_off_the_planned_pedal_fires_its_stop() -> None:
    """E3 under a C pedal (degree 1 in C): the walk does not sit on the planned pedal; a drone off it is not this
    stop's (the drone re-strikes what the plan seats)."""
    (row,) = seams.seam_rows(piece=_entry(close=_OBLIQUE, holder=E3))
    assert (row["on_pedal"], row["acts"], row["stops"]) == (False, False, [seams.STOP_OFF_PEDAL])
    (drone,) = seams.seam_rows(piece=_entry(close=_OBLIQUE, holders=DRONES, holder=E3))
    assert (drone["on_pedal"], drone["stops"]) == (False, [])


# ---- the two reads ------------------------------------------------------------------------------------------------

def check_a_checker_fault_with_no_seam_twin_fires_disagree() -> None:
    """Must-reject: the checker reports an entry parallel the pure seam check does not."""
    (row,) = seams.seam_rows(piece=_entry(close=_OBLIQUE, extra=(_fault(),)))
    assert (row["seam_parallel"], row["agree"], row["acts"]) == ([], False, True)
    assert row["stops"] == [seams.STOP_DISAGREE]


def check_a_seam_parallel_the_checker_lacks_fires_disagree() -> None:
    """Must-reject, the other direction: the seam check finds the entry octave, the checker (here: no fault at
    all) does not -- and nothing acts on the seam read alone."""
    (row,) = seams.seam_rows(piece=_entry(close=_OCTAVE, checked=False))
    assert (len(row["seam_parallel"]), row["checker_parallel"], row["agree"], row["acts"], row["stops"]) == (
        1, [], False, False, [seams.STOP_DISAGREE])


def check_a_parallel_past_the_first_bar_is_not_the_seams() -> None:
    """Must-reject an unbounded window: a checker parallel at the pedal span's SECOND bar (a later entry's, or one
    inside the span) is not this seam's, so it neither acts nor disagrees."""
    (row,) = seams.seam_rows(piece=_entry(close=_OBLIQUE, extra=(_fault(onset=Fraction(3)),)))
    assert (row["checker_parallel"], row["agree"], row["acts"], row["stops"]) == ([], True, False, [])


def check_a_fault_of_another_kind_in_the_first_bar_is_not_read() -> None:
    (row,) = seams.seam_rows(piece=_entry(close=_OBLIQUE, extra=(_fault(kind="beat_octaves"),)))
    assert (row["checker_parallel"], row["agree"], row["stops"]) == ([], True, [])


# ---- the classes and the refusals ---------------------------------------------------------------------------------

def check_every_consecutive_pair_is_a_seam_and_only_a_pedal_entry_is_read_further() -> None:
    piece = _piece(spans=[(_spun_spec(start=1), _spun_notes(close=_OBLIQUE)),
                          (_pedal_spec(start=3, holders=WALKS), _pedal_notes(start=3, holders=WALKS,
                                                                            runner=_OBLIQUE[2])),
                          (_spun_spec(start=5), _spun_notes(close=_OBLIQUE, start=5))])
    rows = seams.seam_rows(piece=piece)
    assert [(r["class"], r["adjacent"]) for r in rows] == [(candidates.SPUN_PEDAL, True), (candidates.PEDAL_SPUN, True)]
    assert rows[1] == {"prev_start": 3, "bar": 5, "class": candidates.PEDAL_SPUN, "adjacent": True, "stops": []}


def check_a_bass_led_pedal_span_is_refused() -> None:
    """The checker names a pair top voice first; a runner below its holder would compare the reads in another
    order, so the instrument refuses it rather than report a false disagreement."""
    spec = _pedal_spec(start=3, holders=WALKS, lead=1)
    piece = _piece(spans=[(_spun_spec(start=1), _spun_notes(close=_OBLIQUE)),
                          (spec, _pedal_notes(start=3, holders=WALKS, runner=_OBLIQUE[2]))])
    with pytest.raises(AssertionError, match="runs v1 BELOW its holder v0"):
        seams.seam_rows(piece=piece)


def check_a_refused_compose_yields_its_refusal_alone() -> None:
    refusal = {"type": "AssertionError", "message_first_line": "x", "raised_at": "src/x.py:1"}
    piece = replace(_entry(close=_OBLIQUE), plan=None, notes=(), refusal=refusal)
    assert seams.plan_rows(piece=piece) == {"a_refusal": refusal, "notes": 0, "seams": [], "reachable": False,
                                            "refused": False, "ceiling": 0, "loose_ceiling": 0}
