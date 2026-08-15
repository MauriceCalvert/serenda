"""Range and physical-leap checks for the piece checker.

Each voice stays in its declared register (range) and within its instrument's
physical leap ceiling. Split out of piece_checker (M008); re-exported from
checker.piece_checker.

(Vertical SPACING is no longer checked: the operator removed the spacing ceiling
gate 2026-07-11 -- Bach's own WTC preludes routinely exceed it, so it flagged real
music; wide two-voice spacing is now judged by the ear, not a mechanical proxy. The
PIECE_MAX_SPACING_SEMITONES constant survives only as a generator voicing guide.)
"""

from common.constants import PIECE_DEFAULT_RANGE
from common.domain import Note

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import midi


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
                detail=(
                    f"{midi(n.pitch)} is outside this voice's range "
                    f"{midi(low)}-{midi(high)}"
                ),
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
                    f"leap {midi(prev.pitch)} -> {midi(cur.pitch)} = {leap} semitones "
                    f"exceeds the instrument's physical ceiling of {ceiling}"
                ),
            ))
    return faults
