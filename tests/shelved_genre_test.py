"""A SHELVED genre does not compose, by either route in (operator, 2026-09-21).

*"dances keep being a nuisance. find a way to shelve the genres we're not working on"* -- said
after the same day's ruling that bourree, hornpipe, minuet and sarabande are stopped for ANY
purpose, not a sweep, a census, a blast-radius probe, nor a single confirming compose. Until the
mechanism existed the ruling lived only in prose, so sessions kept composing dances from sweep
recipes that named them.

These pin the five things the mechanism has to get right and nothing else states: that BOTH
routes a session can take are refused by the guard, that the ENGINE deliberately is not (the
machinery must stay testable while it is shelved), that the genre SURVEY skips a shelved genre
statically rather than reporting it as a failure, that the every-preset AUDITION sweep
(`tools/allgenres.py`) skips and reports a shelved preset and refuses one named by `--only`, and
that the vehicle fixture never hands a test a shelved genre. The fixtures the guard MUST reject
are the two resolved presets, and the sweep's are the shelved presets its roster still holds.
"""
import re
import sys
from pathlib import Path
from types import ModuleType

import pytest

from brief.legality_matrix import load_legality
from brief.vector_resolver import assert_not_shelved, resolve_vectors
from common.constants_taxonomy import SHELVED_PRESETS
from driver_scoring import GENRES_DIR
from tests.genre_fixture import a_composable_genre, roster_genres

_TOOLS: str = str(Path(__file__).resolve().parent.parent / "tools")


def _resolve(brief: dict):
    return resolve_vectors(brief=brief, genres_dir=GENRES_DIR, legality=load_legality())


def _allgenres() -> ModuleType:
    """tools/allgenres.py, imported as its own script run would see it (tools/ on sys.path,
    so its flat-sibling imports resolve). Imported, never run: nothing here composes."""
    if _TOOLS not in sys.path:
        sys.path.insert(0, _TOOLS)
    import allgenres  # noqa: PLC0415
    return allgenres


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

    sys.path.insert(0, _TOOLS)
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


def check_the_audition_sweep_default_roster_SKIPS_every_shelved_preset() -> None:
    """`tools/allgenres.py` enumerates `data/genres/*.yaml` itself, not the legality matrix, so
    the survey's skip never covered it: with no argument it composed every preset, dances
    included -- the sweep the ruling forbids. The must-reject input is the real roster, which
    still holds every shelved preset on disk (asserted first, so the check cannot pass vacuously
    once the filter is gone). The other half: every UNSHELVED preset still composes, at the
    seed index it has in the full sorted list, so shelving moved no other genre's seed."""
    allgenres: ModuleType = _allgenres()
    genres: list[str] = allgenres._genre_names()
    assert set(SHELVED_PRESETS) <= set(genres), (
        "the roster no longer holds every shelved preset, so this check would pass vacuously"
    )
    selection = allgenres._select(genres, None)
    composed: set[str] = {g for _, g in selection.compose}
    assert not (composed & set(SHELVED_PRESETS)), (
        f"the default roster composes a shelved preset: {sorted(composed & set(SHELVED_PRESETS))}"
    )
    assert composed == set(genres) - set(SHELVED_PRESETS), (
        f"the default roster lost an unshelved preset: "
        f"{sorted(set(genres) - set(SHELVED_PRESETS) - composed)}"
    )
    assert all(genres[i] == g for i, g in selection.compose), (
        "a composed genre's index is not its full-roster index, so its seed moved"
    )
    assert selection.shelved == sorted(SHELVED_PRESETS), (
        f"the skip is not reported: shelved={selection.shelved}"
    )


@pytest.mark.parametrize("preset", sorted(SHELVED_PRESETS))
def check_the_audition_sweep_only_REFUSES_a_shelved_preset(preset: str) -> None:
    """`--only <shelved>` is refused by name with the shelf's own reason, never dropped in
    silence: the roster that named it is what needs editing. Alone and beside a live genre,
    since a refusal that only fired on a pure-shelved list would let a mixed one through."""
    allgenres: ModuleType = _allgenres()
    genres: list[str] = allgenres._genre_names()
    for only in (preset, f"{a_composable_genre()},{preset}"):
        with pytest.raises(AssertionError, match=re.escape(SHELVED_PRESETS[preset])) as refusal:
            allgenres._select(genres, only)
        assert repr(preset) in str(refusal.value), f"the refusal does not name {preset!r}"


def check_the_audition_sweep_only_PASSES_a_live_preset() -> None:
    """The other half of the `--only` gate: without it the refusal above would still pass if
    `--only` refused everything. A live genre composes at its full-roster seed index, and
    nothing is reported shelved (only the default roster skips; `--only` refuses)."""
    allgenres: ModuleType = _allgenres()
    genres: list[str] = allgenres._genre_names()
    live: str = a_composable_genre()
    selection = allgenres._select(genres, live)
    assert selection.compose == [(genres.index(live), live)], selection
    assert selection.shelved == [], selection


def check_the_audition_sweep_summary_REPORTS_the_shelved_skip() -> None:
    """The skip is visible in `allgenres_summary.txt`: a `shelved` count and exactly one row
    per preset, whose status is `shelved` and which carries the shelf's reason -- never a
    `failed` row, which would read as a capability gap (the survey's precedent)."""
    allgenres: ModuleType = _allgenres()
    shelved: list[str] = sorted(SHELVED_PRESETS)
    summary: str = allgenres._summary([], Path("unused"), shelved)
    assert f"shelved (skip)  : {len(shelved)}" in summary, summary
    rows: list[str] = summary.splitlines()
    for preset in shelved:
        mine: list[str] = [r for r in rows if r.split()[1:2] == [preset]]
        assert len(mine) == 1 and mine[0].split()[0] == "shelved", (preset, mine)
        assert SHELVED_PRESETS[preset] in mine[0], mine[0]
