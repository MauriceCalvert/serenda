"""Build Graphviz .dot sources from a parsed pyan model.

Two views:
  * overview  -- one node per top-level package, uses-edges aggregated to
                 package->package, laid out force-directed (neato).
  * drill     -- one package expanded to its functions/classes, every
                 cross-package call collapsed to a clickable boundary stub,
                 laid out hierarchically (dot).
Excluded packages (e.g. `common`) never appear as node, stub, or edge endpoint.
"""
from model import DotModel, DEFINES, USES, package, source_link
from theme import (
    BG, NODE_FG, PALETTE, PKG_FILL, ROOT_FILL, ROOT_FG,
    MEMBER_FILL, MEMBER_BORDER, STUB_FILL, STUB_BORDER,
    EDGE_INTERNAL, EDGE_OUT, EDGE_IN, colour_for,
)

# edge thickness = base + per-call * min(calls, cap)
_PEN_BASE: float = 1.0
_PEN_PER_CALL: float = 0.12
_PEN_CAP: int = 60
_STUB_PEN_PER_CALL: float = 0.2
_STUB_PEN_CAP: int = 20
# overview node font scales with package code volume
_FS_MIN: int = 16
_FS_SPAN: int = 30


def _packages(model: DotModel, exclude: frozenset[str]) -> dict[str, int]:
    """Package -> member-node count, excluding the excluded set."""
    sizes: dict[str, int] = {}
    for node in model.labels:
        p: str | None = package(node)
        if p is not None and p not in exclude:
            sizes[p] = sizes.get(p, 0) + 1
    return sizes


def build_overview(model: DotModel, root_pkg: str, exclude: frozenset[str]) -> tuple[str, dict[str, int]]:
    sizes: dict[str, int] = _packages(model, exclude)
    assert root_pkg in sizes, f"root package {root_pkg!r} not among {sorted(sizes)}"
    packages: list[str] = sorted(sizes)
    colour: dict[str, str] = {p: colour_for(i) for i, p in enumerate(packages)}

    weights: dict[tuple[str, str], int] = {}
    for a, b, style in model.edges:
        if style != USES:
            continue
        pa, pb = package(a), package(b)
        if pa is None or pb is None or pa == pb or pa in exclude or pb in exclude:
            continue
        weights[(pa, pb)] = weights.get((pa, pb), 0) + 1

    out: list[str] = [
        "digraph packages {",
        f'    graph [layout=neato, overlap=scale, splines=true, sep="+18", K=1.4, bgcolor="{BG}"];',
        f'    node [style="filled,rounded", shape=box, fillcolor="{PKG_FILL}", '
        f'fontcolor="{NODE_FG}", fontname="Helvetica-Bold", penwidth=3];',
        "    edge [arrowsize=1.0];",
    ]
    biggest: int = max(sizes.values())
    for p in packages:
        fs: int = _FS_MIN + int(_FS_SPAN * (sizes[p] / biggest) ** 0.5)
        href: str = f"cmap_drill_{p}.html"
        if p == root_pkg:
            out.append(f'    "{p}" [label="{p}\\n({sizes[p]})", color="{ROOT_FILL}", '
                       f'fillcolor="{ROOT_FILL}", fontcolor="{ROOT_FG}", fontsize={fs}, penwidth=5, href="{href}"];')
        else:
            out.append(f'    "{p}" [label="{p}\\n({sizes[p]})", color="{colour[p]}", fontsize={fs}, href="{href}"];')
    for (a, b), w in sorted(weights.items()):
        pen: float = _PEN_BASE + min(w, _PEN_CAP) * _PEN_PER_CALL
        out.append(f'    "{a}" -> "{b}" [penwidth={pen:.2f}, color="{colour[a]}cc"];')
    out.append("}")
    return "\n".join(out) + "\n", sizes


def build_drill(model: DotModel, target: str, exclude: frozenset[str]) -> str:
    def inside(node: str) -> bool:
        return package(node) == target

    def short(node: str) -> str:
        return model.labels.get(node, node).removeprefix(f"src.{target}.")

    members: list[str] = sorted(n for n in model.labels if inside(n))
    assert members, f"package {target!r} has no nodes; check the name"

    internal: set[tuple[str, str]] = set()
    out_stub: dict[tuple[str, str], int] = {}
    in_stub: dict[tuple[str, str], int] = {}
    for a, b, style in model.edges:
        if style == DEFINES:
            continue
        if inside(a) and inside(b):
            internal.add((a, b))
        elif inside(a):
            pb: str | None = package(b)
            if pb is not None and pb not in exclude:
                out_stub[(a, pb)] = out_stub.get((a, pb), 0) + 1
        elif inside(b):
            pa: str | None = package(a)
            if pa is not None and pa not in exclude:
                in_stub[(pa, b)] = in_stub.get((pa, b), 0) + 1

    boundary: set[str] = {p for _, p in out_stub} | {p for p, _ in in_stub}

    out: list[str] = [
        "digraph drill {",
        f'    graph [layout=dot, ranksep=0.9, nodesep=0.35, splines=true, bgcolor="{BG}"];',
        f'    node [fontname="Helvetica", fontsize=12, fontcolor="{NODE_FG}"];',
    ]
    for n in members:
        link: str | None = source_link(model, n)
        attr: str = f', href="{link}", target="_blank"' if link else ""
        out.append(f'    "{n}" [label="{short(n)}", shape=box, style="filled,rounded", '
                   f'fillcolor="{MEMBER_FILL}", color="{MEMBER_BORDER}"{attr}];')
    for p in sorted(boundary):
        out.append(f'    "pkg::{p}" [label="{p}", shape=folder, style=filled, '
                   f'fillcolor="{STUB_FILL}", color="{STUB_BORDER}", fontsize=14, '
                   f'href="cmap_drill_{p}.html", target="_top"];')
    for a, b in sorted(internal):
        out.append(f'    "{a}" -> "{b}" [color="{EDGE_INTERNAL}"];')
    for (a, p), w in sorted(out_stub.items()):
        out.append(f'    "{a}" -> "pkg::{p}" [color="{EDGE_OUT}", penwidth={_stub_pen(w):.2f}];')
    for (p, b), w in sorted(in_stub.items()):
        out.append(f'    "pkg::{p}" -> "{b}" [color="{EDGE_IN}", penwidth={_stub_pen(w):.2f}, style=dashed];')
    out.append("}")
    return "\n".join(out) + "\n"


def _stub_pen(calls: int) -> float:
    return _PEN_BASE + min(calls, _STUB_PEN_CAP) * _STUB_PEN_PER_CALL
