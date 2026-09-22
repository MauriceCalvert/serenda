"""A SHELVED genre does not compose, by either route in (operator, 2026-09-21).

*"dances keep being a nuisance. find a way to shelve the genres we're not working on"* -- said
after the same day's ruling that bourree, hornpipe, minuet and sarabande are stopped for ANY
purpose, not a sweep, a census, a blast-radius probe, nor a single confirming compose. Until the
mechanism existed the ruling lived only in prose, so sessions kept composing dances from sweep
recipes that named them.

These pin the four things the mechanism has to get right and nothing else states: that BOTH
routes a session can take are refused by the guard, that the ENGINE deliberately is not (the
machinery must stay testable while it is shelved), that the genre SURVEY skips a shelved genre
statically rather than reporting it as a failure, and that the vehicle fixture never hands a test
a shelved genre. The fixtures the guard MUST reject are the two resolved presets.
"""
from pathlib import Path

import pytest

from brief.legality_matrix import load_legality
from brief.vector_resolver import assert_not_shelved, resolve_vectors
from common.constants_taxonomy import SHELVED_PRESETS
from driver_scoring import GENRES_DIR
from tests.genre_fixture import a_composable_genre, roster_genres


def _resolve(brief: dict):
    return resolve_vectors(brief=brief, genres_dir=GENRES_DIR, legality=load_legality())


@pytest.mark.parametrize("preset", sorted(SHELVED_PRESETS))
def check_the_named_genre_route_REFUSES(preset: str) -> None:
    """`--genre bourree`. The fixture the gate must reject."""
    with pytest.raises(AssertionError, match="SHELVED"):
        assert_not_shelved(preset=_resolve({"genre": preset, "seed": 1000}).preset)


@pytest.mark.parametrize("preset", sorted(SHELVED_PRESETS))
def check_the_bare_occasion_route_REFUSES_TOO(preset: str) -> None:
    """`--occasion bourree`, the second way in and the one a mechanism keyed on the genre FLAG
    would miss. It is caught because the guard reads the resolved PRESET, which both routes agree
    on by the time it runs -- the whole reason it takes a preset and not a brief."""
    with pytest.raises(AssertionError, match="SHELVED"):
        assert_not_shelved(preset=_resolve({"occasion": preset, "seed": 1000}).preset)


def check_a_live_genre_PASSES_the_guard() -> None:
    """The other half of a falsifiable gate: it must let the live roster through. Without this
    the two refusals above would still pass if the guard refused everything."""
    resolved = _resolve({"genre": a_composable_genre(), "seed": 1000})
    assert_not_shelved(preset=resolved.preset)   # no raise
    assert resolved.form, "a live genre must resolve a Form"


@pytest.mark.parametrize("preset", sorted(SHELVED_PRESETS))
def check_the_ENGINE_still_composes_a_shelved_genre(preset: str) -> None:
    """The deliberate hole, pinned so nobody closes it by accident. `resolve_vectors` must NOT
    refuse: five test files exist to keep the periodic Form's machinery alive while it is
    shelved, and a shelf that rots what it stores is not a shelf. The refusal belongs at the
    session's hands -- the CLI and the survey -- not in the engine every test also goes through."""
    resolved = _resolve({"genre": preset, "seed": 1000})
    assert resolved.preset == preset, (
        "resolve_vectors refused a shelved genre. If that was deliberate, the five machinery "
        "tests (gait, periodic, render_outputs, tempo_term, assembly) lose their coverage."
    )


def check_the_shelf_names_presets_that_exist() -> None:
    """A shelved genre keeps its preset, its Form and its grammar on disk -- shelving is a
    decision about what is being WORKED ON, reversible by deleting one line. A name here with no
    preset would mean the genre was deleted, not shelved, and the entry is then a lie."""
    for preset in sorted(SHELVED_PRESETS):
        path: Path = GENRES_DIR / f"{preset}.yaml"
        assert path.exists(), (
            f"{preset!r} is shelved but {path} is gone -- shelving must be reversible, so a "
            f"deleted genre is retired, not shelved. Remove it from SHELVED_PRESETS."
        )


def check_the_vehicle_fixture_never_offers_a_shelved_genre() -> None:
    """Fifteen test files take `a_composable_genre()` as a VEHICLE and assert nothing about which
    genre it is. The roster's first stem alphabetically is a dance, so without the filter the
    suite's default compose would be a shelved genre -- fifteen files quietly composing the thing
    the operator asked to stop. This is the fixture keeping its own promise (it takes "whatever
    data/genres/ offers today", and shelving is a roster change), not the fixture learning a
    genre name."""
    assert roster_genres(), "the roster is empty once shelved genres are removed"
    assert not (set(roster_genres()) & set(SHELVED_PRESETS))
    assert a_composable_genre() not in SHELVED_PRESETS


def check_the_survey_skips_a_shelved_genre_STATICALLY() -> None:
    """The genre survey must never queue a dance. It is what actually composed them: the legality
    matrix still holds every dance combo, and the survey enumerates the matrix. A `shelved` status
    decided before the pool means no worker runs and no piece is written -- and it must not be
    reported as `failed`, which would read as a capability gap rather than a decision."""
    import argparse
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
    from genresamples_combo import partition, valid_combos  # noqa: PLC0415

    legality = load_legality()
    args = argparse.Namespace(
        seed=1000, home_key="C", out=Path("output/unused"), tempo=None)
    skipped, tasks = partition(
        legality=legality, combos=valid_combos(legality), args=args, humanise=None)

    queued: set[str] = {legality.preset(t.occasion) for t in tasks}
    assert not (queued & set(SHELVED_PRESETS)), (
        f"the survey queued a shelved genre: {sorted(queued & set(SHELVED_PRESETS))}"
    )
    shelved_rows = {o.occasion for o in skipped if o.status == "shelved"}
    assert shelved_rows, "no combo was reported shelved, so the skip never fired"
    assert not any(
        o.status == "failed" and legality.preset(o.occasion) in SHELVED_PRESETS
        for o in skipped
    ), "a shelved genre was reported as a FAILURE, which reads as a capability gap"
