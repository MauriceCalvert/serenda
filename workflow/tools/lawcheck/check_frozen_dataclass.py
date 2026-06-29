"""L022 checker: every @dataclass must be frozen=True.

Exempt: a class marked with a `# L022-exempt` comment within the few lines above
its definition (the sanctioned escape for a local-only mutable scratch object such
as the solver's BuildState, whose mutability is required for CP-SAT determinism).
"""
import ast

from violation import Violation

_LAW = "L022"
_EXEMPT = "L022-exempt"
_LOOKBACK = 4


def _is_dataclass(dec: ast.expr) -> bool:
    name = dec.func if isinstance(dec, ast.Call) else dec
    if isinstance(name, ast.Name):
        return name.id == "dataclass"
    return isinstance(name, ast.Attribute) and name.attr == "dataclass"


def _is_frozen(dec: ast.expr) -> bool:
    if not isinstance(dec, ast.Call):
        return False
    return any(kw.arg == "frozen" and isinstance(kw.value, ast.Constant)
               and kw.value.value is True for kw in dec.keywords)


def _exempt_above(*, lines: list[str], line: int) -> bool:
    lo = max(0, line - _LOOKBACK)
    return any(_EXEMPT in text for text in lines[lo:line])


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per unfrozen, unexempt @dataclass."""
    tree = ast.parse(source, filename=path)
    lines = source.splitlines()
    out: list[Violation] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        decs = [d for d in node.decorator_list if _is_dataclass(d)]
        if not decs or any(_is_frozen(d) for d in decs):
            continue
        if _exempt_above(lines=lines, line=node.lineno):
            continue
        out.append(Violation(
            law=_LAW, path=path, line=node.lineno,
            message="@dataclass must be frozen=True (L022) or marked # L022-exempt",
        ))
    return out
