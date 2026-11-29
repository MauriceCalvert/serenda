"""The PAIR RELATIONS loader, `common.pair_relations_load` (docs/Tier3_Design/nvoice_parts.md S5.3; the parts core's K9d).

`data/formations/_pair_relations.yaml` holds the fusion and collision DEFINITIONS the checker's part kinds and the
parts census both read. Falsifiers first (E007): a missing key, an unknown key, a wrong schema, a bool where a count
is wanted, a non-number, and a run bound under 2 are each refused; and the coupling assert refuses a formation whose
veto disagrees with the census's "sustained" fusion. The shipped file's moved values are the census's CensusParams
values, value AND type (the census's echo prints the type).
"""
import sys
from dataclasses import fields, replace
from pathlib import Path

import pytest
import yaml

from checker.pair_scope import formation_scope
from common.constants_formation import FORMATIONS_DIR, PAIR_RELATIONS_PATH
from common.formation_load import load_formation
from common.pair_relations_load import PairRelations, assert_fusion_coupled, load_pair_relations

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "research"))
from nvoice_formation_load import load_formations  # noqa: E402

_SHIPPED: dict = yaml.safe_load(PAIR_RELATIONS_PATH.read_text(encoding="utf-8"))
_MOVED: tuple[str, ...] = ("coincidence_tolerance", "doubling_pc_share", "proximity_semitones", "fused_coverage_min",
                           "fused_sync_min", "fused_semblant_min", "sustained_fusion_bars")


def _write(tmp_path: Path, doc: dict) -> Path:
    path = tmp_path / "_pair_relations.yaml"
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return path


def check_the_shipped_file_loads_with_the_pinned_types() -> None:
    relations = load_pair_relations()
    assert all(type(getattr(relations, f.name)) is f.type for f in fields(PairRelations))
    assert relations.collision_run_onsets == 2


def check_the_moved_values_are_the_census_params_value_and_type() -> None:
    relations, params = load_pair_relations(), load_formations().params
    assert set(_MOVED) == {f.name for f in fields(PairRelations)} - {"collision_run_onsets"}
    for key in _MOVED:
        ours, theirs = getattr(relations, key), getattr(params, key)
        assert (ours, type(ours)) == (theirs, type(theirs)), key


def check_a_fixture_copy_of_the_shipped_file_loads(tmp_path: Path) -> None:
    assert load_pair_relations(_write(tmp_path, dict(_SHIPPED))) == load_pair_relations()


def _without(key: str) -> dict:
    return {k: v for k, v in _SHIPPED.items() if k != key}


@pytest.mark.parametrize("doc, match", [
    (_without("fused_sync_min"), "keys"),
    ({**_SHIPPED, "collision_max_beats": 1}, "keys"),                 # a veto bound is the formation's, never here
    ({**_SHIPPED, "schema": "formation"}, "schema"),
    ({**_SHIPPED, "proximity_semitones": True}, "proximity_semitones"),
    ({**_SHIPPED, "fused_sync_min": "most"}, "fused_sync_min"),
    ({**_SHIPPED, "sustained_fusion_bars": 1}, "sustained_fusion_bars"),
    ({**_SHIPPED, "collision_run_onsets": 1}, "collision_run_onsets"),
], ids=["missing key", "unknown key", "wrong schema", "bool for a count", "non-number", "sustained under 2",
        "run under 2"])
def check_a_malformed_file_is_refused(tmp_path: Path, doc: dict, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        load_pair_relations(_write(tmp_path, doc))


def check_the_coupling_refuses_a_formation_whose_veto_disagrees() -> None:
    formation = replace(load_formation("trio_3"), fusion_max_bars=2)
    with pytest.raises(AssertionError, match="sustained_fusion_bars"):
        assert_fusion_coupled(relations=load_pair_relations(), formation=formation)
    with pytest.raises(AssertionError, match="trio_3.yaml"):
        formation_scope(formation)


def check_every_shipped_formation_is_coupled() -> None:
    relations = load_pair_relations()
    stems = sorted(p.stem for p in FORMATIONS_DIR.glob("*.yaml") if not p.stem.startswith("_"))
    assert "trio_3" in stems
    for stem in stems:
        assert_fusion_coupled(relations=relations, formation=load_formation(stem))
    assert_fusion_coupled(relations=replace(relations, sustained_fusion_bars=3),
                          formation=replace(load_formation("duo_2"), fusion_max_bars=2))
