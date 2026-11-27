"""The LEXICOGRAPHIC countersubject solve: each PRICED family minimised in turn, the preference objective maximised with
every family held at its minimum (M3c.2: output/nvoice_parts/m3/m3c/design_m3c.md S3, D-M3c-1; operator ruling
2026-10-02, "re-draw the duetti"; shadowing added by lane C 2026-10-03, `law_shadow`). Never a weight: no ratio is
tuned between a family and the preference terms.

Today's model and objective run first (the plain solve). The library sweep's families, in order: the METRIC CLASS
(`law_metric_class`), then SHADOWING (`law_shadow`, the countersubject landing on the subject's note at the octave or
unison). For each family whose count on the incumbent is positive, a fresh copy of the model minimises it under the
bounds already set, hinted with the incumbent; where the minimum is strictly below the incumbent's count it becomes the
bound and the new incumbent, else the incumbent's count is the bound. Only where some family improved does a final copy
solve the preference objective under every bound; a stage that finds nothing keeps the plain incumbent. Priced, never a
veto (`metric_parallels.md` decision 4): the worst outcome is today's countersubject.

*build* makes one fresh model of the draw (the same drawn rhythm and span bound every call) WITH its preference
objective posted; a family's minimise replaces it on the copies that minimise.
"""

from collections.abc import Callable
from dataclasses import dataclass

from ortools.sat.python import cp_model

from counterpoint.extract import SolvedPair, extract_pair
from counterpoint.law_metric_class import class_count, class_terms
from counterpoint.law_shadow import shadow_count, shadow_terms
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.objective import add_objective
from counterpoint.solve_pref import max_solver
from counterpoint.vertical import Verticals

Build = Callable[[], tuple[GridModel, Verticals, Melodic]]
_FOUND: tuple[int, ...] = (cp_model.OPTIMAL, cp_model.FEASIBLE)


@dataclass(frozen=True)
class Values:
    """A solved model's per-cell MIDI and attack values (held instead of the model, so one model lives at a time)."""
    midi: list[list[int]]
    attack: list[list[int]]


@dataclass(frozen=True)
class Family:
    """One priced family: its count on solved values (the draw's model gives geometry and metre), and its terms on a
    fresh model."""
    count: Callable[[GridModel, Values], int]
    terms: Callable[[GridModel, Verticals], list]


def _values(gm: GridModel, solver: cp_model.CpSolver) -> Values:
    return Values(midi=[[solver.value(x) for x in row] for row in gm.midi],
                  attack=[[solver.value(x) for x in row] for row in gm.attack])


def shadow_family(*, hi: int, lo: int) -> Family:
    """Shadowing on the pair (*hi*, *lo*), the verticals a build returns being that pair's."""
    return Family(
        count=lambda gm, vals: shadow_count(midi=vals.midi, attack=vals.attack, hi=hi, lo=lo),
        terms=lambda gm, vt: shadow_terms(gm=gm, vt=vt, hi=hi, lo=lo, tag=f"sh{hi}{lo}"))


# The library sweep's 2-voice families: the metric class, then shadowing on (S, CS1).
_CLASS: Family = Family(
    count=lambda gm, vals: class_count(midi=vals.midi, geom=gm.geom, metre=gm.frame.metre),
    terms=lambda gm, vt: class_terms(gm, vt))
LIBRARY_FAMILIES: tuple[Family, ...] = (_CLASS, shadow_family(hi=0, lo=1))


def _hint(gm: GridModel, vals: Values) -> None:
    for v in range(gm.frame.n_voices):
        for c in range(gm.n_cells):
            gm.model.add_hint(gm.midi[v][c], vals.midi[v][c])
            gm.model.add_hint(gm.attack[v][c], vals.attack[v][c])


def _bounded(*, build: Build, families: tuple[Family, ...], bounds: list[int]) -> tuple[GridModel, Verticals]:
    """A fresh model of the draw with each of the first len(*bounds*) families held at or under its bound."""
    gm, vt, _md = build()
    for family, bound in zip(families, bounds):
        gm.model.add(sum(family.terms(gm, vt)) <= bound)
    return gm, vt


def solve_lexicographic(*, build: Build, families: tuple[Family, ...]) -> SolvedPair | None:
    """One draw: the plain solve, then each family priced in turn (module docstring). None where the plain model is
    infeasible (reject-on-infeasible, #0076). Only VALUES outlive a stage: one model is alive at a time."""
    gm, _vt, _md = build()
    plain = max_solver()
    if plain.solve(gm.model) not in _FOUND:
        return None
    kept: SolvedPair = extract_pair(gm=gm, value=plain.value)
    incumbent: Values = _values(gm, plain)
    bounds: list[int] = []
    improved: bool = False
    for family in families:
        count: int = family.count(gm, incumbent)
        if count > 0:
            gma, vta = _bounded(build=build, families=families, bounds=bounds)
            gma.model.minimize(sum(family.terms(gma, vta)))
            _hint(gma, incumbent)
            least = max_solver()
            found: Values | None = _values(gma, least) if least.solve(gma.model) in _FOUND else None
            if found is not None and family.count(gm, found) < count:
                incumbent, count, improved = found, family.count(gm, found), True
        bounds.append(count)
    if not improved:
        return kept
    gmb, _vtb = _bounded(build=build, families=families, bounds=bounds)
    _hint(gmb, incumbent)
    best = max_solver()
    if best.solve(gmb.model) not in _FOUND:
        return kept
    return extract_pair(gm=gmb, value=best.value)


def solve_priced(*, build: Callable[[], tuple[GridModel, Verticals, Melodic]], price_class: bool,
                 keep_class_only: bool,
                 extra_terms: Callable[[GridModel], list[cp_model.LinearExpr]] | None = None) -> list[SolvedPair]:
    """One draw's countersubjects (empty when infeasible): the plain solve, or (with *price_class*, the library sweep)
    the lexicographic one over the metric class and then shadowing -- and, with *keep_class_only* (a MINOR library
    draw), ALSO the class-only countersubject master's sweep solved, when it differs, so the frame's capability-first
    choice can keep a grail the shadow price would cost (`subject_dcp_result_rank._repriced` prefers the fewer shadows
    among equally capable peers). *build* posts no objective; the preference objective is added here."""
    def posted() -> tuple[GridModel, Verticals, Melodic]:
        gm, vt, md = build()
        add_objective(gm=gm, vt=vt, md=md, extra_terms=tuple(extra_terms(gm)) if extra_terms else ())
        return gm, vt, md
    first: SolvedPair | None = solve_lexicographic(build=posted, families=LIBRARY_FAMILIES if price_class else ())
    if first is None:
        return []
    if not (price_class and keep_class_only):
        return [first]
    master: SolvedPair | None = solve_lexicographic(build=posted, families=LIBRARY_FAMILIES[:1])
    same: bool = master is None or [v.midis for v in master.voices] == [v.midis for v in first.voices]
    return [first] if same else [first, master]
