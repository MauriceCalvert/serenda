"""Tests for the call-graph renderer.

Falsifiable by construction: the fixture contains a `common` package and edges
into it, which the exclusion logic MUST drop. If exclusion regresses, the
overview/drill checks below fail.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from callgraph_model import DotModel, package, source_link   # noqa: E402
from overview import build_overview                 # noqa: E402
from drill import build_drill                       # noqa: E402

# a minimal pyan-style flat .dot: alpha.foo uses beta.bar AND common.util.
# backslashes are doubled so the fixture holds literal `\n` separators and
# windows paths, exactly as pyan emits them.
FIXTURE: str = (
    "digraph G {\n"
    '  graph [rankdir=TB, layout=dot];\n'
    '  "src__alpha__mod" [label="src.alpha.mod", tooltip="src.alpha.mod\\nD:\\proj\\src\\alpha\\mod.py"];\n'
    '  "src__alpha__mod__foo" [label="foo", tooltip="src.alpha.mod.foo\\nD:\\proj\\src\\alpha\\mod.py:10\\nfunction in src.alpha.mod"];\n'
    '  "src__alpha__mod__CONST" [label="CONST", tooltip="src.alpha.mod.CONST\\nD:\\proj\\src\\alpha\\mod.py:2\\nname in src.alpha.mod"];\n'
    '  "src__beta__b" [label="src.beta.b", tooltip="src.beta.b\\nD:\\proj\\src\\beta\\b.py"];\n'
    '  "src__beta__b__bar" [label="bar", tooltip="src.beta.b.bar\\nD:\\proj\\src\\beta\\b.py:5\\nfunction in src.beta.b"];\n'
    '  "src__common__c" [label="src.common.c", tooltip="src.common.c\\nD:\\proj\\src\\common\\c.py"];\n'
    '  "src__common__c__util" [label="util", tooltip="src.common.c.util\\nD:\\proj\\src\\common\\c.py:3\\nfunction in src.common.c"];\n'
    '  "src__alpha__mod" -> "src__alpha__mod__foo" [style="dashed", color="#888"];\n'
    '  "src__beta__b" -> "src__beta__b__bar" [style="dashed", color="#888"];\n'
    '  "src__common__c" -> "src__common__c__util" [style="dashed", color="#888"];\n'
    '  "src__alpha__mod" -> "src__alpha__mod__CONST" [style="dashed", color="#888"];\n'
    '  "src__alpha__mod__foo" -> "src__beta__b__bar" [style="solid", color="#000"];\n'
    '  "src__alpha__mod__foo" -> "src__common__c__util" [style="solid", color="#000"];\n'
    '  "src__alpha__mod__foo" -> "src__alpha__mod__CONST" [style="solid", color="#000"];\n'
    "}\n"
)

_COMMON: frozenset[str] = frozenset({"common"})


def _model() -> DotModel:
    return DotModel.parse(FIXTURE)


def check_package_helper() -> None:
    assert package("src__alpha__mod__foo") == "alpha"
    assert package("src__beta__b") == "beta"
    assert package("src") is None


def check_parse_recovers_nodes_and_edges() -> None:
    m = _model()
    assert m.labels["src__alpha__mod__foo"] == "foo"
    assert ("src__alpha__mod__foo", "src__beta__b__bar", "solid") in m.edges
    assert ("src__alpha__mod", "src__alpha__mod__foo", "dashed") in m.edges


def check_constants_are_filtered() -> None:
    m = _model()
    # CONST is a `name` node -> dropped, along with every edge touching it
    assert "src__alpha__mod__CONST" not in m.labels
    assert all("CONST" not in a and "CONST" not in b for a, b, _ in m.edges)


def check_source_link_has_file_and_line() -> None:
    m = _model()
    assert source_link(m, "src__alpha__mod__foo") == "vscode://file/D:/proj/src/alpha/mod.py:10"
    # a module node with no :line falls back to line 1
    assert source_link(m, "src__alpha__mod") == "vscode://file/D:/proj/src/alpha/mod.py:1"


def check_overview_excludes_common() -> None:
    dot, sizes = build_overview(_model(), root_pkg="alpha", exclude=_COMMON)
    assert "common" not in sizes
    assert "cmap_drill_common.html" not in dot
    assert '"alpha" -> "beta"' in dot          # the real cross-package call survives
    assert "common" not in dot                 # the excluded edge/node is gone entirely


def check_drill_boundary_and_exclusion() -> None:
    dot = build_drill(_model(), target="alpha", exclude=_COMMON)
    assert '"src__alpha__mod__foo"' in dot                       # member shown
    assert "vscode://file/D:/proj/src/alpha/mod.py:10" in dot    # member links to source
    assert '"pkg::beta"' in dot                                  # boundary stub for a real callee
    assert "pkg::common" not in dot                              # excluded callee dropped
    assert 'href="cmap_drill_beta.html"' in dot                 # stub drills to beta's page


def check_drill_rejects_unknown_package() -> None:
    with pytest.raises(AssertionError):
        build_drill(_model(), target="nope", exclude=_COMMON)
