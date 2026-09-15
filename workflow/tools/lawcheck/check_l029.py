"""L029 checker: no hardcoded musical-decision parameters -- draw or justify.

Operator ruling 2026-08-15: "5 times every day we discover a bug because there's a constant
hidden away somewhere instead of drawing." A value that encodes a musical DECISION -- one the
planner should draw per piece from the corpus (planner_authority R2/R4) -- may not be a literal
in code. The recurring shape was `ModelKnobs(subject_length_bars=1, stretto="none", ...)`:
`subject_length_bars=1` pinned every device-schedule cell to a 1-bar figure so the subject
generator could never produce a subject.

E007 split: the falsifiable half is enforced here (a LITERAL on a governed field is rejected);
whether a field is truly a musical decision, and whether a justification holds, are named
review-gates no checker can judge.

Governed fields are the registry `data/lawcheck/musical_fields.yaml` (data, not a constant in
this file -- the same "registry is reviewable" convention L028 uses for its unit registry). A
value is a hardcoded LITERAL when its expression contains a numeric/string constant or a
constant collection AND no draw -- a Call (a seeded draw, a constructor) or a Subscript (a
mined-data lookup) makes it drawn and beyond this checker. A justified site declares itself with
`# lawcheck: L029 <reason>` on any line of the offending expression (the L028 convention), the
sanctioned case being an authored constant with no corpus behind it (the retired CONTINUO_SHARE
was the model), whose
reason names why no draw exists.

The honest limit: this catches a literal on a NAMED governed field. A constant disguised in an
unnamed local, or behind a constructor call, is beyond it and stays a review-gate -- it closes
the common case, not every hiding place.

Test code is exempt (`pathroot.is_test`, the boundary L028/M008 share): a test routinely
constructs an expected value as a literal on a field name.
"""
import ast
from pathlib import Path

import pathroot
import yaml
from violation import Violation

_LAW = "L029"
_MARKER = "# lawcheck: L029"
_REGISTRY_PATH: Path = (
    Path(__file__).resolve().parents[3] / "data" / "lawcheck" / "musical_fields.yaml"
)


def _governed_fields() -> frozenset[str]:
    """The musical-decision field names from the registry. A malformed registry is an
    unrecoverable input error and propagates (L001/D015: no try, assert instead)."""
    raw = yaml.safe_load(_REGISTRY_PATH.read_text(encoding="utf-8"))
    assert isinstance(raw, dict) and isinstance(raw.get("fields"), list), (
        f"{_REGISTRY_PATH} must be a mapping with a 'fields' list")
    fields = raw["fields"]
    assert all(isinstance(f, str) and f for f in fields), (
        f"{_REGISTRY_PATH}: every field must be a non-empty string, got {fields!r}")
    return frozenset(fields)


def _is_hardcoded_literal(value: ast.AST) -> bool:
    """True when *value* is a hardcoded literal: its expression carries a numeric/string
    constant or a constant collection and NO draw. A Call (a seeded draw or a constructor) or a
    Subscript (a mined-data lookup) means the value is drawn -- not this checker's business."""
    has_literal = False
    for sub in ast.walk(value):
        if isinstance(sub, (ast.Call, ast.Subscript)):
            return False
        if isinstance(sub, (ast.List, ast.Tuple, ast.Set, ast.Dict)):
            has_literal = True
        elif isinstance(sub, ast.Constant) and isinstance(sub.value, (int, float, str)) \
                and not isinstance(sub.value, bool):
            has_literal = True
    return has_literal


def _justified(*, lines: list[str], value: ast.AST) -> bool:
    """True if `# lawcheck: L029 <reason>` with a non-empty reason sits on any line the value
    spans (L028's multi-line convention)."""
    lo: int = value.lineno
    hi: int = getattr(value, "end_lineno", lo) or lo
    for n in range(lo, hi + 1):
        if not 0 < n <= len(lines):
            continue
        _, marker, reason = lines[n - 1].partition(_MARKER)
        if marker and reason.strip():
            return True
    return False


def _governed_name(target: ast.AST, fields: frozenset[str]) -> "str | None":
    """The governed field a target assigns to (`x` or `self.x`), or None."""
    if isinstance(target, ast.Name) and target.id in fields:
        return target.id
    if isinstance(target, ast.Attribute) and target.attr in fields:
        return target.attr
    return None


def check(*, path: str, source: str) -> list[Violation]:
    """One violation per hardcoded literal assigned to a governed musical-decision field."""
    if pathroot.is_test(path=path):
        return []
    fields = _governed_fields()
    tree = ast.parse(source, filename=path)
    lines: list[str] = source.splitlines()
    out: list[Violation] = []
    for node in ast.walk(tree):
        field: "str | None" = None
        value: "ast.AST | None" = None
        if isinstance(node, ast.keyword) and node.arg in fields:
            field, value = node.arg, node.value
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                field = _governed_name(target, fields)
                if field is not None:
                    value = node.value
                    break
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            field = _governed_name(node.target, fields)
            value = node.value if field is not None else None
        if field is None or value is None:
            continue
        if not _is_hardcoded_literal(value):
            continue
        if _justified(lines=lines, value=value):
            continue
        out.append(Violation(
            law=_LAW, path=path, line=value.lineno, scope=field,
            message=(
                f"hardcoded musical parameter {field!r} (L029): a musical decision must be "
                f"DRAWN per piece from the corpus, not a literal. Draw it (a seeded planner "
                f"draw or a mined lookup), or justify an authored constant with "
                f"'# lawcheck: L029 <reason>' naming why no draw exists"
            ),
        ))
    return out
