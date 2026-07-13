"""Walk a flattened sentence through Sigma, handling panels + delegation (doc SS2.5/2.6).

An atomic step applies its verb transition. A CONTRAST panel opens a bracket
(depth + count up via the CONTRAST transition), walks its body, then closes the
bracket (depth back down). A delegate panel (``fresh_frame``) walks its body in a
FRESH Sigma frame whose terminal close discharges its OWN obligation -- never the
parent's -- threading only carrier/forces/voices across the seam; on return the
parent frame's terminal_owed/region/referents are untouched.
"""
from dataclasses import replace

from baroque_grammar.phase_view import WalkStep
from baroque_grammar.sigma_accept import assert_accept
from baroque_grammar.sigma_state import Sigma, sigma0
from baroque_grammar.sigma_transition_table import transition
from baroque_grammar.verb_name import Verb


def walk(*, steps: tuple[WalkStep, ...], sigma: Sigma) -> Sigma:
    """Thread Sigma through ``steps`` in order, returning the final state."""
    for step in steps:
        sigma = _apply(step=step, sigma=sigma)
    return sigma


def _apply(*, step: WalkStep, sigma: Sigma) -> Sigma:
    if not step.sub and not step.fresh_frame:
        return transition(sigma=sigma, view=step.view)
    return _panel(step=step, sigma=sigma)


def _panel(*, step: WalkStep, sigma: Sigma) -> Sigma:
    assert step.view.verb is Verb.CONTRAST, (
        f"only CONTRAST may host a sub-sentence/delegate, not {step.view.verb}")
    opened: Sigma = transition(sigma=sigma, view=step.view)
    body_end: Sigma = (
        _delegate_frame(step=step, opened=opened) if step.fresh_frame
        else walk(steps=step.sub, sigma=opened)
    )
    return replace(body_end, panel_depth=opened.panel_depth - 1)


def _delegate_frame(*, step: WalkStep, opened: Sigma) -> Sigma:
    fresh: Sigma = replace(
        sigma0(voices=opened.voices), carrier=opened.carrier, forces=opened.forces)
    end: Sigma = walk(steps=step.sub, sigma=fresh)
    assert_accept(node="<delegate>", sigma=end, panel_ceiling=0)
    return replace(opened, carrier=end.carrier)
