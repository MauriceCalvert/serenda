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

Identity -- package AND layer -- is read from a PREFIX, never from "does this segment
appear anywhere": `vendor/barok/diatonic/analysis/` is vendored third-party code, not the
analysis harness, and by the same argument `publisher.planner.x` is the publisher's own
planner module, not serenda's planner LAYER. Both `_package_of` and `_layer_of` anchor at
the front, and `_layer_of` goes THROUGH `_package_of` so there is one rule rather than
two. The pre-collapse aliases (gestures -> corpus, source -> vendor, ...) were carried
while the move was in flight and dropped once it landed.

A prefix rule needs the path to START where it thinks it does, so the path goes through
`pathroot.relative_segments` first -- the same helper A010, L016 and M008 read, so all
four agree on where the boundaries are (A007). Only the PATH is relativised; imported
module names keep `_segments`, which also splits dotted names.

Two things measured 2026-08-06 when `_layer_of` was front-anchored, recorded because the
commit that preceded it claimed something FALSE and a commit message cannot be corrected
in place. (1) There is no "checkout under a directory named theory/planner" hazard: the
relativisation above strips the repo root, so an ancestor directory never reaches either
function. (2) Front-anchoring `_layer_of` changed NO verdict on this tree -- A009 totalled
0 both ways, and the only three files whose layer label moved (`tools/exordium/*.py`,
infra -> None) are not rejected importers under either label. It was a
principle-consistency fix and a trap removed, not a live defect repaired.

A malformed source raises SyntaxError from ast.parse; that unrecoverable input
error propagates (L001/D015), no try-catch here.
"""
import ast

import pathroot
from violation import Violation

_LAW = "A009"
LAYER_MAP = {
    "planner": "planner",
    "checker": "checker",
    "entry": "executor",
    "cadence": "executor",
    "episode": "executor",
    "realizer": "executor",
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


def _segments(text: str) -> list[str]:
    """Split a path or dotted module on both separators into non-empty parts."""
    return [part for part in text.replace("\\", "/").replace(".", "/").split("/") if part]


def _layer_of(*, segments: list[str]) -> str | None:
    """The layer of the package *segments* names, or None when it names no layer.

    Front-anchored THROUGH `_package_of`, so layers and packages share ONE anchoring
    rule. It used to scan every segment for a LAYER_MAP name, which is the "does this
    appear anywhere" read the module docstring disavows for packages -- and the argument
    is the same for layers: `publisher.planner.x` is the publisher's own planner module,
    not serenda's planner LAYER, and `vendor.barok.theory.x` is third-party code, not
    infra.
    """
    return LAYER_MAP.get(_package_of(segments=segments))


def _package_of(*, segments: list[str]) -> str | None:
    """The package a path or dotted module belongs to.

    Anchored at the front: a leading `src` root is stripped, then the first remaining
    segment names the package. Front-anchored, never "does this segment appear
    anywhere" -- vendor/barok/diatonic/analysis/ is third-party code, not the harness.
    """
    segs = segments[1:] if segments[:1] == [_ROOT_DIR] else segments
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
    # The PATH is relativised (pathroot), the imported MODULE NAMES are not: `_package_of`
    # anchors on a leading `src`, and an absolute path never has one -- so every file's
    # package resolved to its drive letter, matching no _UPSTREAM_IMPORTERS entry, and
    # every import of analysis/corpus/vendor became a violation. Measured 2026-08-06:
    # 787 by absolute path against 0 by repo-relative, on the same tree.
    segs = pathroot.relative_segments(path=path)
    importer = _layer_of(segments=segs)
    package = _package_of(segments=segs)
    out: list[Violation] = []
    for node in ast.walk(ast.parse(source, filename=path)):
        for name in _imported_names(node):
            out.extend(_layer_violation(path=path, line=node.lineno, name=name, importer=importer))
            out.extend(_upstream_violation(path=path, line=node.lineno, name=name, package=package))
    return out
