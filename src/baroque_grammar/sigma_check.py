"""The sentence type-check entry point (doc SS2.5, generation stage 2).

``type_check`` walks a flattened sentence from sigma0 and asserts the result is in
Accept. It is the pure, note-free gate that decides form coherence BEFORE any
draw: a sentence that fails here is a located grammar error, never a piece.
"""
from baroque_grammar.phase_view import WalkStep
from baroque_grammar.sigma_accept import assert_accept
from baroque_grammar.sigma_state import Sigma, sigma0
from baroque_grammar.sigma_walk import walk


def type_check(
    *, node: str, steps: tuple[WalkStep, ...], voices: int = 2,
    panel_ceiling: "int | None" = None,
) -> Sigma:
    """Walk the sentence and assert Accept; return the final Sigma for inspection."""
    end: Sigma = walk(steps=steps, sigma=sigma0(voices=voices))
    assert_accept(node=node, sigma=end, panel_ceiling=panel_ceiling)
    return end
