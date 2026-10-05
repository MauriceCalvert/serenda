"""The imported library ACCUMULATES: what one import writes, the next must not destroy.

This is the one contract in the import path whose failure loses the operator's work silently, so
it is tested directly: a second import under a new name keeps the first's rows AND their stems (a
stem is what `--subject` pins, so it may not move), and a re-import of the same name replaces its
own rows and only its own.

The fixtures are real committed library rows rebuilt through `result_from_survivor` -- the same
row->result reconstruction the merge itself uses -- so no solver runs here.
"""
import yaml
from pathlib import Path

import pytest

from subject_generator.subject_dcp_frame import LIBRARY_ROOT, PRIZES_MANIFEST
from subject_generator.subject_dcp_import_write import (
    IMPORT_STEM_PREFIX, existing_rows, import_stem, write_import)
from subject_generator.subject_dcp_render import result_from_survivor

_FRAME_DIR: str = "4-4_1bar_bar_2v"
# Rendering is not what this tests, and it is the slow part: name the rows, write no demo.
_NO_DEMOS: int = 0
_TEMPO: int = 110


@pytest.fixture(name="committed")
def _committed() -> tuple[list, dict]:
    """A handful of committed rows as (results, the frame header they were swept under)."""
    path = LIBRARY_ROOT / _FRAME_DIR / PRIZES_MANIFEST
    if not path.is_file():
        pytest.skip(f"no committed frame at {path} to build fixtures from")
    manifest: dict = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    rows: list[dict] = ((manifest.get("prizes") or []) + (manifest.get("subjects") or []))[:4]
    frame: dict = dict(manifest["frame"])
    return [result_from_survivor(row=row, frame=frame) for row in rows], frame


def _stems_in(frame_dir) -> list[str]:
    manifest: dict = yaml.load(
        (frame_dir / PRIZES_MANIFEST).read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    return [str(row["stem"]) for row in manifest["subjects"]]


_SOURCE = Path(__file__).resolve().parents[1] / "data" / "counterpoint" / "imported" / (
    "_sources") / "scarborough4.mid"


def _write(tmp_path, results, frame, name: str) -> list[str]:
    """The source path is REQUIRED: a manifest that records only a name cannot say which
    file made a row, which is how the four `scarborough` frames became unreproducible."""
    return write_import(frame_dir=tmp_path, name=name, results=results, frame=frame,
                        pairs_collected=len(results), demos=_NO_DEMOS, tempo=_TEMPO,
                        source=name, source_path=_SOURCE)


def check_an_import_names_every_row_after_itself(tmp_path, committed) -> None:
    results, frame = committed
    stems = _write(tmp_path, results, frame, "alpha")
    assert stems == [import_stem(name="alpha", rank=i) for i in range(len(results))]
    assert _stems_in(tmp_path) == stems


def check_a_second_import_keeps_the_first_and_its_stems(tmp_path, committed) -> None:
    results, frame = committed
    first = _write(tmp_path, results, frame, "alpha")
    second = _write(tmp_path, results[:2], frame, "beta")
    listed = _stems_in(tmp_path)
    assert set(first) <= set(listed), "the first import's rows were lost"
    assert set(second) <= set(listed)
    assert len(listed) == len(results) + 2


def check_a_reimport_replaces_only_its_own_rows(tmp_path, committed) -> None:
    results, frame = committed
    _write(tmp_path, results, frame, "alpha")
    beta = _write(tmp_path, results[:2], frame, "beta")
    again = _write(tmp_path, results[:1], frame, "alpha")
    listed = _stems_in(tmp_path)
    assert [s for s in listed if s.startswith(f"{IMPORT_STEM_PREFIX}_alpha_")] == again
    assert set(beta) <= set(listed), "a re-import of alpha disturbed beta"
    assert len(listed) == 1 + len(beta)


def check_existing_rows_are_empty_before_any_import(tmp_path) -> None:
    kept, stems = existing_rows(frame_dir=tmp_path, name="alpha")
    assert (kept, stems) == ([], [])


def check_a_reimport_keeps_an_import_whose_name_extends_its_own(tmp_path, committed) -> None:
    """Must REJECT the old prefix drop: re-importing `alpha` deleted `alpha_p1`'s rows, whose stems start with
    `import_alpha_` too (2026-10-05)."""
    results, frame = committed
    extended = _write(tmp_path, results[:2], frame, "alpha_p1")
    _write(tmp_path, results[:1], frame, "alpha")
    _write(tmp_path, results[:1], frame, "alpha")
    assert set(extended) <= set(_stems_in(tmp_path)), "re-importing alpha deleted alpha_p1's rows"
