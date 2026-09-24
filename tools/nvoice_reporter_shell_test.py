"""tools/nvoice_reporter_shell: the nvoice stage reporters' shared CLI shell -- the `genre:seeds` argument, the census
population narrowed to a trial, the P4-approved plans, and the staging order.

Falsifiers (E007): a malformed plan argument, a plan or an approved seed the census population does not build, and a
stage that leaves a stale provenance beside a table it did not write are each REFUSED or caught. The population is the
staged census's own (`census_nvoice_plans.DEFAULT_TOPIC`); the fixture genre is one it never builds.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import census_nvoice_plans as census  # noqa: E402
import nvoice_reporter_shell as shell  # noqa: E402
from nvoice_settings import PROVENANCE_FILE  # noqa: E402

GENRE = "fixture_genre"


def check_a_plan_argument_reads_as_genre_and_seeds() -> None:
    assert shell.plan_seeds(text="g:1,20") == ("g", (1, 20))
    for text in ("g", "g:", ":1", "g:1,x"):
        with pytest.raises(AssertionError, match="is not `genre:seed"):
            shell.plan_seeds(text=text)


def check_a_plan_or_an_approved_seed_outside_the_population_is_refused() -> None:
    with pytest.raises(AssertionError, match="are not plans of the census population"):
        shell.population(census_topic=census.DEFAULT_TOPIC, filters=[(GENRE, (1,))])
    with pytest.raises(AssertionError, match="are not plans of the census population"):
        shell.approved_plans(census_topic=census.DEFAULT_TOPIC, referent_genre=GENRE, referent=(1,), extra=[])
    with pytest.raises(AssertionError, match="are not plans of the census population"):
        shell.approved_plans(census_topic=census.DEFAULT_TOPIC, referent_genre=GENRE, referent=None,
                             extra=[(GENRE, (1,))])


def check_the_population_narrows_to_a_trial_and_is_whole_without_one() -> None:
    whole = shell.population(census_topic=census.DEFAULT_TOPIC, filters=[])
    genre, seed, _key = whole[0]
    assert shell.population(census_topic=census.DEFAULT_TOPIC, filters=[(genre, (seed,))]) == (whole[0],)
    assert shell.approved_plans(census_topic=census.DEFAULT_TOPIC, referent_genre=genre, referent=(seed,),
                                extra=[]) == {(genre, seed)}


def check_the_stage_writes_the_table_then_the_provenance(tmp_path: Path) -> None:
    (tmp_path / PROVENANCE_FILE).write_text(json.dumps({"stale": True}), encoding="utf-8")
    shell.stage(topic=tmp_path, name="table.yaml", artefact={"rows": [1, 2]}, record={"tool": "t"})
    assert yaml.safe_load((tmp_path / "table.yaml").read_text(encoding="utf-8")) == {"rows": [1, 2]}
    assert json.loads((tmp_path / PROVENANCE_FILE).read_text(encoding="utf-8")) == {"tool": "t"}


def check_a_stage_failing_at_the_table_leaves_no_provenance(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Must-reject: an earlier run's provenance never survives beside a table this run failed to write -- it is removed
    FIRST, so a part-written topic pins no HEAD."""
    def fail(*_args: object, **_kwargs: object) -> str:
        raise RuntimeError("the table could not be written")
    (tmp_path / PROVENANCE_FILE).write_text(json.dumps({"stale": True}), encoding="utf-8")
    monkeypatch.setattr(shell.yaml, "safe_dump", fail)
    with pytest.raises(RuntimeError, match="the table could not be written"):
        shell.stage(topic=tmp_path, name="table.yaml", artefact={"rows": [1, 2]}, record={"tool": "t"})
    assert not (tmp_path / PROVENANCE_FILE).exists()
