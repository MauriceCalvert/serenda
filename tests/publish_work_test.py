"""The multi-movement WORK publish (`publisher.publish_work`, runbook section 4): its refusals, each before anything
is rendered. Must-reject (E007): a staging folder missing one of the tool's files, a movement composed at a
humanisation other than the publish condition's (the work's `.human.mid` is joined from the movements' own), and a
taken explicit index. The render, the engraving and the bundle are exercised by publishing a work (the runbook)."""
from pathlib import Path
from types import SimpleNamespace

import pytest

from publisher import naming
from publisher.publish import PUBLISH_HUMANISATION, allocate_bundle
from publisher.publish_work import _STAGED, WorkMovement, publish_work

_WORK: str = "capriccio_work_Am_1001"


def _staged(folder: Path, suffixes: tuple[str, ...]) -> Path:
    folder.mkdir()
    for s in suffixes:
        (folder / f"{_WORK}{s}").write_text("x", encoding="utf-8")
    return folder


def _movement(humanisation: float) -> WorkMovement:
    brief = SimpleNamespace(humanisation_intensity=humanisation, genre="sinfonia")
    return WorkMovement(heading="Fugue", result=SimpleNamespace(brief=brief, scoring=object(), tempo=72,
                                                                 plan=object()))


def _publish(staging: Path, movement: WorkMovement, publish_dir: Path) -> Path:
    return publish_work(staging=staging, work_name=_WORK, movements=(movement,), title="Capriccio_and_Fugue",
                        home_key="Am", consort="harpsichord", consort_layout="four_hands", publish_dir=publish_dir)


def check_a_staging_folder_missing_a_file_is_refused(tmp_path: Path) -> None:
    staging = _staged(tmp_path / "s", tuple(s for s in _STAGED if s != ".brief"))
    with pytest.raises(AssertionError, match=r"staged no \['\.brief'\]"):
        _publish(staging, _movement(PUBLISH_HUMANISATION), tmp_path / "publish")
    assert not (tmp_path / "publish").exists()


def check_a_movement_humanised_otherwise_is_refused(tmp_path: Path) -> None:
    staging = _staged(tmp_path / "s", _STAGED)
    with pytest.raises(AssertionError, match="humanisation 0.3"):
        _publish(staging, _movement(0.3), tmp_path / "publish")
    assert not (tmp_path / "publish").exists()


def check_a_taken_index_is_refused_and_a_free_one_reserved(tmp_path: Path) -> None:
    def stem_at(idx: int) -> str:
        return naming.piece_stem(index=idx, genre="Capriccio_and_Fugue", home_key="Am", mode="minor",
                                 title="Capriccio_and_Fugue")
    (tmp_path / stem_at(15)).mkdir()
    with pytest.raises(AssertionError, match="index 15 is taken"):
        allocate_bundle(stem_at, tmp_path, index=15)
    idx, bundle = allocate_bundle(stem_at, tmp_path)
    assert idx == 16 and bundle.name == "016_Capriccio_and_Fugue_A_Minor" and bundle.is_dir()
