"""The Accept predicate for a walked sentence (doc SS2.5, SS4).

A sentence type-checks iff, after threading Sigma from sigma0, the final state is
in Accept: at least one referent founded; the terminal-close obligation cleared
(exactly once -- the transition refuses a second); no hanging pedal; panels
balanced (depth 0); and the CONTRAST-count within the panel_ceiling (the wire
that makes continuity a TYPED property). Each clause asserts a located error.
"""
from baroque_grammar.grammar_errors import located
from baroque_grammar.sigma_state import Sigma


def _ceiling_ok(*, count: int, ceiling: "int | None") -> bool:
    return ceiling is None or count <= ceiling


def assert_accept(*, node: str, sigma: Sigma, panel_ceiling: "int | None") -> None:
    """Raise a located hard error naming the first Accept clause the sentence fails."""
    assert len(sigma.referents) >= 1, located(
        node=node, dimension="referents",
        fix="no referent founded -- a piece must STATE at least one mined cell")
    assert not sigma.terminal_owed, located(
        node=node, dimension="terminal_owed",
        fix="terminal obligation uncleared -- add a CLOSE(terminal, locus=home)")
    assert not sigma.pedal, located(
        node=node, dimension="pedal",
        fix="a GATHER pedal was never discharged -- a CLOSE must resolve it")
    assert sigma.panel_depth == 0, located(
        node=node, dimension="panel_depth",
        fix=f"unbalanced panels (depth {sigma.panel_depth}); every CONTRAST must close")
    assert _ceiling_ok(count=sigma.contrast_count, ceiling=panel_ceiling), located(
        node=node, dimension="panel_ceiling",
        fix=f"CONTRAST-count {sigma.contrast_count} exceeds panel_ceiling {panel_ceiling}")
