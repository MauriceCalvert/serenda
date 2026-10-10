"""Range check for the piece checker.

Each voice stays in its declared register (range): the caller's `voice_ranges`, which
bound every voice sounding (`PairScope.range_of` refuses one they do not: the checker holds
no instrument, nvoice_parts.md S10.6 item 159). A SONORITY kind (G3d,
`checker.piece_checker_sonority`): every pitch a part strikes -- its line note and the members
struck with it -- must lie inside its voice's range. Split out of piece_checker (M008);
re-exported from checker.piece_checker.

(Vertical SPACING is no longer checked: the operator removed the spacing ceiling
gate 2026-07-11 -- Bach's own WTC preludes routinely exceed it, so it flagged real
music; wide two-voice spacing is now judged by the ear, not a mechanical proxy. The
PIECE_MAX_SPACING_SEMITONES constant survives only as a generator voicing guide.)
"""

from common.domain import Note

from checker.pair_scope import PairScope
from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import midi
from checker.piece_checker_sonority import NO_MEMBERS, Members, sounding


def _check_ranges(
    by_voice: dict[int, list[Note]],
    voice_ranges: dict[int, tuple[int, int]] | None,
    pairs: PairScope,
    members: Members = NO_MEMBERS,
) -> list[PieceFault]:
    """One `range` fault per sounding pitch outside its voice's range: each line note and every member struck with
    it (*members*, `theory.voice_line.voice_members`)."""
    faults: list[PieceFault] = []
    for voice, vnotes in sorted(by_voice.items()):
        low, high = pairs.range_of(voice, voice_ranges)
        assert low < high, f"check_piece: invalid range ({low}, {high}) for voice {voice}"
        for n in vnotes:
            for pitch in sounding(n, members):
                if low <= pitch <= high:
                    continue
                faults.append(PieceFault(
                    kind="range",
                    onset=n.onset,
                    voices=(voice,),
                    detail=(
                        f"{midi(pitch)} is outside this voice's range "
                        f"{midi(low)}-{midi(high)}"
                    ),
                ))
    return faults
