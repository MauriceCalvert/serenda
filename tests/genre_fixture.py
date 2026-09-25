"""A genre drawn from the live roster, for a test that needs SOME genre but asserts nothing
genre-specific (M010: no test hard-codes a genre).

M010 gives a test two cull-surviving choices -- parameterise over `data/genres/*.yaml`, or take
one as a fixture. This is the second: `a_composable_genre()` hands back one roster member, chosen
purely from what `data/genres/` offers today (no genre name appears in this module or its
callers), so a test using a genre only as a VEHICLE -- to reach the writer, the tracer, the
humaniser, the output-file plumbing -- survives any roster change instead of breaking for a
reason having nothing to do with what it asserts. A test whose assertion depends on WHICH genre
composed is testing the genre, not the engine (M010), and must NOT use this fixture: it is
parameterised over the real property, or deleted.

NOT collected (no `_test` suffix). Single-word stems only, so the atomic genre words a test can
compose, never a compound preset (`prelude_arch`, `bwv1054`).
"""
from __future__ import annotations

from pathlib import Path

import yaml

from common.constants_taxonomy import SHELVED_PRESETS

_GENRES = Path(__file__).resolve().parent.parent / "data" / "genres"


def roster_genres() -> list[str]:
    """The single-word genre stems the roster offers today that still COMPOSE, sorted for
    determinism.

    A SHELVED genre is excluded (`constants_taxonomy.SHELVED_PRESETS`). That is not this module
    learning a genre name -- it never sees one -- it is the docstring above being kept: a vehicle
    test takes "whatever `data/genres/` offers today", and a genre the operator has stopped
    composing is no longer on offer. Shelving IS a roster change, which is the case this fixture
    was written to survive. Without the filter `a_composable_genre()` hands back the first stem
    alphabetically, which is a dance, and fifteen test files that assert nothing about genre fail
    at `resolve_vectors` for a reason having nothing to do with what they test."""
    return sorted(
        p.stem for p in _GENRES.glob("*.yaml")
        if "_" not in p.stem and p.stem not in SHELVED_PRESETS
    )


def roster_genres_of(*, form: str) -> list[str]:
    """Every live roster genre (`roster_genres`) on the `form` technique, sorted. For a test whose
    assertion is a property of the FORM: it sweeps every genre the roster offers on it today,
    never one named in the test (M010), and refuses an empty sweep rather than pass vacuously."""
    genres: list[str] = [
        genre for genre in roster_genres()
        if (yaml.safe_load((_GENRES / f"{genre}.yaml").read_text(encoding="utf-8")) or {}).get(
            "form") == form
    ]
    assert genres, (
        f"no live roster genre is on the {form!r} Form -- every one is shelved or on another "
        f"Form, so a test sweeping it has nothing to test and must be re-grounded")
    return genres


def a_composable_genre() -> str:
    """One roster genre -- a stable, cull-surviving pick for a vehicle test. Purely
    roster-derived: the returned name is whatever `data/genres/` holds, not a literal."""
    genres = roster_genres()
    assert genres, "no composable genre in data/genres/; the roster is empty"
    return genres[0]


# The one Form whose piece is a SINGLE span: `driver_spans._plan_spans` emits exactly one,
# `[bar 1, body_bars)`, for a crossing-exempt canon, because the canon's images must stay
# invertible across the whole body. A piece with one span has no interior boundary, so nothing
# derives a boundary rehearsal mark from it (annotation.build_running.build_marks_spans).
_SINGLE_SPAN_FORM: str = "canon"


def a_genre_with_interior_boundaries() -> str:
    """One roster genre whose piece has interior span boundaries -- for a test about ANNOTATION,
    which has nothing to annotate without them.

    Still roster-derived and still nameless: it filters on the FORM, which is where the property
    is decided, not on a genre. `a_composable_genre()` is wrong for such a test because it
    promises only "some genre that composes" -- it made this test pass for years by handing back
    a dance, and the moment the dances were shelved it handed back a canon and the test failed
    for a reason having nothing to do with annotation. That is M010's point exactly: a test whose
    assertion depends on a PROPERTY must ask for the property."""
    genres = [
        p.stem for p in sorted(_GENRES.glob("*.yaml"))
        if "_" not in p.stem and p.stem not in SHELVED_PRESETS
        and (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("form") != _SINGLE_SPAN_FORM
    ]
    assert genres, (
        f"no live roster genre has interior span boundaries -- every one is on the "
        f"{_SINGLE_SPAN_FORM!r} Form or shelved. A test needing them must be re-grounded."
    )
    return genres[0]


def form_field(*, form: str, field: str) -> str:
    """The one value the roster's genres on the `form` technique give `field`. Read from the roster, never
    written in a test (M010); two different values on one Form make a test pinned to either ambiguous, so it
    refuses and the test must be parameterised."""
    docs = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(_GENRES.glob("*.yaml"))]
    found = sorted({d[field] for d in docs if isinstance(d, dict) and d.get("form") == form and d.get(field)})
    assert len(found) == 1, f"the roster gives {field} {found} on the {form!r} Form; parameterise the test"
    return found[0]


def engine_genres(*, form: str, engine: str) -> tuple[tuple[str, dict], ...]:
    """Every roster genre on the `form` technique whose `line_engine:` is `engine`, as (file stem, its doc), in stem
    order -- for a HARNESS that runs every genre an engine stands behind, where `engine_field` wants the one value
    they share and so refuses the moment two differ (`tests/solo_line_frame_fixtures.passage_genres`). Compound
    stems are included, as `engine_field` reads them. Read from the roster, never written in a test (M010); none
    refuses, naming the engine."""
    docs = [(p.stem, yaml.safe_load(p.read_text(encoding="utf-8"))) for p in sorted(_GENRES.glob("*.yaml"))]
    found = tuple((stem, doc) for stem, doc in docs if isinstance(doc, dict) and doc.get("form") == form
                  and doc.get("line_engine") == engine)
    assert found, (
        f"no roster genre on the {form!r} Form names the {engine!r} line engine, so a harness of that engine has "
        f"nothing to run -- name an engine a genre declares")
    return found


def engine_field(*, form: str, engine: str, field: str) -> object:
    """The one value the roster's genres on the `form` technique give `field` when their `line_engine:` is
    `engine` -- `form_field` narrowed to one engine, for a Form that more than one line engine stands behind
    (`composition_model/solo_line_engines.py`). A test of one engine reads that engine's genres only, so a
    second engine's genre on the same Form never makes it ambiguous. Read from the roster, never written in
    a test (M010); none, or two different values, refuses and names what the roster gave."""
    docs = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(_GENRES.glob("*.yaml"))]
    found = sorted({d[field] for d in docs if isinstance(d, dict) and d.get("form") == form
                    and d.get("line_engine") == engine and d.get(field)})
    assert len(found) == 1, (
        f"the roster gives {field} {found} on the {form!r} Form's {engine!r} line engine; a test of that "
        f"engine needs exactly one -- parameterise the test, or name an engine a genre declares")
    return found[0]
