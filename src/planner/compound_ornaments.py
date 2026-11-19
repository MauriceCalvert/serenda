"""Written-out compound ornaments within one selected harmonic host."""

from dataclasses import replace
from fractions import Fraction

from common.constants_cadence import ORNAMENT_INVERTED_TURN, ORNAMENT_MORDENT, ORNAMENT_TRILL
from common.domain import HarmonicGrid, Note
from output.ornament_realise import realise_ornaments, realise_turn, turn_attack_duration
from planner.written_ornaments import _CRUSH, _SLIDE_UNIT, _slot, ascending_slide, long_appoggiatura

_COMPOUND_JOIN: Fraction = Fraction(1, 8)


def _with_trill(host: Note, grid: HarmonicGrid, prefix: list[Note]) -> list[Note]:
    """Join a written prefix to at least two cycles of an upper-start trill."""
    onset = prefix[-1].onset + prefix[-1].duration
    duration = host.onset + host.duration - onset
    assert duration >= _COMPOUND_JOIN, "a compound trill needs at least two cycles after its prefix"
    tail = replace(host, onset=onset, duration=duration, ornament=ORNAMENT_TRILL)
    return prefix + [
        replace(note, local_key=prefix[-1].local_key)
        for note in realise_ornaments(notes=[tail], grid=grid)
    ]


def prefixed_trill(host: Note, grid: HarmonicGrid, *, from_below: bool) -> list[Note]:
    """Preface an upper-start trill with a turn beginning at either neighbour."""
    _slot(host, grid)
    sign = ORNAMENT_INVERTED_TURN if from_below else None
    prefix = realise_turn(replace(host, duration=_COMPOUND_JOIN, ornament=sign), grid)
    return _with_trill(host, grid, prefix)


def appoggiatura_with_mordent(host: Note, grid: HarmonicGrid) -> list[Note]:
    """Lean from below, then put a lower mordent on the resolution."""
    lean, main = long_appoggiatura(host, grid, from_below=True)
    unit = turn_attack_duration(main.duration)
    assert unit >= _SLIDE_UNIT and (unit / _CRUSH).denominator == 1, (
        "the resolution must fit a mordent with at least 32nd-note attack spacing")
    return [lean, *realise_ornaments(notes=[replace(main, ornament=ORNAMENT_MORDENT)], grid=grid)]


def slide_with_trill(host: Note, grid: HarmonicGrid) -> list[Note]:
    """Ascend from two steps below, touch the main note, and continue into the trill."""
    _slot(host, grid)
    prefix = ascending_slide(replace(host, duration=_COMPOUND_JOIN), grid)
    return _with_trill(host, grid, prefix)
