"""tools/nvoice_reporter_shell: the nvoice stage reporters' shared CLI shell -- the `genre:seeds` argument, the census
population narrowed to a trial, the P4-approved plans, the spun-path models and population, a census artefact's rows
with their digest (one digest on an LF and a CRLF checkout), the provenance record, and the staging order.

Falsifiers (E007): a malformed plan argument, a plan or an approved seed the census population does not build, a
trial of a census genre no spun-path Form plans (it would measure nothing, silently), a census artefact with no `rows`
list, a caller's provenance column or census digest that would overwrite a stamped one, and a stage that leaves a
stale provenance beside a table it did not write are each REFUSED or caught. The population is the staged census's own
(`census_nvoice_plans.DEFAULT_TOPIC`); the fixture genre is one it never builds. The provenance record's draw-path
state is stubbed: whether the tree is clean is the environment's, not the shell's.
"""
from __future__ import annotations

import hashlib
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


def check_the_spun_models_are_the_texture_forms_models_by_genre() -> None:
    models = shell.spun_models()
    assert models and all(model.requires_texture for model in models.values())
    genres = {genre for genre, _seed, _key in shell.population(census_topic=census.DEFAULT_TOPIC, filters=[])}
    assert set(models) & genres, "the composing reporters measure the census plans of these genres"


def check_the_spun_population_is_the_spun_genres_plans_and_refuses_any_other_genre() -> None:
    """Must-reject: a census plan of a genre no spun-path Form plans would be dropped, measuring nothing."""
    whole = shell.population(census_topic=census.DEFAULT_TOPIC, filters=[])
    models, keys = shell.spun_population(census_topic=census.DEFAULT_TOPIC, filters=[])
    assert models == shell.spun_models() and keys == tuple(key for key in whole if key[0] in models) and keys
    genre, seed, _key = keys[0]
    assert shell.spun_population(census_topic=census.DEFAULT_TOPIC, filters=[(genre, (seed,))])[1] == (keys[0],)
    other, other_seed, _key = next(key for key in whole if key[0] not in models)
    with pytest.raises(AssertionError, match="which no spun-path Form plans"):
        shell.spun_population(census_topic=census.DEFAULT_TOPIC, filters=[(other, (other_seed,))])


def check_an_artefacts_digest_is_the_same_on_an_lf_and_a_crlf_checkout(tmp_path: Path) -> None:
    """A staged pin must reproduce on every checkout: `* text=auto` checks text out native, so the LF and the CRLF
    copy of one content are ONE digest -- the digest of the LF bytes git stores. A content change still moves it,
    and a lone CR is content, never read as a line end."""
    lf, crlf, other, lone = (tmp_path / f"{name}.yaml" for name in ("lf", "crlf", "other", "lone"))
    lf.write_bytes(b"a: 1\nb: 2\n")
    crlf.write_bytes(b"a: 1\r\nb: 2\r\n")
    other.write_bytes(b"a: 1\nb: 3\n")
    lone.write_bytes(b"a: 1\rb: 2\r")
    assert shell.file_sha256(path=lf) == shell.file_sha256(path=crlf) == hashlib.sha256(b"a: 1\nb: 2\n").hexdigest()
    assert shell.file_sha256(path=other) != shell.file_sha256(path=lf) != shell.file_sha256(path=lone)


def check_a_census_artefacts_rows_come_with_the_digest_of_the_file_read(tmp_path: Path) -> None:
    (tmp_path / "table.yaml").write_text(yaml.safe_dump({"summary": {}, "rows": [{"kind": "k"}]}), encoding="utf-8")
    rows, sha = shell.staged_rows(census_topic=tmp_path, name="table.yaml")
    assert (rows, sha) == ([{"kind": "k"}], shell.file_sha256(path=tmp_path / "table.yaml"))
    for bad in ({"summary": {}}, {"rows": {"kind": "k"}}, {"rows": ["k"]}, ["k"]):
        (tmp_path / "bad.yaml").write_text(yaml.safe_dump(bad), encoding="utf-8")
        with pytest.raises(AssertionError, match="holds no `rows` list of mappings"):
            shell.staged_rows(census_topic=tmp_path, name="bad.yaml")


def check_the_provenance_record_stamps_the_run_and_the_callers_columns(monkeypatch: pytest.MonkeyPatch) -> None:
    """The draw-path state is the caller's environment, so it is stubbed; the record's shape is the shell's."""
    monkeypatch.setattr(shell, "plan_draw_state", lambda *, out_dir: {"head": "stub", "out_dir": str(out_dir)})
    whole = shell.population(census_topic=census.DEFAULT_TOPIC, filters=[])
    got = shell.provenance_record(tool="tools/t.py", topic=Path("topic"), census_topic=census.DEFAULT_TOPIC,
                                  keys=whole[:1], approved={whole[0][:2]}, census_shas={"registration_sha256": "r"},
                                  artefacts=["table.yaml"], extra={"folders": {}})
    assert (got["tool"], got["plans"], got["p4_approved"], got["folders"]) == (
        "tools/t.py", [list(whole[0])], [list(whole[0][:2])], {})
    assert got["census"]["registration_sha256"] == "r" and got["census"]["population_sha256"] == shell.file_sha256(
        path=census.DEFAULT_TOPIC / shell.POPULATION_FILE)
    assert got["code"] == {"head": "stub", "out_dir": "topic"} and got["artefacts"] == ["table.yaml", PROVENANCE_FILE]


def check_a_callers_column_that_would_overwrite_a_stamped_one_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(shell, "plan_draw_state", lambda *, out_dir: {})
    with pytest.raises(AssertionError, match=r"columns \['code'\] would overwrite"):
        shell.provenance_record(tool="t", topic=Path("topic"), census_topic=census.DEFAULT_TOPIC, keys=(),
                                approved=set(), census_shas={}, artefacts=[], extra={"code": "mine"})
    for stamped in ("topic", "population_sha256"):
        with pytest.raises(AssertionError, match=rf"census digests \['{stamped}'\] would overwrite"):
            shell.provenance_record(tool="t", topic=Path("topic"), census_topic=census.DEFAULT_TOPIC, keys=(),
                                    approved=set(), census_shas={stamped: "mine"}, artefacts=[], extra={})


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
