"""Load the PAIR RELATIONS, `data/formations/_pair_relations.yaml`: fusion's and collision's DEFINITION thresholds.

The definitions are the parts census's (docs/Tier4_Specs/nvoice_parts_census.md S2, S4), so the plan, the checker
and the census ruler speak one language (docs/Tier3_Design/nvoice_parts.md S5.3). They moved out of the census's
`data/selection/formations.yaml` into this one production file at the parts core's K9d, values unchanged; the
checker's part kinds read it here and the census reads it through this loader, so the two cannot hold two copies.
The two veto BOUNDS a pair is held to are the formation's (`Formation.fusion_max_bars`, `collision_max_beats`),
never this file's; `assert_fusion_coupled` ties the census's "sustained" to the first of them.

Exact keys, typed values (each field's type is `CensusParams`' in `tools/research/nvoice_formation.py`: a count is an int
>= 0 and never a bool, a share or a tolerance any number returned as a float, so the census's echo keeps its bytes),
and a refusal naming the fix. In `common/`, beside `formation_load`, so the checker and the tools may read it (A009).
"""
from dataclasses import dataclass, fields
from fractions import Fraction
from pathlib import Path

from common.artefact_gates import count, exact_keys, number, unique_yaml
from common.constants_formation import FORMATIONS_DIR, PAIR_RELATIONS_PATH, PAIR_RELATIONS_SCHEMA
from common.domain_formation import Formation

# A run of fused bars or of unison attacks this short passes by definition (a single fused bar, a single passing
# unison onset), so a definition below it would flag what S5.3 passes.
_MIN_RUN: int = 2
# The parsed relations by (path, text): the checker's part kinds read them on every `check_piece` (thousands per woven
# fugue, a YAML parse each -- a sixth of a fugue's compose time). Keyed on the file's TEXT, so an edited file is parsed
# afresh, never served stale.
_PARSED: dict[tuple[Path, str], "PairRelations"] = {}


@dataclass(frozen=True)
class PairRelations:
    """The definition thresholds (the file's comments say what each is and who reads it)."""
    coincidence_tolerance: float
    doubling_pc_share: float
    proximity_semitones: int
    fused_coverage_min: float
    fused_sync_min: float
    fused_semblant_min: float
    sustained_fusion_bars: int
    collision_run_onsets: int


def load_pair_relations(path: Path = PAIR_RELATIONS_PATH) -> PairRelations:
    """The pair relations at *path*, parsed and checked, or a refusal naming the fix."""
    assert path.is_file(), f"the pair relations file {path} is missing; restore data/formations/_pair_relations.yaml"
    text: str = path.read_text(encoding="utf-8")
    if (path, text) in _PARSED:
        return _PARSED[(path, text)]
    keys = frozenset(f.name for f in fields(PairRelations))
    d = exact_keys(raw=unique_yaml(text=text, source=str(path)),
                   keys=keys | {"schema"}, source=str(path))
    assert d["schema"] == PAIR_RELATIONS_SCHEMA, (
        f"{path}: `schema: {PAIR_RELATIONS_SCHEMA}` is required, got {d['schema']!r}; fix the file's schema line")
    relations = PairRelations(**{f.name: (count if f.type is int else number)(raw=d[f.name], source=f"{path} {f.name}")
                                 for f in fields(PairRelations)})
    assert relations.sustained_fusion_bars >= _MIN_RUN and relations.collision_run_onsets >= _MIN_RUN, (
        f"{path}: sustained_fusion_bars and collision_run_onsets must be >= {_MIN_RUN} (a single fused bar and a single "
        f"unison onset pass by definition, nvoice_parts.md S5.3); got {relations.sustained_fusion_bars} and "
        f"{relations.collision_run_onsets}")
    _PARSED[(path, text)] = relations
    return relations


def assert_fusion_coupled(*, relations: PairRelations, formation: Formation) -> None:
    """The census's SUSTAINED fusion is the formation's veto plus one bar: a run LONGER than `fusion_max_bars` is the
    run of at least `sustained_fusion_bars` the census counts, so the two can never drift apart."""
    assert relations.sustained_fusion_bars == formation.fusion_max_bars + 1, (
        f"{PAIR_RELATIONS_PATH} sets sustained_fusion_bars {relations.sustained_fusion_bars}, but "
        f"{FORMATIONS_DIR / (formation.name + '.yaml')} sets fusion_max_bars {formation.fusion_max_bars}: the census's "
        f"sustained fusion must be the formation's veto + 1; change one of the two files")


def exact(value: float) -> Fraction:
    """A threshold as the DECIMAL the file writes (0.9 -> 9/10), for the checker's exact Fraction arithmetic: the
    float nearest 0.9 lies above 9/10, so an exact 9/10 share compared with it would miss a threshold the census,
    reading floats, meets inclusively."""
    return Fraction(repr(value))
