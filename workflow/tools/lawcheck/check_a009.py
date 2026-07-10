"""A009 checker: layering is enforced by import direction.

Dependencies point one way. The executor (entry/cadence/episode renderers) and
the checker must not import the planner. LAYER_MAP is the single source of truth
for which top-level directory belongs to which layer; it is exported so the
A005-RNG checker can reuse it (A007). REJECTED edges: only executor->planner and
checker->planner. The planner importing anything, same-layer edges, and any edge
touching infrastructure (common/composition_model/exordium, exempt) all pass.

A malformed source raises SyntaxError from ast.parse; that unrecoverable input
error propagates (L001/D015), no try-catch here.
"""
import ast

from violation import Violation

_LAW = "A009"
LAYER_MAP = {
    "planner": "planner",
    "checker": "checker",
    "entry": "executor",
    "cadence": "executor",
    "episode": "executor",
    "common": "infra",
    "composition_model": "infra",
    "exordium": "infra",
    "theory": "infra",
}
_REJECTED = {("executor", "planner"), ("checker", "planner")}
# The analysis harness is upstream: it produces data/ + docs/ and must never be a
# dependency of composition, so nothing under src/ or gestures/ may import it.
_UPSTREAM = "analysis"
_UPSTREAM_DIRS = ("src", "gestures")


def _segments(text: str) -> list[str]:
    """Split a path or dotted module on both separators into non-empty parts."""
    return [part for part in text.replace("\\", "/").replace(".", "/").split("/") if part]


def _layer_of(*, segments: list[str]) -> str | None:
    """First path/module segment that names a known layer, else None."""
    for part in segments:
        if part in LAYER_MAP:
            return LAYER_MAP[part]
    return None


def _imported_names(node: ast.AST) -> list[str]:
    """Top-level module name(s) an Import/ImportFrom node brings in."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
        return [node.module]
    return []


def check(*, path: str, source: str) -> list[Violation]:
    """One violation per import crossing a rejected layer edge, plus any import of
    upstream `analysis` from a file under src/ or gestures/."""
    segs = _segments(path)
    importer = _layer_of(segments=segs)
    from_upstream_dir = bool(segs) and segs[0] in _UPSTREAM_DIRS
    tree = ast.parse(source, filename=path)
    out: list[Violation] = []
    for node in ast.walk(tree):
        for name in _imported_names(node):
            target = _layer_of(segments=_segments(name))
            if importer in ("executor", "checker") and (importer, target) in _REJECTED:
                out.append(Violation(
                    law=_LAW, path=path, line=node.lineno,
                    message=f"{importer} imports {target} '{name}' (A009); "
                            "dependencies point one way, fix the layering at source"))
            if from_upstream_dir and _segments(name)[:1] == [_UPSTREAM]:
                out.append(Violation(
                    law=_LAW, path=path, line=node.lineno,
                    message=f"{segs[0]} imports upstream analysis '{name}' (A009); "
                            "analysis produces data/ + docs/, invert the dependency"))
    return out
