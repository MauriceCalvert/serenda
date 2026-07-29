"""A009 checker: layering is enforced by import direction.

Two independent rules.

RULE 1 -- layer edges inside the composition engine. The executor (entry/cadence/
episode renderers) and the checker must not import the planner. LAYER_MAP is the
single source of truth for which package belongs to which layer. The planner
importing anything, same-layer edges, and any edge touching infrastructure
(common/composition_model/exordium/theory) all pass.

RULE 2 -- upstream packages. `analysis` (the harness), `corpus` (corpus build and
gesture mining) and `vendor` (the vendored barok/BarokV4 library) are UPSTREAM: they
produce the data/ and docs/ that composition consumes, and must never be a dependency
of it. _UPSTREAM_IMPORTERS names, per upstream package, the only packages allowed to
import it. Until the import-root collapse this boundary needed no checker because the
directory layout enforced it by construction -- `gestures/` was simply never on the
engine's sys.path, which is what finding #0196 decided to keep true. That guarantee is
exactly what one shared import root dissolves, so the layout's promise is restated
here as a rule that can actually fail.

Package identity is read from a path PREFIX, never from "does this segment appear
anywhere in the path": `vendor/barok/diatonic/analysis/` is vendored third-party code,
not the analysis harness. _LEGACY_ALIASES carries the pre-collapse spellings, so this
checker is correct in both layouts and stays green on either side of the move.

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
_ROOT_DIR = "src"
# Per upstream package, the only packages that may import it. An upstream package may
# import one further up the chain (analysis reads the corpus; the corpus tools use the
# vendored datalayer), never one further down.
_UPSTREAM_IMPORTERS = {
    "analysis": ("analysis",),
    "corpus": ("corpus", "analysis"),
    "vendor": ("vendor", "corpus", "analysis"),
}
# Packages that DRIVE the system rather than being part of it: repo-root tools/ (the
# operator entry points -- compose, the auditions, the rulers) and tests/ (which must be
# able to exercise every package it covers, the harness included). Driving an upstream
# package is not composition depending on it, so these may import anything. Both were
# outside the old rule's reach, which keyed on the importing file's top-level directory;
# naming them is what keeps this re-key from newly forbidding what always worked.
_ENTRY_POINT_PACKAGES = ("tools", "tests")
# Pre-collapse spellings -> the package each becomes. Longest prefix wins, so the
# vendored tree is recognised before the corpus tree that contains it.
_LEGACY_ALIASES = {
    ("gestures", "source"): "vendor",
    ("gestures",): "corpus",
    ("source",): "vendor",
    ("pipeline",): "corpus",
}


def _segments(text: str) -> list[str]:
    """Split a path or dotted module on both separators into non-empty parts."""
    return [part for part in text.replace("\\", "/").replace(".", "/").split("/") if part]


def _layer_of(*, segments: list[str]) -> str | None:
    """First path/module segment that names a known layer, else None."""
    for part in segments:
        if part in LAYER_MAP:
            return LAYER_MAP[part]
    return None


def _package_of(*, segments: list[str]) -> str | None:
    """The package a path or dotted module belongs to, in either layout.

    Anchored at the front: a leading `src` root is stripped, then the longest legacy
    prefix wins, then the first remaining segment names the package.
    """
    segs = segments[1:] if segments[:1] == [_ROOT_DIR] else segments
    for prefix in sorted(_LEGACY_ALIASES, key=len, reverse=True):
        if tuple(segs[:len(prefix)]) == prefix:
            return _LEGACY_ALIASES[prefix]
    return segs[0] if segs else None


def _imported_names(node: ast.AST) -> list[str]:
    """Top-level module name(s) an Import/ImportFrom node brings in."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
        return [node.module]
    return []


def _layer_violation(*, path: str, line: int, name: str, importer: str | None) -> list[Violation]:
    """Rule 1: one violation if this import crosses a rejected layer edge."""
    target = _layer_of(segments=_segments(name))
    if (importer, target) not in _REJECTED:
        return []
    return [Violation(
        law=_LAW, path=path, line=line,
        message=f"{importer} imports {target} '{name}' (A009); "
                "dependencies point one way, fix the layering at source")]


def _upstream_violation(*, path: str, line: int, name: str, package: str | None) -> list[Violation]:
    """Rule 2: one violation if a downstream package imports an upstream one."""
    target = _package_of(segments=_segments(name))
    allowed = _UPSTREAM_IMPORTERS.get(target)
    if allowed is None or package in allowed or package in _ENTRY_POINT_PACKAGES:
        return []
    return [Violation(
        law=_LAW, path=path, line=line,
        message=f"{package} imports upstream {target} '{name}' (A009); "
                f"{target} produces data/ + docs/, invert the dependency")]


def check(*, path: str, source: str) -> list[Violation]:
    """One violation per import crossing a rejected layer edge or an upstream boundary."""
    segs = _segments(path)
    importer = _layer_of(segments=segs)
    package = _package_of(segments=segs)
    out: list[Violation] = []
    for node in ast.walk(ast.parse(source, filename=path)):
        for name in _imported_names(node):
            out.extend(_layer_violation(path=path, line=node.lineno, name=name, importer=importer))
            out.extend(_upstream_violation(path=path, line=node.lineno, name=name, package=package))
    return out
