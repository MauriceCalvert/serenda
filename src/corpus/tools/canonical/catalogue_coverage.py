"""What movement-genre coverage would this catalogue give this corpus, WITHOUT a rebuild?

`canonical.db` is 1.4 GB and shared, so "did the authoring work?" cannot be answered by
rebuilding it. It can be answered exactly, because the join is a lookup and its one
precondition is a column the corpus already carries: `file_plan` consults a catalogue
record only for a movement whose ordinal some source ATTESTED, never for one authorities
call `single` (#0252). So

    a corpus movement gains a genre  <=>  its ordinal_authority is not 'single'
                                          AND the catalogue names (catalog, number, ordinal)
                                          AND that record states a genre

and this module is that predicate, applied to a movement roster and a record table. Pure
(A008), so the projection is testable without either file.

The number it returns is a PROJECTION, not a measurement of the built corpus, and every
caller must say so: it is what the next rebuild will produce, and only that.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

# The ordinal authority that attests nothing, and so may not reach the catalogue. Named
# here rather than imported from canonical_constants because this module is the READER's
# side of that rule and must state the rule it is modelling.
UNATTESTED = "single"


@dataclass(frozen=True)
class CorpusMovement:
    """One preferred movement, reduced to what the join needs."""
    catalog: str
    number: str
    ordinal: int
    ordinal_authority: str
    genre: str                   # the genre it carries TODAY, for the before/after


@dataclass(frozen=True)
class Coverage:
    total: int
    before: int                  # movements carrying a genre in the corpus as built
    after: int                   # movements that would carry one after the next rebuild
    unreachable: int             # movements no catalogue edit can reach (#0252)
    gained: tuple[str, ...]      # 'BWV 846/2 fugue', for spot-checking the projection

    def line(self) -> str:
        return (f"movement genre: {self.before} -> {self.after} of {self.total} "
                f"({self.after * 100.0 / max(self.total, 1):.1f}%); "
                f"{self.unreachable} unreachable ({UNATTESTED} ordinal, finding 0252)")


def project(*, movements: tuple[CorpusMovement, ...],
            catalogue: Mapping[tuple[str, str, int], str]) -> Coverage:
    """The coverage the next rebuild would produce. `catalogue` maps the join key to genre."""
    gained: list[str] = []
    after = 0
    for movement in movements:
        key = (movement.catalog, movement.number, movement.ordinal)
        reachable = movement.ordinal_authority != UNATTESTED
        genre = catalogue.get(key, "") if reachable else ""
        if not genre:
            continue
        after += 1
        if not movement.genre:
            gained.append(f"{key[0]} {key[1]}/{key[2]} {genre}")
    return Coverage(
        total=len(movements),
        before=sum(1 for m in movements if m.genre),
        after=after,
        unreachable=sum(1 for m in movements if m.ordinal_authority == UNATTESTED),
        gained=tuple(sorted(gained)))
