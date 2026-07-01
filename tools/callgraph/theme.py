"""Dark-theme colour scheme for the call-graph renderer.

All colours live here so the Graphviz graphs and the HTML shell agree. Hues in
PALETTE are bright and saturated so they read against the dark backdrop; they are
cycled per top-level package.
"""

PALETTE: tuple[str, ...] = (
    "#ff5a6e", "#4ade80", "#6ea8ff", "#ffa94d", "#c77dff", "#2dd4bf",
    "#f472d0", "#e9c46a", "#f87171", "#a3e635", "#38bdf8", "#fb923c",
    "#22d3ee", "#f0abfc", "#84cc16", "#fca5a5", "#818cf8", "#fbbf24",
    "#34d399",
)

# graph background is transparent -- the HTML shell paints the dark backdrop.
BG: str = "transparent"
NODE_FG: str = "#e7ebf0"

# overview (package) nodes
PKG_FILL: str = "#252a32"
ROOT_FILL: str = "#ffd54a"
ROOT_FG: str = "#141414"

# drill-down nodes / edges
MEMBER_FILL: str = "#22304a"
MEMBER_BORDER: str = "#6ea8ff"
STUB_FILL: str = "#333b45"
STUB_BORDER: str = "#9aa4b2"
EDGE_INTERNAL: str = "#6ea8ffcc"
EDGE_OUT: str = "#ff5a6ecc"
EDGE_IN: str = "#5ad06ecc"

# edge thickness = PEN_BASE + per-call-rate * min(calls, cap); shared by both views
PEN_BASE: float = 1.0


def colour_for(index: int) -> str:
    """Stable palette colour for the index-th package (deterministic, cycling)."""
    return PALETTE[index % len(PALETTE)]
