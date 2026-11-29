"""No instrument in subject generation (counterpoint_solver_legal_set.md sec 20).

A subject pair is register-free, so the sweep that makes the library must not read an instrument: its solver's pitch
domain once came from a harpsichord's hands (`driver_scoring.keyboard_scoring`), and the 3-voice layering reached the
compose-side subject source, whose draw gates load instrument data. This walks the sweep's static import closure --
module-level AND function-scoped imports, so a lazy import cannot hide -- from `tools/dcp/dcp_subject_search.py` and
refuses any instrument module in it.

The shared domain vocabulary under `common/` is the one boundary not followed: every subsystem speaks those types
(a `ResolvedBrief` names its scoring), and a method-scoped import inside an instrument TYPE runs only for the
instrument that asks. A sweep module importing an instrument module directly, or through any module outside
`common/`, fails. Falsifiable: the walker is run on a synthetic tree that hides `driver_scoring` behind a
function-scoped import two modules deep, and must find it.
"""
import ast
from collections import deque
from pathlib import Path

from common.constants import _ROOT

_SWEEP_ENTRY: Path = _ROOT / "tools" / "dcp" / "dcp_subject_search.py"
_UNFOLLOWED_PACKAGE: str = "common"
# The modules that build or load an instrument: the scoring and capability drivers, the playability and consort
# (mix) packages, and the compose-side subject draw gates that read a consort's compass.
_INSTRUMENT_MODULES: frozenset[str] = frozenset({
    "driver_scoring", "driver_capability", "subject_source_admits", "subject_source_register_admits"})
_INSTRUMENT_PACKAGES: frozenset[str] = frozenset({"playability", "mix"})


def _imports(path: Path) -> list[str]:
    names: list[str] = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.append(node.module)
            names.extend(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def _resolve(name: str, roots: tuple[Path, ...]) -> Path | None:
    for root in roots:
        base: Path = root.joinpath(*name.split("."))
        if base.with_suffix(".py").is_file():
            return base.with_suffix(".py")
        if (base / "__init__.py").is_file():
            return base / "__init__.py"
    return None


def _instrument(name: str) -> str | None:
    """The instrument module or package *name* imports, or None."""
    root: str = name.split(".")[0]
    return root if root in _INSTRUMENT_MODULES or root in _INSTRUMENT_PACKAGES else None


def instrument_imports(entry: Path, roots: tuple[Path, ...]) -> list[str]:
    """Every `importer -> instrument module` edge in *entry*'s static import closure over *roots*, not descending
    into the shared `common` package."""
    seen: set[Path] = {entry}
    queue: deque[Path] = deque([entry])
    found: list[str] = []
    while queue:
        current: Path = queue.popleft()
        for name in _imports(current):
            instrument: str | None = _instrument(name)
            if instrument is not None:
                found.append(f"{current.name} -> {instrument}")
                continue
            if name.split(".")[0] == _UNFOLLOWED_PACKAGE:
                continue
            target: Path | None = _resolve(name, roots)
            if target is None or target in seen:
                continue
            seen.add(target)
            queue.append(target)
    return sorted(set(found))


def check_the_sweep_imports_no_instrument() -> None:
    edges: list[str] = instrument_imports(_SWEEP_ENTRY, roots=(_ROOT / "src", _ROOT))
    assert not edges, f"the subject sweep reaches instrument modules: {edges}"


def check_the_walker_finds_a_lazy_instrument_import_two_modules_deep(tmp_path: Path) -> None:
    (tmp_path / "entry.py").write_text("import sweep_unit\n", encoding="utf-8")
    (tmp_path / "sweep_unit.py").write_text("from bridge import ranges\n", encoding="utf-8")
    (tmp_path / "bridge.py").write_text(
        "def ranges():\n    from driver_scoring import keyboard_scoring\n    return keyboard_scoring\n",
        encoding="utf-8")
    assert instrument_imports(tmp_path / "entry.py", roots=(tmp_path,)) == ["bridge.py -> driver_scoring"]


def check_the_walker_finds_an_instrument_package_import(tmp_path: Path) -> None:
    (tmp_path / "entry.py").write_text("from playability.playability import natural_harmonics\n", encoding="utf-8")
    assert instrument_imports(tmp_path / "entry.py", roots=(tmp_path,)) == ["entry.py -> playability"]
