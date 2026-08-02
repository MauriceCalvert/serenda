"""Does the catalogue's movement list AGREE with the movements the corpus encodes?

The join `(catalog, number, ordinal)` has no bridging rule (E16), so a catalogue movement
record is only ever as good as the ordinal it names. Two things can go wrong, and only one
of them is an error:

  * the catalogue names an ordinal the corpus does not encode -- **not an error**. The file
    is a strict SUPERSET of `tWork` (E11) and of its movements: BWV 819 prints five
    movements and the corpus holds four, BWV 1006 prints six and the corpus holds five.
    Naming the missing one costs nothing and states a fact about the WORK.
  * the corpus encodes an ordinal the catalogue does not name, **for a work whose
    enumeration claims to be COMPLETE** -- an ERROR. Its siblings get a title, a key and a
    genre from the catalogue and it silently gets none, so it drops out of every genre
    slice while looking like a movement that simply has no genre. It means one of two
    things and both need a person: the catalogue record is unfinished, or the corpus is
    holding a duplicate/mis-numbered reading that no catalogue record can ever name.

That asymmetry IS the rule:

    every ordinal the corpus encodes for a COMPLETELY enumerated work must be named.

**A complete enumeration is one whose ordinals run 1..n with no gap**, and that is not a
convention invented here -- it is what the ordinals mean. `ordinal` is the movement's
position in the work (E2), so a record set covering every position up to its own maximum is
claiming to be the work's movement list, and a corpus movement outside it contradicts the
claim. A SPARSE set claims only the movements it names: the cantata records enumerate
chorales and nothing else (BWV 244's are 3, 10, 15, 17, 25, ... -- no ordinal 1, no
contiguity), so the arias between them are unstated, not contradicted. Holding a sparse set
to the same rule would bury the real misalignments under every cantata in the file.

A work the catalogue enumerates not at all is out of scope for the same reason -- that is a
thin catalogue, which `coverage_note` already announces as a lower bound.

Pure (A008): the caller supplies both ordinal maps and gets the disagreements back. The
shell that reads the YAML and the DB is `tools/corpus/catalogue_agreement.py`.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

# A work's identity is catalog + number (E1), so that pair is the key on both sides.
WorkKey = tuple[str, str]

UNNAMED = "unnamed"        # the corpus holds it, a COMPLETE catalogue list does not name it
UNENCODED = "unencoded"    # the catalogue names it, the corpus does not hold it -- legal


def is_complete(ordinals: tuple[int, ...]) -> bool:
    """Does this record set claim to be the work's WHOLE movement list? 1..n with no gap,
    and n > 1.

    The `n > 1` clause is #0252's own argument moved to the catalogue side: **naming
    position 1 is not naming a count.** A lone `ordinal: 1` record says "the work's first
    movement is the Aria"; it does not say the work has one movement, any more than
    `ordinal_authority = 'single'` says a file's window is movement 1. Without the clause
    every work whose catalogue names only its opening movement reads as completely
    enumerated, and both consumers of this predicate then go wrong in opposite
    directions -- measured, on the same work:

      * the AGREEMENT gate reported BWV 988's encoded ordinals 2..47 as 46 `unnamed`
        errors, burying the four real misalignments under them;
      * `file_plan._expected_movements` would have derived `expected = 1` for BWV 988 and
        `plan_marker_windows` would then have REFUSED the Goldberg's own whole-work file
        -- 47 marker windows against an attested 1 -- collapsing the entire work to a
        single unsegmented movement.

    Measured over the 2026-08-02 catalogue: 160 works enumerate completely and exactly
    TWO of them do so with one record (BWV 561, BWV 988), so the clause costs the check
    nothing it was usefully saying.
    """
    return len(set(ordinals)) > 1 and sorted(ordinals) == list(
        range(1, len(set(ordinals)) + 1))


@dataclass(frozen=True)
class Disagreement:
    """One ordinal on which the two sides differ. `kind` is UNNAMED or UNENCODED."""
    catalog: str
    number: str
    ordinal: int
    kind: str

    def line(self) -> str:
        return f"{self.catalog} {self.number}/{self.ordinal}  {self.kind}"


def disagreements(*, catalogue: Mapping[WorkKey, tuple[int, ...]],
                  corpus: Mapping[WorkKey, tuple[int, ...]]) -> tuple[Disagreement, ...]:
    """Every ordinal the two sides disagree on, for works the catalogue ENUMERATES.

    Both arguments are `{(catalog, number) -> ordinals}`. A work absent from `catalogue`
    is skipped entirely: the catalogue saying nothing about a work's movements is a gap,
    not a contradiction, and reporting it here would bury the contradictions under 1,300
    works that were never claimed. UNNAMED is reported only for a COMPLETE list; UNENCODED
    for any list, because naming a movement nobody encoded is legal either way.
    """
    out: list[Disagreement] = []
    for key, named in sorted(catalogue.items()):
        assert named, (
            f"{key[0]} {key[1]}: enumerated with an EMPTY ordinal tuple. A work either "
            f"enumerates movements or is absent from this mapping; an empty tuple is "
            f"neither, and would silently make every encoded movement 'unnamed'.")
        encoded = corpus.get(key, ())
        if is_complete(named):
            out.extend(Disagreement(key[0], key[1], ordinal, UNNAMED)
                       for ordinal in sorted(set(encoded) - set(named)))
        out.extend(Disagreement(key[0], key[1], ordinal, UNENCODED)
                   for ordinal in sorted(set(named) - set(encoded)))
    return tuple(out)


def unnamed(found: tuple[Disagreement, ...]) -> tuple[Disagreement, ...]:
    """The failing subset -- the disagreements a caller must refuse on."""
    return tuple(d for d in found if d.kind == UNNAMED)
