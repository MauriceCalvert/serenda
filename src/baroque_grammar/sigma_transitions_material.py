"""Sigma transitions for the MATERIAL verbs (doc SS2.5).

STATE is the sole referent-creator; every other material verb REFERS a founded
referent and asserts so. None of them touches ``dominant_locked`` (only
TRANSIT-retransition does) -- that writer-uniqueness is what makes RESTATE(recap)
single-valued.
"""
from dataclasses import replace

from baroque_grammar.phase_view import PhaseView
from baroque_grammar.sigma_state import Sigma


def state(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Found a NAMED referent (the only verb that creates one) under the home key."""
    assert view.referent is not None, "STATE must name the referent it founds"
    return replace(sigma, referents=sigma.referents | {view.referent})


def restate(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Block/pillar/recap return of a founded referent; a recap needs dominant_locked."""
    assert view.referent in sigma.referents, (
        f"RESTATE refers {view.referent!r}, not among founded {sorted(sigma.referents)}; "
        f"only STATE founds a referent")
    assert (not view.recap) or sigma.dominant_locked, (
        "RESTATE(recap) requires dominant_locked -- a recap must follow a "
        "TRANSIT(retransition), never a bare SPIN that merely reached the dominant")
    region = view.target_region if view.target_region is not None else sigma.region
    return replace(sigma, region=region)


def answer(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """The sole imitative-entry verb; needs the referent founded and >= 2 voices."""
    assert view.referent in sigma.referents, (
        f"ANSWER imitates {view.referent!r} but it is not founded")
    assert sigma.voices >= 2, (
        f"ANSWER needs >= 2 voices; the resolved band gives {sigma.voices}")
    return sigma


def combine(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Sound two founded referents in invertible counterpoint (relation flagged)."""
    assert view.referent in sigma.referents and view.referent_b in sigma.referents, (
        f"COMBINE needs TWO founded referents ({view.referent!r}, {view.referent_b!r})")
    assert view.invertible, (
        "COMBINE requires the invertibility relation flagged on the cell-tuple")
    return sigma


def spin(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Propagate ONE referent by sequence; may reach any region, never locks it."""
    assert view.referent in sigma.referents, (
        f"SPIN propagates {view.referent!r} but it is not founded")
    region = view.target_region if view.target_region is not None else sigma.region
    return replace(sigma, region=region)


def ground(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Iterate divisions over a founded repeating-bass referent (chaconne/passacaglia)."""
    assert view.referent in sigma.referents, (
        f"GROUND iterates bass referent {view.referent!r} but it is not founded")
    return sigma
