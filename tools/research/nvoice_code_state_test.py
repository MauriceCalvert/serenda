"""tools/research/nvoice_code_state: the porcelain reader, the code-state record and the plan provenance record.

Falsifiers first (E007): a line that is not a porcelain line, a dirty draw path (in the record and in the
preflight), a digest that is not a sha256, an `extra` key that would overwrite a stamped one, a topic outside
data/ or output/ and an excluded folder outside data/ are each REFUSED. The porcelain cases moved here with the
function (from nvoice_finals_census_test). No compose; the one git call is the live HEAD read.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_code_state as cs  # noqa: E402
import nvoice_finals_census as census  # noqa: E402

SHA_A = "a" * 64
SHA_B = "0123456789abcdef" * 4
TOPIC = "data/mined/nvoice/plan_census_2v/"


def _clean_state() -> dict[str, object]:
    return cs.code_record(head="f" * 40, dirty=[], closure=["src/driver.py"], scan_roots=("src", "data"),
                          data_roots=("data",), data_exclude=(TOPIC,))


def _record(**over: object) -> dict[str, object]:
    kw: dict[str, object] = {"state": _clean_state(), "measurement": ["tools/research/census_nvoice_plans.py"],
                             "tool": "tools/research/census_nvoice_plans.py", "registration_sha256": SHA_A,
                             "population_sha256": SHA_B, "plans": [{"genre": "fixture", "seed": 1, "home_key": None}],
                             "refused": [], "cross_checks": {"trade_bars_checked": 12}}
    kw.update(over)
    return cs.plan_provenance_record(**kw)


def check_porcelain_paths_reads_renames_and_quoted_paths() -> None:
    assert cs.porcelain_paths([" M src/a.py", "?? tools/b.py", "R  src/old.py -> src/new.py",
                               ' M "src/a b.py"']) == ["src/a.py", "tools/b.py", "src/new.py", "src/a b.py"]


def check_a_line_no_longer_than_the_status_columns_is_refused() -> None:
    for bad in (" M ", " M", ""):
        with pytest.raises(AssertionError, match="is not a `git status --porcelain` line"):
            cs.porcelain_paths([bad])


def check_the_finals_census_imports_the_moved_functions_rather_than_copying_them() -> None:
    """A007: one definition. The finals census must still import (its registration test reads it)."""
    assert census.code_state is cs.code_state and census.REPO is cs.REPO
    assert not hasattr(census, "porcelain_paths") and not hasattr(census, "import_closure")


def check_the_record_reports_closure_code_and_data_but_not_the_topic() -> None:
    dirty = ["src/driver.py", "src/unloaded.py", "data/genres/prelude.yaml", TOPIC + "preregistration.yaml"]
    got = cs.code_record(head="h", dirty=dirty, closure=["src/driver.py", "tools/x.py"], scan_roots=("src", "data"),
                         data_roots=("data",), data_exclude=(TOPIC,))
    assert got["dirty_import_closure_files"] == ["src/driver.py"], "a dirty file the run never loaded is not its draw path"
    assert got["dirty_draw_path_data_files"] == ["data/genres/prelude.yaml"], "the topic the run writes is excluded"
    assert got["dirty_draw_path_files"] == ["data/genres/prelude.yaml", "src/driver.py"]
    assert got["import_closure_files"] == 2 and got["import_closure_scan_roots"] == ["src", "data"]


def check_an_exclusion_that_is_not_a_folder_prefix_is_refused() -> None:
    """`data/mined/nvoice/plan_census_2v` without its slash would also exclude `plan_census_2v_old/`."""
    with pytest.raises(AssertionError, match="must be folder prefixes"):
        cs.code_record(head="h", dirty=[], closure=[], scan_roots=("data",), data_roots=("data",),
                       data_exclude=("data/mined/nvoice/plan_census_2v",))


def check_the_live_code_state_names_head() -> None:
    state = cs.code_state(code_roots=cs.PLAN_DRAW_CODE_ROOTS, data_roots=cs.PLAN_DATA_ROOTS, data_exclude=(TOPIC,))
    head = str(state["head"])
    assert len(head) == 40 and set(head) <= set("0123456789abcdef")


def check_an_empty_scan_is_refused() -> None:
    with pytest.raises(AssertionError, match="name the roots"):
        cs.dirty_paths(())


def check_a_plan_provenance_record_carries_every_stamp() -> None:
    got = _record(extra={"note": "x"})
    assert got["registration_sha256"] == SHA_A and got["population_sha256"] == SHA_B
    assert got["cross_checks"] == {"trade_bars_checked": 12} and got["note"] == "x"
    assert got["dirty_measurement_files"] == ["tools/research/census_nvoice_plans.py"]
    assert json.loads(json.dumps(got)) == got, "the record is JSON as written"


def check_an_extra_key_that_would_overwrite_a_stamp_is_refused() -> None:
    with pytest.raises(AssertionError, match=r"extra keys \['code'\] would overwrite"):
        _record(extra={"code": {}})


def _dirty() -> dict[str, object]:
    return cs.code_record(head="h", dirty=["src/driver.py"], closure=["src/driver.py"], scan_roots=("src",),
                          data_roots=("data",))


def check_a_dirty_draw_path_is_refused() -> None:
    with pytest.raises(AssertionError, match="not built by HEAD"):
        _record(state=_dirty())
    with pytest.raises(AssertionError, match="not built by HEAD"):
        cs.assert_head(_dirty())
    cs.assert_head(_clean_state())


def check_a_digest_that_is_not_a_sha256_is_refused() -> None:
    for bad in ("a" * 63, "A" * 64, "g" * 64):
        with pytest.raises(AssertionError, match="not sha256 hex digests"):
            _record(registration_sha256=bad)


def check_no_plans_is_refused() -> None:
    with pytest.raises(AssertionError, match="at least one plan"):
        _record(plans=[])


def check_a_topic_outside_data_or_output_is_refused(tmp_path: Path) -> None:
    """Refused BEFORE anything is scanned or written, in the preflight and in the record alike: `data/` itself
    would exclude every data file, and a topic in a code tree or outside the repository is no census folder."""
    for bad in (tmp_path, cs.REPO / "tools", cs.REPO / "data", cs.REPO / "output"):
        with pytest.raises(AssertionError, match="is not a topic folder"):
            cs.plan_draw_state(bad)
        with pytest.raises(AssertionError, match="is not a topic folder"):
            cs.plan_provenance(bad, tool="t", registration_sha256=SHA_A, population_sha256=SHA_B,
                               plans=[{"genre": "fixture"}], refused=[], cross_checks={})
    assert not (cs.REPO / "tools" / "provenance.json").exists()


def check_an_excluded_folder_outside_data_is_refused() -> None:
    """Only a census folder under `data/` may leave the data scan: excluding `src/` or `data/` itself would
    hide draw-path files the record exists to name."""
    for bad in (cs.REPO / "src", cs.REPO / "data"):
        with pytest.raises(AssertionError, match="must be folders under"):
            cs.plan_draw_state(cs.REPO / TOPIC, exclude=(bad,))


def check_the_provenance_writer_writes_the_record_it_is_handed(tmp_path: Path) -> None:
    """Building the record (and refusing a dirty draw path) is `plan_provenance`'s; the writer only writes, so
    a caller can refuse before any artefact exists and write the provenance after every table."""
    record = _record()
    path = cs.write_plan_provenance(tmp_path / "topic", record)
    assert path == tmp_path / "topic" / "provenance.json"
    assert json.loads(path.read_text(encoding="utf-8")) == record
