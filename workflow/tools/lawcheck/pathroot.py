"""Which top-level directory a path belongs to, whatever form the path arrives in.

Front-anchored on the FIRST segment, never "does this name appear anywhere": a script
under ``tools/vendorsrc/src/`` is not library code, and ``src/vendor/barok/.../tools/``
is not an entry point. Getting that wrong in either direction misfiles a whole subtree.

Shared by A010 (only ``src/`` is governed), L016 (``tools/`` is not library code) and
M008 (``tests/`` is exempt), so the three agree on where the boundaries actually are.

AN ABSOLUTE PATH IS RELATIVISED FIRST, and that is the whole point of this module having
a body. It used to take the first segment verbatim, so an absolute path answered with its
DRIVE -- ``D:`` -- and every caller then got the wrong answer, in whichever direction its
own comparison happened to point. Measured 2026-08-06 over the 1,435 governed files
(vendored excluded, as ``lawcheck_run`` excludes them), the same tree linted twice:

    L016   126 by absolute path, 46 by repo-relative      -- 80 false positives
    A010     0 either way

L016 asks ``== "tools"``, so a drive letter made every entry-point script look like
library code and its prints illegal. A010 asks ``!= "src"``, so a drive letter exempted
the whole tree -- the law was silently switched off rather than made noisy. That it hid
nothing on the day is luck and not design: the only seven ``__main__`` guards under
``src/`` are in vendored code the run already filters, and the next non-vendored one
would have gone unreported. **A checker whose verdict depends on how its caller spelled
the path is not a checker**, and the two failure directions are why this is fixed at the
shared helper rather than at either call site.

The pre-commit hook passes ``git diff --cached --name-only`` output, which is
repo-relative, which is the only reason this was survivable at all.

A path outside the repo root is left alone: we cannot know another tree's layout, and
guessing one would be the "fixing" this project forbids.
"""
from pathlib import Path

# parents[3], NOT [2]: this module lives at workflow/tools/lawcheck/pathroot.py, three
# directories below the root. Recount the depth if this file ever moves -- copying the
# exponent from a sibling is how that idiom goes wrong.
_ROOT: Path = Path(__file__).resolve().parents[3]


def relative_segments(*, path: str) -> list[str]:
    """*path*'s components, repo-relative, both separators accepted, [] if empty.

    Absolute and repo-relative spellings of the same file answer identically; an
    absolute path outside the repo keeps its own components.
    """
    slashed: str = path.replace("\\", "/")
    candidate: Path = Path(slashed)
    inside: bool = candidate.is_absolute() and candidate.is_relative_to(_ROOT)
    # Only the relativised branch round-trips through Path. The other keeps the ORIGINAL
    # string, because Path("") is Path("."), and as_posix() would turn the empty path into
    # a "." segment -- a quiet change of answer for a caller that passed nothing.
    text: str = candidate.relative_to(_ROOT).as_posix() if inside else slashed
    return [part for part in text.split("/") if part]


def first_segment(*, path: str) -> str:
    """The leading REPO-RELATIVE path component, or '' for an empty path."""
    segments: list[str] = relative_segments(path=path)
    return segments[0] if segments else ""


# The two places test code lives in this tree, named once for every law that exempts it.
_TEST_DIR = "tests"
_TEST_SUFFIX = "_test.py"


def is_test(*, path: str) -> bool:
    """True for test code, exempt from the laws that do not govern it (M008; L028; L001).

    TWO clauses because the tree has test code in two places: everything under `tests/`,
    INCLUDING support modules like `tests/annotation_fixtures.py` that carry no `_test`
    in the name; and the suite's own in-place tests, `workflow/tools/lawcheck/
    lawcheck_test.py` and its siblings, which live beside the code they check. Either
    clause alone leaves half the tree's tests governed.
    """
    name: str = path.replace("\\", "/").rsplit("/", 1)[-1]
    return first_segment(path=path) == _TEST_DIR or name.endswith(_TEST_SUFFIX)
