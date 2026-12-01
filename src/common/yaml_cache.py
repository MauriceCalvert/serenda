"""A YAML file read ONCE per process (by its path, size and modification time) and handed back as a fresh copy: the
mined tables a compose re-reads for every subject it plans (a capriccio_work profile: 342 loads, 22 s of 170 --
plan_execute.md S7.3.1). The copy keeps every caller free to mutate what it reads, exactly as a fresh parse did."""
from __future__ import annotations

import copy
from functools import lru_cache
from pathlib import Path

import yaml

_FILES: int = 256               # distinct files cached at once


def read_yaml(path: Path, loader: type = yaml.SafeLoader, *, copy_result: bool = True) -> object:
    """Return a fresh copy by default. A read-only caller may borrow the cached parse."""
    stat = path.stat()
    parsed = _parsed(str(path), stat.st_size, stat.st_mtime_ns, loader)
    return copy.deepcopy(parsed) if copy_result else parsed


@lru_cache(maxsize=_FILES)
def _parsed(path: str, _size: int, _mtime: int, loader: type) -> object:
    """The parse, keyed by the file's identity on disk."""
    return yaml.load(Path(path).read_text(encoding="utf-8"), Loader=loader)  # noqa: S506 -- loader is a safe loader
