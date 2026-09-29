"""Range check for the piece checker.

Each voice stays in its declared register (range): the caller's `voice_ranges`, or, for
a voice they do not bound, the pair input's default (`PairScope.range_of`: the
harpsichord compass on PAIR_DEFAULT; refused on a formation's, whose every part has its
compass). Split out of piece_checker (M008); re-exported from checker.piece_checker.

(Vertical SPACING is no longer checked: the operator removed the spacing ceiling
gate 2026-07-11 -- Bach's own WTC preludes routinely exceed it, so it flagged real
music; wide two-voice spacing is now judged by the ear, not a mechanical proxy. The
PIECE_MAX_SPACING_SEMITONES constant survives only as a generator voicing guide.)
"""

from common.domain import Note

from checker.pair_scope import PairScope
from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import midi


def _check_ranges(
    by_voice: dict[int, list[Note]],
    voice_ranges: dict[int, tuple[int, int]] | None,
    pairs: PairScope,
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    for voice, vnotes in sorted(by_voice.items()):
        low, high = pairs.range_of(voice, voice_ranges)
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
