"""Which OCTAVE a canon image is seated at (finding #0355).

The canon's own register search, and the reason it is the canon's and not the weaver's: a seat
is chosen by realising the line and reading where it sits, so whoever chooses it must realise
the line that will actually sound. An image is defined by its `TransportMap`, and
`weave_place` -- correctly -- knows nothing of maps. It seats by a diatonic LEVEL, which is the
whole of what a weave station or an episode needs, and is exactly half of what an image is.

Under an inversion the two readings come apart. `weave_place.realized_midis` realises
`base + level + pl`; `canon_image` mints `base + level + (2 * (axis - 1) - pl)`. The difference,
`2 * (axis - 1) - 2 * pl`, is the mirror the level-only search cannot see, so the octave was
chosen to put a pitch set the piece never sounds nearest the planned centre. Measured on the
finding's fixture: the seat was asked for a median near 75 and the image sounded 64, eleven
semitones below the plan, because the probe read 72 for that octave and 84 for the next.

**Every direct (non-inverted) map is byte-identical through here**, since `image_position`
reduces to `level + pos` and the two realisations coincide. Only the four inverting presets
move: `contrary`, `contrary_accompanied`, `fifth_accompanied`, `fifth_inverted`.

`weave_place` is deliberately untouched (D010 read the right way round: the seat is CONSTRUCTED
against the line the gate will check). The weaver and the episodes seat by level and are right
to; this is the one caller that owns a map.
"""
from __future__ import annotations

from canon.canon_image import image_midis
from common.domain_canon import TransportMap
from weave.weave_line import WeaveLine

Band = tuple[int, int]

# The candidate octaves, matching `weave_place._SEAT_OCTAVES`: the search is the same search,
# over the same ladder, and only the realisation it reads differs.
_SEAT_OCTAVES: tuple[int, ...] = tuple(range(0, 11))


def image_seatable(*, line: WeaveLine, key: str, m: TransportMap, band: Band) -> bool:
    """Whether the image fits SOME octave of `band` -- the non-asserting probe behind
    `image_seat_octave`, so a draw wider than the instrument is refused with a reason rather
    than aborting the compose."""
    return any(
        min(midis) >= band[0] and max(midis) <= band[1]
        for midis in (image_midis(line=line, key=key, seat_octave=o, m=m)
                      for o in _SEAT_OCTAVES))


def image_seat_octave(
    *, line: WeaveLine, key: str, m: TransportMap, band: Band, centre: int,
) -> int:
    """The in-band seat octave whose SOUNDING median is nearest `centre` (deterministic; the
    lowest octave wins a tie, as `weave_place.seat_octave_for` does). `band` is the soft seating
    window; the hard compass is the gate's. Asserts a seat exists, because by the time the engine
    builds its context the draw has already been admitted."""
    best: tuple[int, int] | None = None
    for octave in _SEAT_OCTAVES:
        midis: list[int] = image_midis(line=line, key=key, seat_octave=octave, m=m)
        if min(midis) < band[0] or max(midis) > band[1]:
            continue
        median: int = sorted(midis)[len(midis) // 2]
        score: int = abs(median - centre)
        if best is None or score < best[0]:
            best = (score, octave)
    assert best is not None, (
        f"no seat for the image of {line.name} under {m} in band {band} ({key}) -- "
        f"`image_seatable` screens this before the engine is built, so reaching here means an "
        f"admitted draw was re-seated against a different band"
    )
    return best[1]
