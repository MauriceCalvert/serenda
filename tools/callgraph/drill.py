"""Build a per-package drill-down .dot.

One package expanded to its functions/classes and the calls among them; every
cross-package call collapsed to a clickable boundary stub (folder), each member
linking to its source. Excluded packages are dropped as stub / edge endpoint.
Laid out hierarchically (dot).
"""
from callgraph_model import DotModel, DEFINES, package, source_link
from theme import (
    BG, NODE_FG, MEMBER_FILL, MEMBER_BORDER, STUB_FILL, STUB_BORDER,
    EDGE_INTERNAL, EDGE_OUT, EDGE_IN, PEN_BASE,
)

_STUB_PEN_PER_CALL: float = 0.2
_STUB_PEN_CAP: int = 20

Internal = set[tuple[str, str]]
Stubs = dict[tuple[str, str], int]


def _stub_pen(calls: int) -> float:
    return PEN_BASE + min(calls, _STUB_PEN_CAP) * _STUB_PEN_PER_CALL


def _short(model: DotModel, node: str, target: str) -> str:
    return model.labels.get(node, node).removeprefix(f"src.{target}.")


def _classify(model: DotModel, target: str, exclude: frozenset[str]) -> tuple[Internal, Stubs, Stubs]:
    """Split uses edges into intra-package, outgoing-to-stub, incoming-from-stub."""
    internal: Internal = set()
    out_stub: Stubs = {}
    in_stub: Stubs = {}
    for a, b, style in model.edges:
        ai, bi = package(a) == target, package(b) == target
        if style == DEFINES or (not ai and not bi):
            continue
        if ai and bi:
            internal.add((a, b))
        elif ai and package(b) not in exclude and package(b) is not None:
            out_stub[(a, package(b))] = out_stub.get((a, package(b)), 0) + 1
        elif bi and package(a) not in exclude and package(a) is not None:
            in_stub[(package(a), b)] = in_stub.get((package(a), b), 0) + 1
    return internal, out_stub, in_stub


def build_drill(model: DotModel, target: str, exclude: frozenset[str]) -> str:
    members: list[str] = sorted(n for n in model.labels if package(n) == target)
    assert members, f"package {target!r} has no nodes; check the name"
    internal, out_stub, in_stub = _classify(model, target, exclude)
    boundary: set[str] = {p for _, p in out_stub} | {p for p, _ in in_stub}

    # hide isolated nodes: a member with no resolved edge is usually a call pyan
    # could not statically resolve (polymorphic dispatch, registries, calls from
    # excluded packages), not dead code -- showing it as a floating box is noise.
    connected: set[str] = ({n for edge in internal for n in edge}
                           | {a for a, _ in out_stub} | {b for _, b in in_stub})
    members = [m for m in members if m in connected]

    out: list[str] = [
        "digraph drill {",
        f'    graph [layout=dot, ranksep=0.9, nodesep=0.35, splines=true, bgcolor="{BG}"];',
        f'    node [fontname="Helvetica", fontsize=12, fontcolor="{NODE_FG}"];',
    ]
    for n in members:
        link: str | None = source_link(model, n)
        attr: str = f', href="{link}", target="_blank"' if link else ""
        out.append(f'    "{n}" [label="{_short(model, n, target)}", shape=box, style="filled,rounded", '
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
