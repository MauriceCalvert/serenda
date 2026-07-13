"""The Verb -> Sigma-transition dispatch table (A001: no if-chain).

One declarative table maps each of the 14 verbs to its partial transition. The
table is exhaustive over Verb; ``transition`` asserts a hit so a future verb
without a wired transition fails loudly rather than silently passing.
"""
from baroque_grammar import sigma_transitions_frame as frm
from baroque_grammar import sigma_transitions_material as mat
from baroque_grammar import sigma_transitions_surface as sur
from baroque_grammar.phase_view import PhaseView
from baroque_grammar.sigma_state import Sigma
from baroque_grammar.verb_name import Verb

TRANSITIONS = {
    Verb.STATE: mat.state,
    Verb.RESTATE: mat.restate,
    Verb.ANSWER: mat.answer,
    Verb.COMBINE: mat.combine,
    Verb.SPIN: mat.spin,
    Verb.GROUND: mat.ground,
    Verb.TRANSIT: frm.transit,
    Verb.GATHER: frm.gather,
    Verb.CLOSE: frm.close,
    Verb.INTENSIFY: sur.intensify,
    Verb.SWAP: sur.swap,
    Verb.CONTRAST: sur.contrast,
    Verb.BREATHE: sur.breathe,
    Verb.LIQUIDATE: sur.liquidate,
}


def transition(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Apply the verb's partial transition; the precondition asserts live inside it."""
    fn = TRANSITIONS.get(view.verb)
    assert fn is not None, f"no Sigma transition wired for verb {view.verb}"
    return fn(sigma=sigma, view=view)
