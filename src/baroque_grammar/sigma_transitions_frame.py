"""Sigma transitions for the FRAME verbs TRANSIT / GATHER / CLOSE (doc SS2.5).

TRANSIT(retransition) is the UNIQUE writer of ``dominant_locked``. GATHER sets
``pedal`` (which Accept forbids leaving hanging -- a CLOSE clears it). CLOSE is
the sole arrival: a terminal home close clears ``terminal_owed`` exactly once (a
second is refused because its precondition is already false); an interior close
articulates without discharging it.
"""
from dataclasses import replace

from baroque_grammar.phase_view import PhaseView
from baroque_grammar.sigma_state import Region, Sigma

_RETRANSITION = "retransition"
_TERMINAL = "terminal"


def transit(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Carry the centre to a pole; retransition (and ONLY it) locks the dominant."""
    retrans: bool = view.purpose == _RETRANSITION
    region: Region = (
        Region.dominant_of_home if retrans
        else (view.target_region if view.target_region is not None else sigma.region)
    )
    return replace(sigma, region=region, dominant_locked=sigma.dominant_locked or retrans)


def gather(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Converge register and pool voices onto a sustained pedal (dominant then tonic).
    The tonic pedal returns Sigma to home so the terminal close can land there."""
    region: Region = view.target_region if view.target_region is not None else sigma.region
    return replace(sigma, pedal=True, region=region)


def close(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """The sole arrival: dispatch terminal vs interior to keep each path small."""
    terminal: bool = view.finality == _TERMINAL
    return (
        _close_terminal(sigma=sigma) if terminal
        else _close_interior(sigma=sigma, view=view)
    )


def _close_terminal(*, sigma: Sigma) -> Sigma:
    assert sigma.region is Region.home, (
        "CLOSE(terminal) must land at home; run the retransition + recap first")
    assert sigma.terminal_owed, (
        "CLOSE(terminal): terminal_owed already cleared -- a second terminal home "
        "close in one atomic frame is forbidden (exactly one per frame)")
    return replace(sigma, terminal_owed=False, pedal=False)


def _close_interior(*, sigma: Sigma, view: PhaseView) -> Sigma:
    assert view.locus_region is not None, "CLOSE(interior) needs a locus region"
    assert sigma.region is view.locus_region, (
        f"CLOSE(interior) at {view.locus_region} but Sigma is in {sigma.region}")
    return replace(sigma, pedal=False)  # terminal_owed UNCHANGED (SS2.5)
