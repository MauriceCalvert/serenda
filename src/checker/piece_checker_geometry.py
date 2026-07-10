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


def _check_physical_leaps(
    by_voice: dict[int, list[Note]],
    voice_max_leap: dict[int, int | None] | None,
) -> list[PieceFault]:
    """Each voice's consecutive melodic move must fit its instrument's PHYSICAL
    leap ceiling (`VoiceCapability.max_leap`, the carrying actuator's
    `actuators[].max_leap`): a wider move is unplayable on that body.

    Distinct from the STYLISTIC affect ceiling
    (`interval_vocabulary.max_leap_semitones`), which the subject generator
    clamps at GENERATION -- the two bind at different stages (playability.md
    S10), so this checks only the hard physical limit and never flags a
    legitimate cadential leap that merely exceeds an affect preference. A voice
    with no declared ceiling (`voice_max_leap` None, or the per-voice entry None)
    is skipped, so the keyboard corpus and partial fixtures are unchanged."""
    if voice_max_leap is None:
        return []
    faults: list[PieceFault] = []
    for voice, vnotes in sorted(by_voice.items()):
        ceiling: int | None = voice_max_leap.get(voice)
        if ceiling is None:
            continue
        ordered: list[Note] = sorted(vnotes, key=lambda n: (n.onset, n.pitch))
        for prev, cur in zip(ordered, ordered[1:]):
            leap: int = abs(cur.pitch - prev.pitch)
            if leap <= ceiling:
                continue
            faults.append(PieceFault(
                kind="physical_leap",
                onset=cur.onset,
                voices=(voice,),
                detail=(
                    f"leap {prev.pitch}->{cur.pitch} = {leap} semitones exceeds "
                    f"the instrument's physical ceiling {ceiling} on voice {voice}"
                ),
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
