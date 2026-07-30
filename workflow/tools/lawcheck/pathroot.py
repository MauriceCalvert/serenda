"""Which top-level directory a repo-relative path belongs to.

Front-anchored on the FIRST segment, never "does this name appear anywhere": a script
under ``tools/vendorsrc/src/`` is not library code, and ``src/vendor/barok/.../tools/``
is not an entry point. Getting that wrong in either direction misfiles a whole subtree.

Shared by A010 (only ``src/`` is governed) and L016 (``tools/`` is not library code), so
the two agree on where the boundary between library and entry point actually is.
"""


def first_segment(*, path: str) -> str:
    """The leading path component, with both separators accepted. '' for an empty path."""
    segments: list[str] = [part for part in path.replace("\\", "/").split("/") if part]
    return segments[0] if segments else ""
