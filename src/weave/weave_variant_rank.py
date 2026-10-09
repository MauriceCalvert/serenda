"""A station's VARIED statements ranked by the warnings of their first DEPLOYED statement (docs/Tier3_Design/toccata/
toccata_implement.md S4s.1): read where the station seats each variant, not on the certified seating, so a variant
clean there but colliding where it is placed ranks after one that is clean as placed. A cost, never a veto. Split out
of `weave.weaver_station` at the M008 gate.
"""
from collections.abc import Callable, Iterator

from weave.weave_complex import WeaveComplex
from weave.weave_entry import block_warnings

Stream = Iterator[tuple[list, tuple]]


def deployed_first(clean: list[tuple[int, WeaveComplex]], stream_of: Callable[[int, WeaveComplex], Stream],
                   offered: int) -> Stream:
    """The candidates of the *offered* clean variants whose first deployed statement carries the fewest warnings, then
    the lowest rank, each variant's stream whole and in turn; a variant that deploys nothing is dropped."""
    ranked: list[tuple[int, int, tuple, Stream]] = []
    for k, varied in clean:
        stream = stream_of(k, varied)
        first = next(stream, None)
        if first is not None:
            ranked.append((block_warnings(first[0], varied), k, first, stream))
    for _warn, _k, first, stream in sorted(ranked, key=lambda r: (r[0], r[1]))[:offered]:
        yield first
        yield from stream
