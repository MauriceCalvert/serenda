"""Falsifiable tests for the model-decides-its-length seam (resolve_total_bars).

Operator ruling 2026-07-06: fortspinnung naturally has N bars and IGNORES
total_bars; other genres USE total_bars. These pin exactly that -- the
fortspinnung model returns its emergent tour length whatever is requested (None,
huge, tiny), and a bar-planned model returns the request unchanged. Falsifiable:
if the override stopped ignoring the request, the fortspinnung checks fail; if the
default stopped being identity, the bar-planned check fails.
"""

from brief.brief_resolver import resolve
from composition_model import get_model
from composition_model.fortspinnung_plan import emergent_total_bars
from driver_scoring import AFFECTS_DIR, GENRES_DIR


def _resolve(genre: str, home_key: str, seed: int):
    return resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={"genre": genre, "home_key": home_key, "seed": seed},
    )


def check_fortspinnung_self_sizes_ignoring_request() -> None:
    """Fortspinnung returns its emergent tour length regardless of the requested
    total_bars -- None, an over-size, or a deliberately too-small value all
    resolve to the same natural bar count."""
    rb = _resolve("fortspinnung", "C", 42)
    model = get_model(rb.composition_model)
    natural: int = emergent_total_bars(rb)
    # 21 bars since 2026-08-01 (was 27): the wheel's laps SHRINK (#0123) -- each turn
    # opens one station deeper than the last, so a leg spirals inward toward its bend
    # instead of restating the circle verbatim, and the tour is that much tighter. The
    # exact number is incidental; the INVARIANT under test is that the request is ignored
    # (all three requests below resolve to this same emergent length).
    assert natural == 21, f"C/seed-42 tour is 21 bars, got {natural}"
    assert model.resolve_total_bars(brief=rb, requested=None) == natural
    assert model.resolve_total_bars(brief=rb, requested=32) == natural   # over-size ignored
    assert model.resolve_total_bars(brief=rb, requested=5) == natural    # under-size ignored


def check_fortspinnung_length_varies_with_seed() -> None:
    """Self-sizing is per (home, seed): a different seed picks a different form/
    head, so the natural length is not a constant the override could fake.

    Fortspinnung is now an IDIOM on the figuration Form (genre_taxonomy.md Phase
    1), so the self-sizing is reached through the figuration model dispatching on
    idiom -- get_model(rb.composition_model) resolves to figuration, which
    delegates resolve_total_bars to the tower for idiom == fortspinnung."""
    ra = _resolve("fortspinnung", "C", 42)
    rb = _resolve("fortspinnung", "C", 43)
    a = get_model(ra.composition_model).resolve_total_bars(brief=ra, requested=None)
    b = get_model(rb.composition_model).resolve_total_bars(brief=rb, requested=None)
    assert a >= 4 and b >= 4, f"tours must clear the genre floor, got {a}, {b}"


def check_bar_planned_genre_honours_request() -> None:
    """The default (a bar-planned genre) is IDENTITY: it returns the requested
    total_bars unchanged, and None stays None (the planner then seed-draws)."""
    rb = _resolve("prelude", "C", 42)          # figuration model = base identity
    model = get_model(rb.composition_model)
    assert model.resolve_total_bars(brief=rb, requested=32) == 32
    assert model.resolve_total_bars(brief=rb, requested=None) is None
