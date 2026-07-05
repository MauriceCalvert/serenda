"""Range and spacing checks for the piece checker.

Each voice stays in its declared register (range) and adjacent voices stay
within the spacing ceiling at every common offset. Split out of
piece_checker (M008); re-exported from checker.piece_checker.
"""

from common.constants import PIECE_DEFAULT_RANGE
from common.domain import Note

from checker.piece_checker_applicator import (
    _adjacent_voice_pairs,
    for_simultaneous_pairs,
)
from checker.piece_checker_faults import PieceFault, VerticalPair


def _check_ranges(
    by_voice: dict[int, list[Note]],
    voice_ranges: dict[int, tuple[int, int]] | None,
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    for voice, vnotes in sorted(by_voice.items()):
        low, high = (
            voice_ranges.get(voice, PIECE_DEFAULT_RANGE)
            if voice_ranges is not None
            else PIECE_DEFAULT_RANGE
        )
        assert low < high, f"check_piece: invalid range ({low}, {high}) for voice {voice}"
        for n in vnotes:
            if low <= n.pitch <= high:
                continue
            faults.append(PieceFault(
                kind="range",
                onset=n.onset,
                voices=(voice,),
                detail=f"pitch {n.pitch} outside [{low}, {high}]",
            ))
    return faults


def _check_spacing(
    by_voice: dict[int, list[Note]],
    max_spacing_semitones: int,
) -> list[PieceFault]:
    """Adjacent voices (by index) must stay within the spacing ceiling
    at every common offset."""
    def rule(verticals: list[VerticalPair]) -> list[PieceFault]:
        faults: list[PieceFault] = []
        for vp in verticals:
            gap: int = abs(vp.na.pitch - vp.nb.pitch)
            if gap <= max_spacing_semitones:
                continue
            faults.append(PieceFault(
                kind="spacing",
                onset=vp.t,
                voices=(vp.va, vp.vb),
                detail=(
                    f"voices {vp.va}/{vp.vb} are {gap} semitones apart "
                    f"(ceiling {max_spacing_semitones})"
                ),
            ))
        return faults

    return for_simultaneous_pairs(
        by_voice=by_voice, rule=rule, pair_selector=_adjacent_voice_pairs,
    )
