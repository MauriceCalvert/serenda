"""Subject selection and capability filters for fresh CLI sweeps."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from subject_generator.subject_dcp_compose_pool import compose_pool
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_filter_report import filter_counts
from subject_generator.subject_dcp_filtered_unit import search_filtered
from subject_generator.subject_dcp_filters import CLEAN_COUNTERPOINT, filters_of, layer_distances, matches, required_clean_exchanges, tonal_match
from subject_generator.subject_dcp_mapping import mapped_subjects
from subject_generator.subject_dcp_stage_one import map_units
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from tools.dcp.dcp_subject_search import _build_parser, _open_run


def check_filter_counts_keep_independent_passes_and_unassessed_pairs_separate() -> None:
    order = ("pair_certification", "tenth", "mirror")
    rows = [
        {"pair_certification": False},
        {"pair_certification": True, "tenth": False, "mirror": True},
        {"pair_certification": True, "tenth": True, "mirror": False},
    ]
    assert filter_counts(order, rows) == {
        "pair_certification": {"alone": 2, "evaluated": 3, "cumulative": 2},
        "tenth": {"alone": 1, "evaluated": 2, "cumulative": 1},
        "mirror": {"alone": 1, "evaluated": 2, "cumulative": 0},
    }


def check_tonal_selection_precedes_the_unit_limit() -> None:
    candidates = (compose_pool(key="Am", opening_degree=1, seed=0, min_notes=7)
                  + compose_pool(key="Am", opening_degree=5, seed=0, min_notes=7))
    options = {"metre": (4, 4), "bars": 1}
    fitting = [(line, subject) for line in candidates for subject in mapped_subjects((line,), **options, limit=1)]
    real = tuple(line for line, subject in fitting if not tonal_match(subject))
    tonal = tuple(line for line, subject in fitting if tonal_match(subject))
    assert real and tonal, "the composed pool must hold both kinds for this test to bind"
    ordinary, = mapped_subjects(real + tonal, **options, limit=1)
    assert not tonal_match(ordinary)
    selected, = mapped_subjects(real + tonal, **options, limit=1, select=tonal_match)
    assert tonal_match(selected)


def check_the_two_voice_quality_rules_are_saved_with_fresh_plans(tmp_path: Path) -> None:
    parser = _build_parser()
    args = parser.parse_args(["--out", str(tmp_path), "--metre", "4/4", "--cs"])
    run, plan = _open_run(args)
    assert plan.configs[0]["filters"] == {"cs": 1, CLEAN_COUNTERPOINT: 1}
    assert _open_run(parser.parse_args(["--resume", str(run)]))[1] == plan
    assert required_clean_exchanges({CLEAN_COUNTERPOINT: 1, "tenth": 1, "twelfth": 1}) == (9, 11)


def check_the_grail_options_survive_resume(tmp_path: Path) -> None:
    parser = _build_parser()
    args = parser.parse_args(["--out", str(tmp_path), "--metre", "4/4", "--length-bars", "1",
                              "--min-notes", "7", "--tonal", "--cs", "--cs2", "--stretto", "1",
                              "--nooctave", "--mirror", "1", "--tenth", "--twelfth"])
    run, plan = _open_run(args)
    assert _open_run(parser.parse_args(["--resume", str(run)]))[1] == plan
    filters = plan.configs[0]["filters"]
    pairs = SimpleNamespace(stretto_offsets=[1], inversion_stretto_offsets=[1])
    assert layer_distances(filters) == (9, 11)
    assert matches(pair=pairs, filters=filters, intervals={10, 12})
    assert not matches(pair=pairs, filters=filters, intervals={8, 10, 12})
    assert not matches(pair=pairs, filters=filters, intervals={12})
    pairs.inversion_stretto_offsets.clear()
    assert not matches(pair=pairs, filters=filters, intervals={10, 12})


@pytest.mark.parametrize("flags", [("--octave", "--nooctave"), ("--mirror", "-1")])
def check_invalid_filters_are_rejected(flags: tuple[str, ...]) -> None:
    with pytest.raises(SystemExit):
        _build_parser().parse_args(flags)


def check_double_and_triple_require_certified_exchanges() -> None:
    parser = _build_parser()
    assert filters_of(parser.parse_args(["--triple", "--twelth"])) == {
        "triple": 1, "cs2": 1, "cs": 1, "twelfth": 1}
    assert filters_of(parser.parse_args(["--cs2"])) == {"cs2": 1, "cs": 1}
    pair = SimpleNamespace(stretto_offsets=[], inversion_stretto_offsets=[])
    assert matches(pair=pair, filters={"double": 1}, intervals=set(), double_intervals={10})
    assert not matches(pair=pair, filters={"triple": 1}, intervals=set(), double_intervals={10})
    assert matches(pair=pair, filters={"triple": 1}, intervals={10}, double_intervals={10})


def check_solo_search_writes_and_resumes_a_subject_receipt(tmp_path: Path) -> None:
    pool = compose_pool(key="Am", opening_degree=5, seed=0, min_notes=7)
    _, units, _ = map_units(seeds=[0], units=[("minor", 5, None)], cache={("Am", 5, 0): pool},
                            metre=(4, 4), bars=1, limit=1, filters={"tonal": 1})
    brief = build_search_brief(mode="minor", seed=0, length_bars=1, metre=(4, 4), harmonic_rhythm="bar")
    kwargs = {"brief": brief, "seed": 0, "restrike_max": None, "skeleton": None,
              "subjects": units[0][3], "path": tmp_path, "tempo": 100, "develop_phrasing": True,
              "filters": {"tonal": 1}}
    assert search_filtered(**kwargs) == (0, [])
    receipt, = tmp_path.glob("*.yaml")
    content = yaml.safe_load(receipt.read_text(encoding="utf-8"))
    assert content["subject"]["answer_type"] == "tonal"
    assert content["combinations"] == []
    midi = receipt.with_suffix(".mid")
    stamp = midi.stat().st_mtime_ns
    assert search_filtered(**kwargs) == (0, [])
    assert midi.stat().st_mtime_ns == stamp
