"""What movement-genre coverage would this catalogue give this corpus, WITHOUT a rebuild?

`canonical.db` is 1.4 GB and shared, so "did the authoring work?" cannot be answered by
rebuilding it. It can be answered exactly, because the join is a lookup and its one
precondition is a column the corpus already carries: `file_plan` consults a catalogue
record only for a movement whose ordinal some source ATTESTED, never for one authorities
call `single` (#0252). So

    a corpus movement gains a genre  <=>  its ordinal_authority is not 'single'
                                          AND the catalogue names (catalog, number, ordinal)
                                          AND that record states a genre

    OR (#0252 rule 2)                <=>  its ordinal_authority IS 'single'
                                          AND the catalogue divides the work into NO movements
                                          AND the file planned exactly ONE movement
                                          AND the work's genre is not a container

and this module is that predicate, applied to a movement roster and a record table. Pure
(A008), so the projection is testable without either file.

The second clause is why the module is not simply `ordinal_authority != 'single'` any more.
It must be modelled here, not only in `file_plan`: `catalogue_agreement.cmd` is the gate the
whole authoring workflow runs on, and a projection that omits rule 2 under-reports by 189
movements -- so the next authoring pass would be measured against a false baseline and would
re-author records for music that already has a genre.

The number it returns is a PROJECTION, not a measurement of the built corpus, and every
caller must say so: it is what the next rebuild will produce, and only that.

It NAMES every movement whose genre that rebuild would change, in all three directions --
`gained`, `lost`, `changed` -- because a count alone cannot be acted on. A projected fall
has two causes that need opposite responses, and only the names tell them apart: this
module drifting from `file_plan`, which `catalogue_coverage_test` rules out by holding the
two rules equal over every combination of their gates; or a corpus carrying a genre the
build never wrote. #0383 was the second: 21 BWV 910-916 toccata sections whose genre was
set in `canonical.db` outside `build_canonical`, against the catalogue's own ruled refusal
of that family.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from corpus.tools.canonical.genre_vocabulary import is_work_container

# The ordinal authority that attests nothing, and so may not reach a catalogue RECORD. Named
# here rather than imported from canonical_constants because this module is the READER's
# side of that rule and must state the rule it is modelling. The container set is NOT
# restated: it decides an addressable column, so a second copy would be a second source of
# truth (#0261), and it is imported above.
UNATTESTED = "single"


@dataclass(frozen=True)
class CorpusMovement:
    """One preferred movement, reduced to what the join needs."""
    catalog: str
    number: str
    ordinal: int
    ordinal_authority: str
    genre: str                   # the genre it carries TODAY, for the before/after
    # #0252 rule 2's two further preconditions. Defaulted so a caller that models only the
    # record join keeps working, and so the rule cannot fire by accident: `work_genre` is
    # empty unless the caller supplies it, and an empty work genre never inherits.
    work_genre: str = ""
    sole_in_file: bool = False   # the file planned exactly ONE movement


@dataclass(frozen=True)
class Coverage:
    total: int
    before: int                  # movements carrying a genre in the corpus as built
    after: int                   # movements that would carry one after the next rebuild
    unreachable: int             # movements no catalogue edit can reach (#0252)
    gained: tuple[str, ...]      # 'BWV 846/2 fugue' -- none today, one after
    lost: tuple[str, ...]        # 'BWV 910/1 toccata' -- one today, none after (#0383)
    changed: tuple[str, ...]     # 'BWV 846/2 prelude -> fugue' -- a different one after

    def line(self) -> str:
        return (f"movement genre: {self.before} -> {self.after} of {self.total} "
                f"({self.after * 100.0 / max(self.total, 1):.1f}%); "
                f"{self.unreachable} unreachable ({UNATTESTED} ordinal, finding 0252)")


def _projected_genre(movement: CorpusMovement, *, divided: bool,
                     catalogue: Mapping[tuple[str, str, int], str]) -> str:
    """The genre this movement would carry after the next rebuild, or '' for none.

    Models `file_plan._catalogue_genre` exactly: it is a projection of that rule, never a
    second statement of it, and `catalogue_coverage_test` holds the two equal over every
    combination of the gates. So where this projection and the BUILT corpus disagree with no
    catalogue edit in between, suspect the corpus as well as this module -- #0383's 21 were
    genres no build ever wrote.
    """
    if movement.ordinal_authority != UNATTESTED:
        key = (movement.catalog, movement.number, movement.ordinal)
        return catalogue.get(key, "")
    if divided or not movement.sole_in_file:
        return ""
    if is_work_container(movement.work_genre):
        return ""
    return movement.work_genre


def project(*, movements: tuple[CorpusMovement, ...],
            catalogue: Mapping[tuple[str, str, int], str]) -> Coverage:
    """The coverage the next rebuild would produce. `catalogue` maps the join key to genre."""
    divides = {(catalog, number) for catalog, number, _ in catalogue}
    gained: list[str] = []
    lost: list[str] = []
    changed: list[str] = []
    after = 0
    unreachable = 0
    for movement in movements:
        work = (movement.catalog, movement.number)
        genre = _projected_genre(movement, divided=work in divides, catalogue=catalogue)
        after += int(bool(genre))
        unreachable += int(not genre and movement.ordinal_authority == UNATTESTED)
        if genre == movement.genre:
            continue
        label = f"{work[0]} {work[1]}/{movement.ordinal}"
        if not movement.genre:
            gained.append(f"{label} {genre}")
            continue
        if not genre:
            lost.append(f"{label} {movement.genre}")
            continue
        changed.append(f"{label} {movement.genre} -> {genre}")
    return Coverage(
        total=len(movements),
        before=sum(1 for m in movements if m.genre),
        after=after,
        unreachable=unreachable,
        gained=tuple(sorted(gained)),
        lost=tuple(sorted(lost)),
        changed=tuple(sorted(changed)))
