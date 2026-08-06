"""M008 checker: module <= 80 and function <= 30 logical statements (NEW files only).

SLOC = logical statements via tokenize, EXCLUDING blank/comment/docstring/import
lines. A NEWLINE token ends one logical statement; NL ends a blank/comment line and
is not counted. A statement is excluded when its first significant token is import/
from (import line) or a bare STRING (docstring). A decorator collapses into the
statement it adorns -- so a dataclass header (decorator + class) counts once (A007:
reuse gitdate for the not-retroactive gate). Pre-2026-06-29 files are exempt.

TEST CODE IS EXEMPT ENTIRELY (operator ruling 2026-08-06, laws.md M008). Size forces
cohesion in code that must be read and changed as a whole; a test module is a flat list
of independent fixtures, so cutting it at a statement count moves fixtures away from the
thing they test and buys nothing. `pathroot` decides the directory half so this law and
A010/L016 agree on where the boundaries are (A007). Only M008 steps back -- every other
law still governs test code.
"""
import ast
import io
import tokenize

import gitdate
import pathroot
from violation import Violation

_LAW = "M008"
_MODULE_CAP = 80
_FUNC_CAP = 30
_TEST_DIR = "tests"
_TEST_SUFFIX = "_test.py"
_SKIP = (tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT,
         tokenize.COMMENT, tokenize.ENCODING, tokenize.ENDMARKER)


def _statement_lines(*, source: str) -> set[int]:
    """Return the start line of each counted logical statement (excl import/docstring)."""
    out: set[int] = []
    pending_decorator = False
    head: tokenize.TokenInfo | None = None
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        if tok.type == tokenize.NEWLINE and head is not None:
            is_import = head.string in ("import", "from")
            is_doc = head.type == tokenize.STRING
            if not is_import and not is_doc and not pending_decorator:
                out.append(head.start[0])
            pending_decorator = head.string == "@"
            head = None
            continue
        if head is None and tok.type not in _SKIP:
            head = tok
    return set(out)


def _spans(*, source: str, lines: set[int]) -> list[Violation]:
    tree = ast.parse(source)
    out: list[Violation] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        body = {ln for ln in lines if node.lineno <= ln <= (node.end_lineno or node.lineno)}
        if len(body) > _FUNC_CAP:
            out.append(Violation(
                law=_LAW, path="", line=node.lineno,
                message=f"function '{node.name}' has {len(body)} statements (M008 cap {_FUNC_CAP})",
                scope=node.name, magnitude=len(body),
            ))
    return out


def _is_test(*, path: str) -> bool:
    """True for test code, which M008 does not govern at all.

    TWO clauses because the tree has test code in two places: everything under `tests/`,
    INCLUDING support modules like `tests/annotation_fixtures.py` that carry no `_test`
    in the name; and the suite's own in-place tests, `workflow/tools/lawcheck/
    lawcheck_test.py` and its siblings, which live beside the code they check. Either
    clause alone leaves half the tree's tests capped.
    """
    name: str = path.replace("\\", "/").rsplit("/", 1)[-1]
    return pathroot.first_segment(path=path) == _TEST_DIR or name.endswith(_TEST_SUFFIX)


def check(*, path: str, source: str) -> list[Violation]:
    """Return module/function size violations for a NEW file (exempt if grandfathered).

    `scope` and `magnitude` are carried so `baseline.introduced` can tell "this module grew
    past the cap it was already past" from "this module is the same size it has always
    been" -- the module's own scope is empty, a function's is its name.
    """
    if _is_test(path=path) or not gitdate.is_new(path=path):
        return []
    lines = _statement_lines(source=source)
    out = [Violation(law=v.law, path=path, line=v.line, message=v.message,
                     scope=v.scope, magnitude=v.magnitude)
           for v in _spans(source=source, lines=lines)]
    if len(lines) > _MODULE_CAP:
        out.append(Violation(
            law=_LAW, path=path, line=1,
            message=f"module has {len(lines)} statements (M008 cap {_MODULE_CAP})",
            magnitude=len(lines),
        ))
    return out
