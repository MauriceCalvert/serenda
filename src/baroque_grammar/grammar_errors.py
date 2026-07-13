"""Located hard-error message builders for the grammar engine.

CLAUDE.md: a hard error is an ``assert`` whose message names the node, the
dimension, and the fix; L021 forbids any silent or degrading fallback. The
engine never writes ``if ...: raise`` -- every failure is ``assert cond,
located(...)``. These builders keep the three-part message uniform so a fold
failure always tells the operator WHICH node, WHICH dimension, and the FIX.
ASCII only in source (L019).
"""


def located(*, node: str, dimension: str, fix: str) -> str:
    """A three-part located message: the offending node, the dimension, the fix."""
    return f"[node={node} dim={dimension}] {fix}"


def widening_msg(*, node: str, dimension: str) -> str:
    """A child re-admitting what an ancestor narrowed (the narrow-only breach)."""
    return located(
        node=node, dimension=dimension,
        fix=("child re-admits what an ancestor narrowed; a child may only NARROW -- "
             "state the constraint more permissively at the ancestor, not wider here"),
    )


def empty_meet_msg(*, node: str, dimension: str) -> str:
    """Two constraints contradicting -- the accumulated meet is empty."""
    return located(
        node=node, dimension=dimension,
        fix=("meet is EMPTY -- two constraints contradict; relax one at its source "
             "node so their intersection is inhabitable"),
    )
