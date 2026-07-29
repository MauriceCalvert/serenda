"""M006 checker: source basenames created after 2026-06-29 must be unique project-wide.

This is a CROSS-FILE scan: a single file cannot know its basename collides, so the
real entry is check_paths(*, paths) -- it groups the NEW (post-cutoff) paths by
basename and flags every member of a colliding group. __init__.py is exempt (one per
package is expected); pre-cutoff duplicates are grandfathered (only NEW members are
considered, so a new file colliding with a grandfathered one is NOT flagged unless a
second NEW file shares the name). Reuses gitdate.is_new (A007) -- the git call is not
re-implemented here.

The per-file check(*, path, source) signature is retained for registry uniformity but
returns [] (duplicate detection is inherently cross-file); drivers must call check_paths.
"""
from collections import defaultdict
from pathlib import Path

import gitdate
from violation import Violation

_LAW = "M006"
_EXEMPT = "__init__.py"


def check(*, path: str, source: str) -> list[Violation]:
    """No-op per-file entry: M006 is cross-file. Use check_paths(paths=...)."""
    return []


def check_paths(*, paths: list[str]) -> list[Violation]:
    """Flag every NEW file whose basename collides with another NEW file's basename.

    Grouping happens BEFORE dating: a basename nothing else shares can never violate,
    whatever its age, so it needs no git call. That ordering is what makes a whole-tree
    sweep affordable -- gitdate shells out per path, and on this repo a name-first pass
    dates a few dozen files instead of a few thousand. The result is identical: a group
    is flagged only when two or more of its members are NEW.
    """
    all_by_name: dict[str, list[str]] = defaultdict(list)
    for raw in paths:
        name = Path(raw).name
        if name != _EXEMPT:
            all_by_name[name].append(raw)
    by_name: dict[str, list[str]] = {
        name: [raw for raw in group if gitdate.is_new(path=raw)]
        for name, group in all_by_name.items() if len(group) > 1
    }
    out: list[Violation] = []
    for name, group in by_name.items():
        if len(group) < 2:
            continue
        others = ", ".join(sorted(group))
        for raw in sorted(group):
            out.append(Violation(
                law=_LAW, path=raw, line=1,
                message=f"duplicate basename '{name}' among new files (M006): {others}; use a descriptive suffix",
            ))
    return out
