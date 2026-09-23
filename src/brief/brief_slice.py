"""Validate a genre key that names a corpus SLICE (a single folder under `data/`).

M010 keeps slice membership in data, so several genre keys carry a slice name that is then used
as a PATH COMPONENT (`subject_length_source`, `device_grammar`, `cadence_vocabulary`, and the
register/model slices as they move here). A path component must refuse `/`, `\\`, `.` and `..` EXPLICITLY -- testing
`os.sep` alone is not enough, because on Windows `os.sep` is the backslash only and a
forward-slashed `../` traversal would escape (CLAUDE.md, Coding).

One home for the rule, so a new slice-valued key cannot re-invent a weaker version of it.
"""
from __future__ import annotations

_REFUSED_COMPONENTS: frozenset[str] = frozenset({".", ".."})


def slice_name(
    *, merged: dict, key: str, default: str = "",
    names: str = "ONE folder under data/ (a corpus slice)",
) -> str:
    """The slice named by genre key *key*, refused unless it is one safe path component. *names* says
    what the component names, for the refusal (a slice folder by default; a key naming a FILE says so)."""
    raw: object = merged.get(key, default)
    name: str = str(raw)
    if not name:
        return ""
    assert "/" not in name and "\\" not in name and name not in _REFUSED_COMPONENTS, (
        f"genre key `{key}: {raw!r}` must name {names}, not a "
        f"path: `/`, `\\`, `.` and `..` are refused")
    return name
