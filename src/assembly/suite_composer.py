"""Compose a suite / partita: a sequence of movements in a shared home key.

genre_taxonomy.md Phase 5 (ruled S9.4, in scope). An assembly occasion is a
container ABOVE the Form axis: it composes each movement genre in turn (via the
shared compose() driver -- no model surgery), binding them with KEY UNITY (one home
key across the whole set) and INTER-MOVEMENT CONTRAST (the movements are distinct
occasions/forms, so their textures and metres differ). The movement list is data
(data/taxonomy/suites.yaml, A003), so a new assembly ordering is a YAML edit; its
forms -- a bare list, ``{consort, movements}``, and ``{consort, chains}`` whose chain
the work's seed draws (toccata_implement.md S4g) -- are read by `assembly.suite_plan`.
The mapping form binds ONE consort across the whole set (so every movement is scored
for the same instruments -- compass clamp + GM programs) and tunes each movement's
tempo / knobs WITHOUT editing the shared genre presets.

Determinism (A005): each movement is composed at ``seed + index * salt`` -- a
distinct, reproducible seed per movement, so the movements differ but the whole
suite re-renders identically.
"""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from assembly.assembly_presets import assert_movements_composable
from assembly.opening_cell import opening_cell
from assembly.suite_plan import SUITES_PATH, SuitePlan, load_suite_plan
from common.constants import HUMANISATION_DEFAULT_STYLE
from driver import ComposeResult, compose
from driver_scoring import GENRES_DIR
from output.key_notation import engravable_key

# Decorrelates each movement's seed from its neighbours (A005): a distinct,
# reproducible per-movement stream from the one suite seed.
_SEED_MOVEMENT_SALT: int = 1009
# A movement's `head_from: opening` hands it the work's OPENING CELL, read off the first movement as composed
# (`assembly.opening_cell`), as its brief's `opening_cell` (toccata_implement.md S4c item 8).
_HEAD_FROM_OPENING: str = "opening"


@dataclass(frozen=True)
class Movement:
    """One composed movement of an assembly."""

    index: int          # 1-based movement number
    occasion: str       # the movement's genre/occasion (e.g. "allemande")
    result: ComposeResult


@dataclass(frozen=True)
class SuiteResult:
    """A composed suite / partita: its ordered movements in one home key."""

    occasion: str       # "suite" | "partita" | ...
    home_key: str
    movements: list[Movement]
    chain: str | None = None    # the chain drawn, for a suite of `chains` (toccata_implement.md S4g)


def compose_suite(
    *,
    occasion: str,
    home_key: str,
    seed: int = 42,
    output_dir: Path | None = None,
    tempo_bpm: int | None = None,
    humanise_profile: str | None = HUMANISATION_DEFAULT_STYLE,
    trace: bool = True,
    seeds: tuple[int | None, ...] | None = None,
    consorts: tuple[str | None, ...] | None = None,
    consort_layouts: tuple[str | None, ...] | None = None,
    ornamentation: str | None = None,
    pdf: bool = False,
    annotate: bool | None = None,
) -> SuiteResult:
    """Compose every movement of *occasion* in the shared *home_key*. Each
    movement is a full compose() in its own subfolder (when output_dir is given),
    at a per-movement seed, scored for the suite's shared consort
    and with its per-movement tempo + brief overrides applied. Returns the ordered
    movements. *seeds* and *consorts*, one entry a movement, name a movement's seed or
    consort outright where an entry is not None (the caller's explicit choice: a fugue whose
    salted seed its planner refuses, or a fugue for four players on the one harpsichord,
    toccata.md S6o.2-S6o.3); every other movement takes the salted seed and the suite's consort."""
    plan: SuitePlan = load_suite_plan(occasion, seed=seed)
    for named, per in (("seeds", seeds), ("consorts", consorts), ("consort layouts", consort_layouts)):
        assert per is None or len(per) == len(plan.movements), (
            f"assembly {occasion!r}: {len(per or ())} explicit {named} for its movements -- one entry a movement")
    # PARKED suites refuse here, before any movement composes (operator ruling 2026-09-15, #0375).
    assert_movements_composable(genres=tuple(m.genre for m in plan.movements), occasion=occasion,
                                genres_dir=GENRES_DIR)
    movements: list[Movement] = []
    for i, mvt in enumerate(plan.movements):
        mvt_out: Path | None = (
            output_dir / f"{i + 1}_{mvt.genre}" if output_dir is not None else None
        )
        brief_dict: dict = {
            "genre": mvt.genre,
            "home_key": engravable_key(mvt.home_key(home_key)),
            "seed": seed + i * _SEED_MOVEMENT_SALT if seeds is None or seeds[i] is None else seeds[i],
            **mvt.overrides,
        }
        assert mvt.head_from in (None, _HEAD_FROM_OPENING) and (mvt.head_from is None or movements), (
            f"{SUITES_PATH.name}: {occasion!r} movement {mvt.genre!r} head_from {mvt.head_from!r}: the one source "
            f"is {_HEAD_FROM_OPENING!r}, read off a movement composed before it")
        if ornamentation is not None:
            brief_dict["ornamentation"] = ornamentation
        if mvt.head_from is not None:
            first: ComposeResult = movements[0].result
            assert first.brief is not None, f"{occasion!r}: the first movement's brief is needed for its metre"
            brief_dict["opening_cell"] = list(opening_cell(first.notes, home_key=first.brief.home_key,
                                                           beat=Fraction(1, first.brief.metre[1])))
            # ... and the subjects the earlier movements played, so each states its own (toccata_implement.md S4e).
            brief_dict["avoid_subjects"] = [m.result.drawn_subject for m in movements if m.result.drawn_subject]
        # The suite's ONE consort binds every movement (compass clamp + GM programs).
        if plan.consort is not None:
            brief_dict["consort"] = plan.consort
            if plan.consort_layout is not None:
                brief_dict["consort_layout"] = plan.consort_layout
        if consorts is not None and consorts[i] is not None:
            brief_dict["consort"] = consorts[i]
            brief_dict.pop("consort_layout", None)
        if consort_layouts is not None and consort_layouts[i] is not None:
            brief_dict["consort_layout"] = consort_layouts[i]
        # A per-movement tempo overrides the global suite tempo (which itself
        # overrides the genre's own); None falls through to the genre default.
        movement_tempo: int | None = mvt.tempo if mvt.tempo is not None else tempo_bpm
        result: ComposeResult = compose(
            brief_dict=brief_dict,
            output_dir=mvt_out,
            tempo_bpm=movement_tempo,
            trace=trace,
            humanise_profile=humanise_profile,
            pdf=pdf, annotate=annotate,
        )
        movements.append(Movement(index=i + 1, occasion=mvt.genre, result=result))
    return SuiteResult(occasion=occasion, home_key=home_key, movements=movements, chain=plan.chain)
