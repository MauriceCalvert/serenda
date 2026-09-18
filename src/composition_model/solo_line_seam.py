"""The solo line's SEAM grammar (S4a, `docs/Tier3_Design/cello_prelude.md` S8.14): what joins one tile to the next.

One promoted table, the slice grammar's `line_seam.yaml` `seam.sizes_by_context` (`data/grammars/<slice>/`, the
slice the genre names -- `solo_line_slice`): every seam the family made, by signed size in semitones and by the
harmonic context it was made in. The line weighs each seating a new shape could take by how often the family
made that seam, so a size the family never made is never drawn. Every row is checked at load -- a context must
count some seam, and every count positive -- so a mis-promoted table fails here rather than as a line that leaps
where Bach never did.

The three contexts are POOLED here, and S8.15 says why: their rows hold 344, 34 and 127 seams over 30, 19 and 21
distinct sizes, so outside `same_root` a missing size is sampling noise rather than a law -- and read as a law it
refutes itself (1007 in C, bar 6: the only seam any seating offers is a rising minor third, which the family
makes 11 times under one root and, falling, 10 times when the bass moves, but never rising in that context's 127
samples). The three rows summed ARE the family's whole seam census, the 505 of `seam.family.all_seams_read`, and
the context keeps the two jobs it has support for: it conditions the MOVE, and through the bar's anchor it
decides which seatings exist at all.
"""
from __future__ import annotations

from collections import Counter

from common.domain_figure import FIGURE_CONTEXTS
from composition_model import solo_line_plan_parts as part
from composition_model.solo_line_slice import read_grammar

_SEAM_FILE = "line_seam.yaml"

# The family's share of each SIGNED seam size in semitones.
SeamWeights = dict[int, float]


def parse_seams(*, seam: dict, where: str) -> SeamWeights:
    """The family's seam sizes, its three harmonic contexts pooled, as shares."""
    block = part.need(part.need(seam, "seam", dict, where), "sizes_by_context", dict, where)
    found: Counter = Counter()
    for context in FIGURE_CONTEXTS:
        sizes = part.need(part.need(block, context, dict, where), "value", dict, where)
        assert sizes and all(type(size) is int and type(n) is int and n > 0 for size, n in sizes.items()), (
            f"{where}: seam.sizes_by_context.{context} {sizes} must count signed semitone sizes, each seen")
        found.update(sizes)
    return {size: n / sum(found.values()) for size, n in sorted(found.items())}


def load_seams(*, slice_name: str) -> SeamWeights:
    return parse_seams(seam=read_grammar(slice_name=slice_name, name=_SEAM_FILE),
                       where=f"{slice_name}/{_SEAM_FILE}")


def weight(*, seams: SeamWeights, seam: int | None) -> float:
    """What a seating weighs: the family's share of the seam it makes. The piece's first window has no note
    before it and so no seam, and its seatings weigh alike."""
    return 1.0 if seam is None else seams.get(seam, 0.0)
