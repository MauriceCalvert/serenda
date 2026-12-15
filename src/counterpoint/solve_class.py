"""The LEXICOGRAPHIC countersubject solve: each PRICED family minimised in turn, the preference objective maximised with
every family held at its minimum (M3c.2: output/nvoice_parts/m3/m3c/design_m3c.md S3, D-M3c-1; operator ruling
2026-10-02, "re-draw the duetti"; shadowing added by lane C 2026-10-03, `law_shadow`). Never a weight: no ratio is
tuned between a family and the preference terms.

Today's model and objective run first (the plain solve). The library sweep's families, in order: the METRIC CLASS
(`law_metric_class`), then SHADOWING (`law_shadow`, the countersubject landing on the subject's note at the octave or
unison), then OFF-CHORD STRIKES (`law_off_chord`, the countersubject striking a beat outside the frame's chord;
2026-12-15). For each family whose count on the incumbent is positive, a fresh copy of the model minimises it under the
bounds already set, hinted with the incumbent; where the minimum is strictly below the incumbent's count it becomes the
bound and the new incumbent, else the incumbent's count is the bound. Only where some family improved does a final copy
solve the preference objective under every bound; a stage that finds nothing keeps the plain incumbent. Priced, never a
veto (`metric_parallels.md` decision 4): the worst outcome is today's countersubject.

*build* makes one fresh model of the draw (the same drawn rhythm and span bound every call) WITH its preference
objective posted; a family's minimise replaces it on the copies that minimise.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace

from ortools.sat.python import cp_model

from counterpoint.extract import SolvedPair, extract_pair
from counterpoint.law_metric_class import class_count, class_terms
from counterpoint.law_off_chord import off_chord_count, off_chord_terms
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


def off_chord_family(*, v: int) -> Family:
    """Voice *v*'s notes struck on a beat outside the frame's chord there (`law_off_chord`)."""
    return Family(
        count=lambda gm, vals: off_chord_count(frame=gm.frame, geom=gm.geom, midi=vals.midi, attack=vals.attack, v=v),
        terms=lambda gm, vt: off_chord_terms(gm=gm, v=v, tag=f"oc{v}"))


# The library sweep's 2-voice families: the metric class, then shadowing on (S, CS1), then CS1's off-chord strikes.
_CLASS: Family = Family(
    count=lambda gm, vals: class_count(midi=vals.midi, geom=gm.geom, metre=gm.frame.metre),
    terms=lambda gm, vt: class_terms(gm, vt))
LIBRARY_FAMILIES: tuple[Family, ...] = (_CLASS, shadow_family(hi=0, lo=1), off_chord_family(v=1))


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


@dataclass(frozen=True)
class _Chain:
    """One draw's lexicographic solve part-way: the plain model (it carries the geometry the families count on),
    the plain solve's pair, the incumbent's values, the bound each priced family has set so far, and whether any
    family improved on the plain solve."""
    gm: GridModel
    kept: SolvedPair
    incumbent: Values
    bounds: tuple[int, ...] = ()
    improved: bool = False


def _start(build: Build) -> _Chain | None:
    """The plain solve; None where the plain model is infeasible (reject-on-infeasible, #0076)."""
    gm, _vt, _md = build()
    plain = max_solver()
    if plain.solve(gm.model) not in _FOUND:
        return None
    return _Chain(gm=gm, kept=extract_pair(gm=gm, value=plain.value), incumbent=_values(gm, plain))


def _priced(chain: _Chain, family: Family, *, build: Build, families: tuple[Family, ...]) -> _Chain:
    """The chain after *family* is priced: a fresh copy of the model minimises it under the bounds so far."""
    count: int = family.count(chain.gm, chain.incumbent)
    incumbent, improved = chain.incumbent, chain.improved
    if count > 0:
        gma, vta = _bounded(build=build, families=families, bounds=list(chain.bounds))
        gma.model.minimize(sum(family.terms(gma, vta)))
        _hint(gma, chain.incumbent)
        least = max_solver()
        found: Values | None = _values(gma, least) if least.solve(gma.model) in _FOUND else None
        if found is not None and family.count(chain.gm, found) < count:
            incumbent, count, improved = found, family.count(chain.gm, found), True
    return replace(chain, incumbent=incumbent, bounds=(*chain.bounds, count), improved=improved)


def _finished(chain: _Chain, *, build: Build, families: tuple[Family, ...]) -> SolvedPair:
    """The chain's pair: the plain solve's where no family improved (or the last solve found nothing), else the
    preference objective solved under every bound the chain has set."""
    if not chain.improved:
        return chain.kept
    gmb, _vtb = _bounded(build=build, families=families, bounds=list(chain.bounds))
    _hint(gmb, chain.incumbent)
    best = max_solver()
    if best.solve(gmb.model) not in _FOUND:
        return chain.kept
    return extract_pair(gm=gmb, value=best.value)


def solve_with_alternatives(*, build: Build, families: tuple[Family, ...], alternatives: tuple[int, ...] = (),
                            ) -> tuple[SolvedPair | None, list[SolvedPair]]:
    """One draw: the plain solve, then each family priced in turn (module docstring), and with it the solve over
    each PREFIX of *families* named in *alternatives* (0 the plain solve alone, 1 the first family only). A prefix's
    stages are the chain's own first stages -- the solver is deterministic and every call builds the same model --
    so they are worked once and only the prefix's final solve is added. None (and no alternatives) where the plain
    model is infeasible. Only VALUES outlive a stage: one model is alive at a time."""
    chain = _start(build)
    if chain is None:
        return None, []
    prefixes: list[_Chain] = [chain]
    for family in families:
        prefixes.append(_priced(prefixes[-1], family, build=build, families=families))
    return (_finished(prefixes[-1], build=build, families=families),
            [_finished(prefixes[k], build=build, families=families) for k in alternatives])


def solve_lexicographic(*, build: Build, families: tuple[Family, ...]) -> SolvedPair | None:
    """One draw: the plain solve, then each family priced in turn (module docstring)."""
    return solve_with_alternatives(build=build, families=families)[0]


def solve_priced(*, build: Callable[[], tuple[GridModel, Verticals, Melodic]], price_class: bool,
                 keep_class_only: bool,
                 extra_terms: Callable[[GridModel], list[cp_model.LinearExpr]] | None = None) -> list[SolvedPair]:
    """One draw's countersubjects (empty when infeasible): the plain solve, or (with *price_class*, the library sweep)
    the lexicographic one over the metric class and then shadowing -- and, with *keep_class_only* (a MINOR library
    draw), ALSO the class-only countersubject master's sweep solved, when it differs, so the frame's capability-first
    choice can keep a grail the shadow price would cost (`subject_dcp_result_rank._repriced` prefers the fewer shadows
    among equally capable peers). The master shares the plain and class stages with the priced solve. *build* posts
    no objective; the preference objective is added here."""
    def posted() -> tuple[GridModel, Verticals, Melodic]:
        gm, vt, md = build()
        add_objective(gm=gm, vt=vt, md=md, extra_terms=tuple(extra_terms(gm)) if extra_terms else ())
        return gm, vt, md
    first, masters = solve_with_alternatives(
        build=posted, families=LIBRARY_FAMILIES if price_class else (),
        alternatives=(1,) if price_class and keep_class_only else ())
    if first is None:
        return []
    same: bool = not masters or [v.midis for v in masters[0].voices] == [v.midis for v in first.voices]
    return [first] if same else [first, masters[0]]
