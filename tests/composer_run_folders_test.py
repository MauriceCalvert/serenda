"""Composer never overwrites another run with the same normalized title."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "composer"))

from composer_run_folders import reserve_run_folder


def check_numbered_run_folders_are_safe_and_distinct(tmp_path: Path) -> None:
    root = tmp_path / "composer"

    def reserve(title: str) -> Path:
        return reserve_run_folder(root=root, title=title, genre="capriccio")

    assert reserve("../Test Title: C Major").name == "test_title_c_major_001"
    assert reserve("TEST title C major").name == "test_title_c_major_002"
    assert reserve("...").name == "capriccio_001"
    (root / "capriccio_007").mkdir()

    with ThreadPoolExecutor(max_workers=4) as pool:
        folders = list(pool.map(reserve, ["Capriccio"] * 4))
    assert {folder.name for folder in folders} == {f"capriccio_{i:03d}" for i in range(8, 12)}
    assert all(folder.parent == root and folder.is_dir() for folder in folders)

