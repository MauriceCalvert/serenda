"""Publish a complete, previously composed assembly from the Composer or CLI."""

from collections.abc import Callable
from pathlib import Path
import tempfile

import yaml

from assembly.suite_composer import SuiteResult, compose_suite
from assembly.work_join import join_work
from brief.vector_resolver import resolve_vectors
from checker.audition_gate import assert_audition_clean
from compose_work_audio import MOVEMENT_PAUSE_SECONDS
from driver_scoring import GENRES_DIR
from publisher._paths import PUBLISH_DIR
from publisher.publish_work import WorkMovement, publish_work
from publisher.render_progress import RenderStage


def _check_surface(suite: SuiteResult, folder: Path) -> None:
    for movement in suite.movements:
        result = movement.result
        heading = movement.occasion.replace("_", " ").title()
        assert_audition_clean(faults=result.faults, context=f"Movement {movement.index}: {heading}")
        assert result.note_path is not None, f"Movement {movement.index} has no score."
        original = folder / result.note_path.parent.name / result.note_path.name
        assert original.is_file() and original.read_bytes() == result.note_path.read_bytes(), (
            f"Movement {movement.index} differs from the audition. Compose the work again before publishing.")


def publish_assembly_folder(folder: Path, *, humanise: str, video: bool,
                            on_stage: Callable[[RenderStage], None] | None,
                            publish_dir: Path = PUBLISH_DIR, published_index: int | None = None) -> Path:
    briefs = sorted(folder.glob("*.brief"))
    assert len(briefs) == 1, "The assembly needs exactly one work brief."
    brief = yaml.safe_load(briefs[0].read_text(encoding="utf-8"))
    source = folder / "input.yaml"
    inputs = yaml.safe_load(source.read_text(encoding="utf-8")) if source.exists() else brief
    vectors = resolve_vectors(brief={"genre": brief["genre"]}, genres_dir=GENRES_DIR)
    assert vectors.form == "assembly" and brief.get("consort"), "Choose a work with a shared consort."
    if on_stage is not None:
        on_stage("composing")
    with tempfile.TemporaryDirectory() as temp:
        staging = Path(temp) / "work"
        staging.mkdir()
        suite = compose_suite(occasion=vectors.occasion, home_key=brief["home_key"], seed=brief["seed"],
                              output_dir=Path(temp) / "movements", humanise_profile=humanise,
                              ornamentation=inputs.get("ornamentation"))
        if published_index is None:
            _check_surface(suite, folder)
        else:
            for movement in suite.movements:
                assert_audition_clean(faults=movement.result.faults, context=f"Movement {movement.index}")
        work = staging / briefs[0].stem
        join_work([m.result for m in suite.movements], work=work, gap_seconds=MOVEMENT_PAUSE_SECONDS)
        title = inputs.get("title") or vectors.occasion.replace("_", " ").title()
        work.with_suffix(".brief").write_text(yaml.safe_dump({**brief, "title": title,
                                   "ornamentation": inputs.get("ornamentation")}), encoding="utf-8")
        return publish_work(staging=staging, work_name=work.name, title=title, home_key=suite.home_key,
                            consort=brief["consort"], consort_layout=brief.get("consort_layout"),
                            movements=tuple(WorkMovement(m.occasion.replace("_", " ").title(), m.result)
                                            for m in suite.movements),
                            publish_dir=publish_dir, index=published_index, video=video, gap_seconds=MOVEMENT_PAUSE_SECONDS, on_stage=on_stage)
