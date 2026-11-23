"""Allocate a title-based directory for a Composer run."""

import re
import unicodedata
from pathlib import Path

_MAX_STEM = 64


def _stem(title: str) -> str:
    normalized = unicodedata.normalize("NFKC", title).lower()
    return re.sub(r"[\W_]+", "_", normalized).strip("_")[:_MAX_STEM].rstrip("_")


def reserve_run_folder(*, root: Path, title: str, genre: str) -> Path:
    """Reserve the next numbered path without overwriting another run."""
    assert isinstance(title, str), "Enter a text title."
    stem = _stem(title) or _stem(genre)
    assert stem, "Choose a title or a genre with a usable name."
    root.mkdir(parents=True, exist_ok=True)
    pattern = re.compile(rf"{re.escape(stem)}_([0-9]{{3,}})", re.IGNORECASE)
    index = max((int(match[1]) for path in root.iterdir()
                 if (match := pattern.fullmatch(path.name))), default=0) + 1
    while True:
        folder = root / f"{stem}_{index:03d}"
        try:  # lawcheck: L001 atomically reserve a name while other Composer instances may be writing
            folder.mkdir()
        except FileExistsError:
            index += 1
            continue
        return folder
