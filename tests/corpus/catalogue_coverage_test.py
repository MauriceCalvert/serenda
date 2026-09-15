"""The coverage projection, and the fixtures it must REJECT (E007/E008).

`catalogue_coverage` is the READER's model of `file_plan._catalogue_genre`. A projected fall in
coverage has two causes needing opposite responses, and #0383 had to tell them apart by hand:
the model drifting from the build's rule, or a corpus carrying a genre the build never wrote.
The first is pinned here by comparing the two rules over every combination of their gates, with
a model missing one gate as the must-reject fixture. The second is what `Coverage.lost` names.

Every genre string below is a CORPUS label -- the `tMovement.genre` / `tWork.genre` namespace
read from `genre_vocabulary.yaml` -- never a `data/genres/` roster name (M010).
"""
from __future__ import annotations

import itertools
from collections.abc import Callable, Iterator, Mapping

from corpus.tools.canonical.catalogue_coverage import (UNATTESTED, CorpusMovement,
                                                       _projected_genre, project)
from corpus.tools.canonical.catalogue_parse import CatalogueMovement
from corpus.tools.canonical.file_plan import _catalogue_genre
from corpus.tools.canonical.genre_vocabulary import is_work_container

_BWV = "BWV"
_NUMBER = "910"
_ORDINAL = 1
_ATTESTED = "filename"              # any authority but UNATTESTED states a position
_FORM = "toccata"                   # a form: may sit on a movement
_CONTAINER = "suite"                # a container word: names the WORK only
_COMPOUND = "prelude-and-fugue"     # a container by its connective (#0261)
_RECORD_FORM = "fugue"              # what a catalogue movement record states

# (record genre -- None for no record, attested, divided, sole in file, work genre)
Combo = tuple[str | None, bool, bool, bool, str]
Model = Callable[..., str]


def _combinations() -> Iterator[Combo]:
    """Every input the build's rule distinguishes. A record present on an undivided work is
    not an input at all -- a movement record IS a division of the work -- so it is skipped."""
    for record_genre, attested, divided, sole, work_genre in itertools.product(
            (None, "", _RECORD_FORM), (True, False), (True, False), (True, False),
            ("", _FORM, _CONTAINER, _COMPOUND)):
        if record_genre is not None and not divided:
            continue
        yield record_genre, attested, divided, sole, work_genre


def _build(combo: Combo) -> str:
    """`file_plan`'s answer, called as `plan_file` calls it: a `single` window never reaches a
    record, and a missing work genre arrives as None."""
    record_genre, attested, divided, sole, work_genre = combo
    record = None if record_genre is None or not attested else CatalogueMovement(
        ordinal=_ORDINAL, title="", genre=record_genre, movement_key=None, scoring=None,
        composed=None, time_sig=None)
    return _catalogue_genre(record=record, work_genre=work_genre or None, attested=attested,
                            divided=divided, sole_movement=sole)


def _projection(model: Model, combo: Combo) -> str:
    """The same input as the CLI hands it to the projection."""
    record_genre, attested, divided, sole, work_genre = combo
    movement = CorpusMovement(_BWV, _NUMBER, _ORDINAL, _ATTESTED if attested else UNATTESTED,
                              "", work_genre=work_genre, sole_in_file=sole)
    catalogue = {} if record_genre is None else {(_BWV, _NUMBER, _ORDINAL): record_genre}
    return model(movement, divided=divided, catalogue=catalogue)


def _drift(model: Model) -> list[Combo]:
    return [combo for combo in _combinations() if _projection(model, combo) != _build(combo)]


def _ungated(movement: CorpusMovement, *, divided: bool,
             catalogue: Mapping[tuple[str, str, int], str]) -> str:
    """#0252 rule 2 WITHOUT its `attested` gate -- the model under which BWV 910-916's
    filename-numbered sections would inherit 'toccata'. A parity check that passed this would
    prove nothing."""
    record = catalogue.get((movement.catalog, movement.number, movement.ordinal), "")
    if record:
        return record
    if divided or not movement.sole_in_file or is_work_container(movement.work_genre):
        return ""
    return movement.work_genre


def check_the_vocabulary_fixtures_mean_what_they_say() -> None:
    """Guards the fixtures below from going vacuous if the vocabulary is re-curated."""
    assert not is_work_container(_FORM)
    assert not is_work_container(_RECORD_FORM)
    assert is_work_container(_CONTAINER)
    assert is_work_container(_COMPOUND)


def check_the_projection_is_the_build_rule_over_every_gate() -> None:
    assert len(list(_combinations())) == 64      # 96 products less 32 record-on-undivided
    assert _drift(_projected_genre) == []


def check_a_projection_missing_the_attested_gate_is_caught() -> None:
    """REJECT fixture for the parity check, on #0383's exact input: a filename ordinal of an
    undivided form-genre work, sole in its file, with no record."""
    assert (None, True, False, True, _FORM) in _drift(_ungated)


def check_a_genre_the_build_never_writes_is_named_lost() -> None:
    """#0383 in the flesh: the corpus carries 'toccata' on a filename-numbered section the
    build withholds a genre from. The fall must be NAMED, not just counted."""
    coverage = project(movements=(CorpusMovement(
        _BWV, _NUMBER, _ORDINAL, _ATTESTED, _FORM, work_genre=_FORM, sole_in_file=True),),
        catalogue={})
    assert coverage.lost == (f"{_BWV} {_NUMBER}/{_ORDINAL} {_FORM}",)
    assert (coverage.before, coverage.after, coverage.gained, coverage.changed) == (
        1, 0, (), ())


def check_a_genre_the_build_reproduces_is_not_reported() -> None:
    """Both joins, each reproducing the genre the corpus already carries: no change to name."""
    movements = (
        CorpusMovement(_BWV, "846", 2, _ATTESTED, _RECORD_FORM),
        CorpusMovement(_BWV, "772", 1, UNATTESTED, _FORM, work_genre=_FORM, sole_in_file=True))
    coverage = project(movements=movements, catalogue={(_BWV, "846", 2): _RECORD_FORM})
    assert (coverage.before, coverage.after) == (2, 2)
    assert (coverage.gained, coverage.lost, coverage.changed) == ((), (), ())


def check_gained_lost_and_changed_are_three_disjoint_directions() -> None:
    movements = (
        CorpusMovement(_BWV, "846", 1, _ATTESTED, ""),
        CorpusMovement(_BWV, "846", 2, _ATTESTED, _FORM),
        CorpusMovement(_BWV, _NUMBER, _ORDINAL, _ATTESTED, _FORM, work_genre=_FORM,
                       sole_in_file=True))
    coverage = project(movements=movements, catalogue={
        (_BWV, "846", 1): _RECORD_FORM, (_BWV, "846", 2): _RECORD_FORM})
    assert coverage.gained == (f"{_BWV} 846/1 {_RECORD_FORM}",)
    assert coverage.changed == (f"{_BWV} 846/2 {_FORM} -> {_RECORD_FORM}",)
    assert coverage.lost == (f"{_BWV} {_NUMBER}/{_ORDINAL} {_FORM}",)
    assert (coverage.before, coverage.after) == (2, 2)
