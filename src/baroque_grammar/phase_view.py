"""PhaseView + WalkStep -- the Sigma-relevant projection of a resolved phase.

A PhaseView carries only what a Sigma transition reads: the verb and the params
that gate its precondition/postcondition (referents, target region, TRANSIT
purpose, CLOSE finality/locus, RESTATE recap, COMBINE invertibility, INTENSIFY
sign). Note-body params (register, figure, durations) live on the full phase, not
here -- the type-check is note-free (doc SS2.5).

A WalkStep is the recursion unit: an atomic verb (``sub`` empty) or a CONTRAST
panel hosting a nested sub-sentence (same Sigma frame) or a delegate
(``fresh_frame`` -- resolved in a fresh Sigma frame, doc SS2.6).
"""
from dataclasses import dataclass

from baroque_grammar.sigma_state import Currency, Forces, Region
from baroque_grammar.verb_name import Verb


@dataclass(frozen=True)
class PhaseView:
    verb: Verb
    referent: "str | None" = None
    referent_b: "str | None" = None
    target_region: "Region | None" = None
    purpose: "str | None" = None            # TRANSIT: excursion | retransition
    finality: "str | None" = None           # CLOSE: interior | terminal
    locus_region: "Region | None" = None    # CLOSE: the region it cadences in
    recap: bool = False                      # RESTATE: recap needs dominant_locked
    invertible: bool = False                 # COMBINE: the invertibility relation flag
    sign: "str | None" = None                # INTENSIFY: escalate | thin
    forces_target: "Forces | None" = None    # CONTRAST(axis=scoring)
    currency_target: "Currency | None" = None


@dataclass(frozen=True)
class WalkStep:
    view: PhaseView
    sub: tuple["WalkStep", ...] = ()
    fresh_frame: bool = False


def atom(*, view: PhaseView) -> WalkStep:
    """An atomic verb step."""
    return WalkStep(view=view, sub=(), fresh_frame=False)


def panel(*, view: PhaseView, sub: tuple[WalkStep, ...], fresh_frame: bool = False) -> WalkStep:
    """A CONTRAST panel hosting ``sub`` (same frame) or a delegate (fresh_frame)."""
    return WalkStep(view=view, sub=sub, fresh_frame=fresh_frame)
