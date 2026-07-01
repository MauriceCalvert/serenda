"""Parse a pyan function-level Graphviz .dot into a queryable model.

pyan emits one node per module / class / function / name, a `defines` edge
(dashed) from a namespace to each member, and a `uses` edge (solid) from a caller
to a callee. Each node carries a tooltip of the form

    <qualified.name>\\n<windows\\path.py>[:<line>]\\n<kind> in <parent>

from which we recover the source location for deep-linking.
"""
import re
from dataclasses import dataclass

# a node definition line:  "id" [ ...attrs... ];   (anchored, so edge lines miss)
_NODE = re.compile(r'^\s*"([^"]+)"\s*\[(.*)\];\s*$', re.M)
_LABEL = re.compile(r'label="([^"]*)"')
_TOOLTIP = re.compile(r'tooltip="([^"]*)"')
# a uses/defines edge:  "a" -> "b" [style="solid|dashed" ...];
_EDGE = re.compile(r'^\s*"([^"]+)"\s*->\s*"([^"]+)"\s*\[style="(\w+)"', re.M)
# a windows path ending .py, with an optional :line, inside a tooltip
_SRCLOC = re.compile(r'([A-Za-z]:\\[^"]*?\.py)(?::(\d+))?')
# pyan tags each node in its tooltip: "<kind> in <parent>". Module-level
# constants/vars are kind "name" -- data, not behaviour, so a call graph drops
# them (they otherwise fan out into an unreadable wall of leaf nodes).
_IS_CONSTANT = re.compile(r'\\nname in ')

DEFINES: str = "dashed"
USES: str = "solid"


@dataclass(frozen=True)
class DotModel:
    labels: dict[str, str]                      # node id -> display label
    tooltips: dict[str, str]                     # node id -> raw tooltip
    edges: tuple[tuple[str, str, str], ...]      # (src, dst, style)

    @classmethod
    def parse(cls, text: str) -> "DotModel":
        """Parse a pyan .dot, dropping constant (`name`) nodes and their edges."""
        labels: dict[str, str] = {}
        tooltips: dict[str, str] = {}
        for nid, attrs in _NODE.findall(text):
            tip = _TOOLTIP.search(attrs)
            tooltip: str = tip.group(1) if tip else ""
            if _IS_CONSTANT.search(tooltip):
                continue
            lab = _LABEL.search(attrs)
            assert lab is not None, f"node {nid!r} has no label; not a pyan dot?"
            labels[nid] = lab.group(1)
            tooltips[nid] = tooltip
        edges = tuple((a, b, style) for a, b, style in _EDGE.findall(text)
                      if a in labels and b in labels)
        assert labels, "no nodes parsed; input is not a pyan .dot"
        return cls(labels=labels, tooltips=tooltips, edges=edges)


def package(node: str) -> str | None:
    """Top-level package of a node id (src__<pkg>__... -> <pkg>); None for `src`."""
    parts: list[str] = node.split("__")
    return parts[1] if parts and parts[0] == "src" and len(parts) > 1 else None


def source_link(model: DotModel, node: str) -> str | None:
    """`vscode://file/<path>:<line>` for a node, or None if it has no source loc."""
    m = _SRCLOC.search(model.tooltips.get(node, ""))
    if m is None:
        return None
    path: str = m.group(1).replace("\\", "/")
    line: str = m.group(2) or "1"
    return f"vscode://file/{path}:{line}"
