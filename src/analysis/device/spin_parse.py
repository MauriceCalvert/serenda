"""The SPIN PARSER: a subject's continuation after its head, read as a chain of spin operations
(subject_quality_first.md P4; operator ruling R4, 2026-09-29). Promoted from the design probe's parser;
the operations are `spin_parse_cells` (the head's cell again, a fresh cell sequenced) and `spin_parse_figures`
(osc, leap_fill, neigh, arp, run), under the names common.constants.SPIN_OPERATIONS gives them.

`parse(levels, h)` covers notes h..end with the MINIMUM-COST segmentation: every operation costs about the same
per SEGMENT whatever its length, so the parse prefers the fewest, most specific operations, and a note no operation
holds is OTHER at the cost of about two operations. The small differences between the operations' costs rank the
more specific reading first when two cover the same notes (a head restated before a run). Ties go to the
first option listed: OTHER, then the cell operations, then the figure operations, each shortest first. Costs are
integers, so a tie is exact. The costs are the parser's mechanism, never a musical decision (D018): they
choose between readings, and nothing is drawn from them.

`merged(segments)` is the operation CHAIN: OTHER dropped and adjacent segments of one operation merged, which is why
the census never records an operation following itself (the chain's structure, not a transition).
"""
from collections.abc import Sequence
from dataclasses import dataclass
from operator import itemgetter

from analysis.device.spin_parse_cells import cell_candidates
from analysis.device.spin_parse_figures import Candidate, Params, figure_candidates

OTHER: str = "other"    # a note no operation holds: the parser's measured remainder, never an operation
_COSTS: dict[str, int] = {"seq": 40, "inv": 41, "retro": 42, "seq_new": 43, "seq_mod": 44, "frag": 46,
                          "osc": 47, "leap_fill": 48, "neigh": 49, "arp": 50, "run": 51, OTHER: 100}


@dataclass(frozen=True)
class Segment:
    """One operation (or one OTHER note) of a parse: notes first..last of the line, both included."""
    kind: str
    first: int
    last: int
    params: Params


def parse(levels: Sequence[int], h: int) -> list[Segment]:
    """The minimum-cost segmentation of notes h..end of *levels* (diatonic positions, C = 0) after an
    *h*-note head."""
    assert 0 < h <= len(levels), f"a head of {h} notes does not fit a line of {len(levels)}"
    best: list[tuple[int, Segment | None]] = [(0, None)] * (len(levels) + 1)
    for i in range(len(levels) - 1, h - 1, -1):
        options: list[Candidate] = [(OTHER, i, {}), *cell_candidates(levels, h, i), *figure_candidates(levels, i)]
        best[i] = min(((_COSTS[kind] + best[last + 1][0], Segment(kind, i, last, params))
                       for kind, last, params in options), key=itemgetter(0))
    segments: list[Segment] = []
    at: int = h
    while at < len(levels):
        segments.append(best[at][1])
        at = segments[-1].last + 1
    return segments


def chain_positions(segments: Sequence[Segment]) -> list[int | None]:
    """Each segment's position in the operation chain (None for OTHER): OTHER is skipped, and an operation following
    its own kind across any OTHER notes continues that kind's position."""
    positions: list[int | None] = []
    kinds: list[str] = []
    for segment in segments:
        if segment.kind == OTHER:
            positions.append(None)
            continue
        if not kinds or kinds[-1] != segment.kind:
            kinds.append(segment.kind)
        positions.append(len(kinds) - 1)
    return positions


def merged(segments: Sequence[Segment]) -> list[str]:
    """The operation chain: OTHER dropped, adjacent segments of one operation merged."""
    operations: list[str] = [segment.kind for segment in segments if segment.kind != OTHER]
    return [kind for k, kind in enumerate(operations) if k == 0 or operations[k - 1] != kind]
