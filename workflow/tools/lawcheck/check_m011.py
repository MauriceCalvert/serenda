"""M011 checker: no ENGINE code names an instrument (laws.md M011, ruled 2026-09-28; nvoice_parts.md S9.3).

An instrument is data -- one file in `data/instruments/` -- reached only through the scoring and the formation;
code reasons over parts, bodies, actuators and compasses. The candidate set is mechanical: the stems of
`data/instruments/*.yaml`, and the actuator names of every KEYBOARD (an instrument declaring two or more
actuators: `right_hand`, `left_hand`). A string literal equal to one of them in a `src/` module is the violation,
and so is one naming an instrument's FILE: `<stem>.yaml`, alone or as the last component of a path (operator
2026-09-29: the exordium's `"harpsichord.yaml"` read had passed the equality test).

Scope: `src/` only (M011's text): a test builds a concrete instrument fixture by name, and a tool reads corpus
instruments, a different namespace. NOT retroactive: the known sites were listed, per module and literal, in
`data/lawcheck/m011_known_sites.yaml` and converted inside the builds that touched them; the list is EMPTY since
the parts core's K10 (nvoice_parts.md S10.6 item 128), and a test states its own fixture list (monkeypatching
`_KNOWN`) rather than reading the live file. An instrument PITCH literal (a range written as MIDI numbers) is not
machine-detectable -- a number is a number -- so that half is the swap test's (T1: nvoice_parts.md S10.6 item 162)
and a named review-gate (E007).
"""
import ast
from pathlib import Path, PurePosixPath

import pathroot
import yaml
from violation import Violation

_LAW = "M011"
# workflow/tools/lawcheck/check_m011.py -> parents[3] is the repo root (as check_m009 does).
_ROOT: Path = Path(__file__).resolve().parents[3]
_NAMES: dict[str, frozenset[str]] = {}
_KNOWN: dict[str, dict[str, frozenset[str]]] = {}


def _keyboard_hands(path: Path) -> set[str]:
    """The actuator names of *path*'s instrument when it is a keyboard (two or more actuators), else none."""
    actuators = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("actuators") or []
    return {str(a.get("name")) for a in actuators if isinstance(a, dict)} if len(actuators) >= 2 else set()


def _names() -> frozenset[str]:
    """The instrument stems and the keyboard actuator names: what engine code may not spell."""
    if "names" not in _NAMES:
        files = list((_ROOT / "data" / "instruments").glob("*.yaml"))
        _NAMES["stems"] = frozenset(p.stem for p in files)
        _NAMES["names"] = _NAMES["stems"].union(*(_keyboard_hands(p) for p in files))
    return _NAMES["names"]


def _names_an_instrument(value: str) -> bool:
    """*value* is an instrument stem, a keyboard actuator name, or an instrument's file (`<stem>.yaml`, alone or
    ending a path in either separator)."""
    if value in _names():
        return True
    file = PurePosixPath(value.replace(chr(92), "/"))
    return file.suffix == ".yaml" and file.stem in _NAMES["stems"]


def _known() -> dict[str, frozenset[str]]:
    """The known sites (module -> literals) the lint admits until the build converts them."""
    if "known" not in _KNOWN:
        path = _ROOT / "data" / "lawcheck" / "m011_known_sites.yaml"
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(doc, dict) and doc.get("schema_version") == 1 and isinstance(doc.get("sites"), dict), (
            f"{path}: expected schema_version: 1 and a `sites` mapping of module -> [literal, ...]")
        _KNOWN["known"] = {str(k): frozenset(str(x) for x in v) for k, v in doc["sites"].items()}
    return _KNOWN["known"]


def literals(*, source: str) -> list[tuple[int, str]]:
    """(line, literal) for every string constant in *source* that names an instrument, its file or a keyboard
    hand."""
    return [(node.lineno, node.value) for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and _names_an_instrument(node.value)]


def check(*, path: str, source: str) -> list[Violation]:
    """One violation per instrument-naming literal in a `src/` module that the known-sites list does not admit."""
    if pathroot.is_test(path=path) or pathroot.first_segment(path=path) != "src":
        return []
    module = "/".join(pathroot.relative_segments(path=path))
    admitted = _known().get(module, frozenset())
    return [Violation(
        law=_LAW, path=path, line=line, scope=value,
        message=(f"the string {value!r} names an instrument or a keyboard hand. Code reasons over parts, bodies, "
                 f"actuators and compasses; the instrument is data (data/instruments/, reached through the "
                 f"scoring and the formation). Read it from data instead (M011)."))
        for line, value in literals(source=source) if value not in admitted]
