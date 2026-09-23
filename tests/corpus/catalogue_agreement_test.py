"""The catalogue-vs-corpus agreement rule, and the fixtures it must REJECT (E007/E008).

The rule is asymmetric on purpose, so both directions are pinned here: an ordinal the
catalogue names and the corpus lacks is LEGAL (the file is a superset by design), and an
ordinal the corpus holds and an enumerated catalogue work does not name is a DEFECT.

A validator that has never failed proves nothing, so every check below builds the fault it
names rather than reading the shipped file.
"""
from __future__ import annotations

import pytest

from corpus.tools.canonical.catalogue_agreement import (UNENCODED, UNNAMED,
                                                        disagreements, is_complete,
                                                        unnamed)

_BWV = "BWV"


def _found(catalogue: dict, corpus: dict) -> tuple:
    return disagreements(catalogue=catalogue, corpus=corpus)


def check_a_matching_work_disagrees_on_nothing() -> None:
    found = _found({(_BWV, "807"): (1, 2, 3)}, {(_BWV, "807"): (1, 2, 3)})
    assert found == ()


def check_an_encoded_ordinal_the_catalogue_does_not_name_is_reported() -> None:
    """BWV 995 in the flesh: the catalogue enumerates six movements and the corpus holds
    eight, the extra two being a duplicate encoding of the gavotte pair. Ordinals 7 and 8
    can never receive a title, a key or a genre, and nothing else in the build says so."""
    found = _found({(_BWV, "995"): (1, 2, 3, 4, 5, 6)},
                   {(_BWV, "995"): (1, 2, 3, 4, 5, 6, 7, 8)})
    assert [(d.ordinal, d.kind) for d in found] == [(7, UNNAMED), (8, UNNAMED)]
    assert len(unnamed(found)) == 2


def check_a_movement_count_that_disagrees_with_the_corpus_is_rejected() -> None:
    """The count case stated as a count: two records against forty-six encoded movements.
    The rule must refuse it rather than reporting 44 movements with no genre."""
    found = _found({(_BWV, "988"): (1, 2)}, {(_BWV, "988"): tuple(range(1, 47))})
    assert len(unnamed(found)) == 44


def check_a_lone_record_is_not_a_complete_enumeration() -> None:
    """REJECT fixture for the `n > 1` clause, and BWV 988 is the case that produced it.

    The catalogue names ONE movement of the Goldberg Variations, its Aria. Read as a
    complete list that says the work has one movement, and the corpus's other 45 encoded
    ordinals all become `unnamed` -- 45 false errors burying the four real misalignments
    #0253 names. It says no such thing: naming position 1 is not naming a count, which is
    #0252's own argument moved to the catalogue side.

    Both directions, so the clause cannot degenerate into "one record is always fine":
    the record's own ordinal is still checked as UNENCODED where the corpus lacks it.
    """
    found = _found({(_BWV, "988"): (1,)}, {(_BWV, "988"): tuple(range(1, 47))})
    assert unnamed(found) == ()
    assert found == ()
    absent = _found({(_BWV, "988"): (1,)}, {(_BWV, "988"): (2,)})
    assert [(d.ordinal, d.kind) for d in absent] == [(1, UNENCODED)]


def check_an_ordinal_the_corpus_does_not_encode_is_legal() -> None:
    """BWV 819 prints five movements and the corpus holds four. The shape here is built: a
    six-movement work whose ordinal 3 is not encoded (the number 1006 is a label only -- the
    corpus holds all six of its movements, from the committed root). The catalogue is a strict
    superset of tWork (E11) and naming a movement nobody encoded states a true fact about the
    WORK, so this must NOT fail."""
    found = _found({(_BWV, "1006"): (1, 2, 3, 4, 5, 6)},
                   {(_BWV, "1006"): (1, 2, 4, 5, 6)})
    assert [(d.ordinal, d.kind) for d in found] == [(3, UNENCODED)]
    assert unnamed(found) == ()


def check_a_work_the_catalogue_does_not_enumerate_is_out_of_scope() -> None:
    """A thin catalogue is a lower bound, announced by `coverage_note`; it is not a
    contradiction, and reporting it here would bury the real ones."""
    assert _found({}, {(_BWV, "846"): (1, 2)}) == ()


def check_an_enumerated_work_the_corpus_does_not_hold_reports_only_unencoded() -> None:
    """Most of the catalogue has no music at all. Every ordinal is unencoded and none is a
    failure."""
    found = _found({(_BWV, "816"): (1, 2, 3)}, {})
    assert {d.kind for d in found} == {UNENCODED}
    assert unnamed(found) == ()


def check_the_same_number_under_two_catalogues_is_two_works() -> None:
    """BWV 113 and BWV Anh 113 are different works (E1), so an ordinal held under one must
    not satisfy the other."""
    found = _found({(_BWV, "113"): (1, 2), ("BWV Anh", "113"): (1, 2)},
                   {("BWV Anh", "113"): (1, 2, 3)})
    assert [(d.catalog, d.ordinal, d.kind) for d in found] == [
        (_BWV, 1, UNENCODED), (_BWV, 2, UNENCODED), ("BWV Anh", 3, UNNAMED)]


def check_a_sparse_enumeration_claims_only_what_it_names() -> None:
    """The cantata shape: BWV 244's records enumerate twelve CHORALES (3, 10, 15, ...) and
    say nothing about the arias between them. The corpus holds movement 1, the opening
    chorus, which no record names -- and that is a thin catalogue, not a contradiction.
    Applying the complete-list rule here would bury the real misalignments under every
    cantata in the file."""
    found = _found({(_BWV, "244"): (3, 10, 15, 17)}, {(_BWV, "244"): (1, 3, 10, 15)})
    assert unnamed(found) == ()
    assert [(d.ordinal, d.kind) for d in found] == [(17, UNENCODED)]


def check_completeness_is_contiguity_from_one_over_more_than_one() -> None:
    """The discriminator, pinned on its own: `ordinal` IS the position in the work (E2), so
    a set covering every position up to its own maximum, and covering MORE THAN ONE, is
    claiming to be the whole list. One record names a position and no count."""
    assert is_complete((1, 2, 3))
    assert is_complete((3, 1, 2))          # order of authoring is not a fact
    assert is_complete((1, 2))             # the smallest genuine claim about a count
    assert not is_complete((1,))           # names movement 1, not "the work has one"
    assert not is_complete((2, 3))         # no ordinal 1 -- starts mid-work
    assert not is_complete((1, 2, 4))      # a gap -- movement 3 is unstated


def check_a_gap_inside_an_enumeration_downgrades_it_to_sparse() -> None:
    """A built shape under the label BWV 1006 (the corpus holds all six of its movements): a
    catalogue naming 1..6 over a corpus lacking ordinal 3 is still a complete list. But a
    catalogue that named only 1, 2, 4, 5, 6 would be sparse, and must not then be held to a
    completeness it never claimed."""
    assert unnamed(_found({(_BWV, "1006"): (1, 2, 4, 5, 6)},
                          {(_BWV, "1006"): (1, 2, 3, 4, 5, 6)})) == ()
    assert len(unnamed(_found({(_BWV, "1006"): (1, 2, 3, 4, 5)},
                              {(_BWV, "1006"): (1, 2, 3, 4, 5, 6)}))) == 1


def check_an_empty_ordinal_tuple_is_rejected() -> None:
    """`{key: ()}` is neither 'enumerates movements' nor 'absent', and read literally it
    would make every encoded movement of that work unnamed. A caller that built the
    mapping wrongly must hear about it here, not in the report."""
    with pytest.raises(AssertionError, match="EMPTY ordinal tuple"):
        _found({(_BWV, "807"): ()}, {(_BWV, "807"): (1, 2)})
