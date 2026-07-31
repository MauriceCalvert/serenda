"""Build the package-level overview .dot.

One node per top-level package (sized by code volume), `uses` edges aggregated to
package->package and coloured by caller, laid out force-directed (neato).
Excluded packages never appear as node or edge endpoint.
"""
from callgraph_model import DotModel, USES, package
from theme import BG, NODE_FG, PKG_FILL, ROOT_FILL, ROOT_FG, PEN_BASE, colour_for

_PEN_PER_CALL: float = 0.12
_PEN_CAP: int = 60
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


def _weights(model: DotModel, exclude: frozenset[str]) -> dict[tuple[str, str], int]:
    """Package->package call counts (uses edges, self-loops and excluded dropped)."""
    weights: dict[tuple[str, str], int] = {}
    for a, b, style in model.edges:
        if style != USES:
            continue
        pa, pb = package(a), package(b)
        if pa is None or pb is None or pa == pb or pa in exclude or pb in exclude:
            continue
        weights[(pa, pb)] = weights.get((pa, pb), 0) + 1
    return weights


def build_overview(model: DotModel, root_pkg: str, exclude: frozenset[str]) -> tuple[str, dict[str, int]]:
    sizes: dict[str, int] = _packages(model, exclude)
    assert root_pkg in sizes, f"root package {root_pkg!r} not among {sorted(sizes)}"
    packages: list[str] = sorted(sizes)
    colour: dict[str, str] = {p: colour_for(i) for i, p in enumerate(packages)}
    biggest: int = max(sizes.values())

    out: list[str] = [
        "digraph packages {",
        f'    graph [layout=neato, overlap=scale, splines=true, sep="+18", K=1.4, bgcolor="{BG}"];',
        f'    node [style="filled,rounded", shape=box, fillcolor="{PKG_FILL}", '
        f'fontcolor="{NODE_FG}", fontname="Helvetica", penwidth=3];',
        "    edge [arrowsize=1.0];",
    ]
    for p in packages:
        fs: int = _FS_MIN + int(_FS_SPAN * (sizes[p] / biggest) ** 0.5)
        href: str = f"cmap_drill_{p}.html"
        if p == root_pkg:
            out.append(f'    "{p}" [label="{p}\\n({sizes[p]})", color="{ROOT_FILL}", '
                       f'fillcolor="{ROOT_FILL}", fontcolor="{ROOT_FG}", fontsize={fs}, penwidth=5, href="{href}"];')
        else:
            out.append(f'    "{p}" [label="{p}\\n({sizes[p]})", color="{colour[p]}", fontsize={fs}, href="{href}"];')
    for (a, b), w in sorted(_weights(model, exclude).items()):
        pen: float = PEN_BASE + min(w, _PEN_CAP) * _PEN_PER_CALL
        out.append(f'    "{a}" -> "{b}" [penwidth={pen:.2f}, color="{colour[a]}cc"];')
    out.append("}")
    return "\n".join(out) + "\n", sizes
