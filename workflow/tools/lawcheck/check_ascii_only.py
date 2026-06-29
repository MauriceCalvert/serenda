"""L019 checker: ASCII-only source. Any code point above 0x7F (in code, comments,
docstrings, or string literals) is a violation. The source is read as UTF-8 so the
offending characters can be reported; here we flag any that decoded above ASCII.
"""
from violation import Violation

_LAW = "L019"
_MAX_ASCII = 0x7F


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per line containing a non-ASCII character."""
    out: list[Violation] = []
    for lineno, line in enumerate(source.splitlines(), start=1):
        bad = sorted({ch for ch in line if ord(ch) > _MAX_ASCII})
        if bad:
            out.append(Violation(
                law=_LAW, path=path, line=lineno,
                message=f"non-ASCII {bad!r} (L019); use ASCII equivalents",
            ))
    return out
