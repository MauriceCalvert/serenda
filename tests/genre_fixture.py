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

_GENRES = Path(__file__).resolve().parent.parent / "data" / "genres"


def roster_genres() -> list[str]:
    """The single-word genre stems the roster offers today, sorted for determinism."""
    return sorted(p.stem for p in _GENRES.glob("*.yaml") if "_" not in p.stem)


def a_composable_genre() -> str:
    """One roster genre -- a stable, cull-surviving pick for a vehicle test. Purely
    roster-derived: the returned name is whatever `data/genres/` holds, not a literal."""
    genres = roster_genres()
    assert genres, "no composable genre in data/genres/; the roster is empty"
    return genres[0]


def form_field(*, form: str, field: str) -> str:
    """The one value the roster's genres on the `form` technique give `field`. Read from the roster, never
    written in a test (M010); two different values on one Form make a test pinned to either ambiguous, so it
    refuses and the test must be parameterised."""
    docs = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(_GENRES.glob("*.yaml"))]
    found = sorted({d[field] for d in docs if isinstance(d, dict) and d.get("form") == form and d.get(field)})
    assert len(found) == 1, f"the roster gives {field} {found} on the {form!r} Form; parameterise the test"
    return found[0]


def plan_slice(*, form: str) -> str:
    """The one corpus slice the roster's genres on the `form` technique name with `plan_models:` -- the
    directory of model plans (`data/models/<slice>/`) and grammar (`data/grammars/<slice>/`) that Form
    follows."""
    return form_field(form=form, field="plan_models")
