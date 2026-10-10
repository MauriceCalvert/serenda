"""The SEATS a woven piece's entries already sounded, read from the search's novelty set (docs/Tier3_Design/toccata/
toccata_implement.md S4dd): a statement's novelty prefers a seat outside them, so a late tonic statement does not
re-seat the exposition's full entry and restate it note for note (Gm/1005 b23 = b3). Split out of
`weave.weaver_station` at the M008 gate.
"""


def seated_by(used: frozenset) -> frozenset:
    """The (level, order) seats of *used*: each statement's coordinate, and each exposition step's at home level 0 (its
    coordinate carries the step's order as its fourth field, ``weaver_exposition.exposition_candidates``)."""
    return frozenset({(c[1], c[2]) for c in used if c[0] == "stmt"}
                     | {(0, c[3]) for c in used if c[0] == "exp" and len(c) > 3})
