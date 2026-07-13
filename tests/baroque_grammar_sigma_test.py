"""Falsifiable fixtures for the finite tonal type machine Sigma (doc SS2.5, build step 3).

Positive: the ThroughComposed arch (the shipped prelude's sentence) and the
RoundedBinary recap type-check. Negative (each MUST raise): a RESTATE-recap
stranded before its retransition-lock; CONTRAST-count over ceiling; an unbalanced
panel; a delegated terminal close failing to discharge the parent; two terminal
home closes in one frame; ANSWER under two voices.
"""
import pytest

from baroque_grammar.phase_view import PhaseView, atom, panel
from baroque_grammar.sigma_check import type_check
from baroque_grammar.sigma_state import Region
from baroque_grammar.verb_name import Verb

_H = "H"


def _v(verb: Verb, **kw) -> PhaseView:
    return PhaseView(verb=verb, **kw)


# --- Positive: the anchor + the worked example type-check -----------------------

def check_through_composed_arch_accepts():
    """STATE -> SPIN -> SWAP -> GATHER(dom) -> GATHER(tonic) -> CLOSE(terminal,home):
    the shipped prelude's sentence (doc SS10). Falsifiable: drop the CLOSE and Accept fails."""
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        atom(view=_v(Verb.SPIN, referent=_H)),
        atom(view=_v(Verb.SWAP, referent=_H)),
        atom(view=_v(Verb.GATHER, target_region=Region.dominant_of_home)),
        atom(view=_v(Verb.GATHER, target_region=Region.home)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
    )
    end = type_check(node="ThroughComposed", steps=steps, voices=2, panel_ceiling=0)
    assert end.terminal_owed is False and end.pedal is False


def check_rounded_binary_recap_accepts():
    """The recap's dominant_locked precondition is met ONLY via TRANSIT(retransition)."""
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        atom(view=_v(Verb.SPIN, referent=_H, target_region=Region.away1)),
        atom(view=_v(Verb.CLOSE, finality="interior", locus_region=Region.away1)),
        atom(view=_v(Verb.RESTATE, referent=_H, target_region=Region.away1)),
        atom(view=_v(Verb.SPIN, referent=_H, target_region=Region.away1)),
        atom(view=_v(Verb.TRANSIT, purpose="retransition")),
        atom(view=_v(Verb.RESTATE, referent=_H, recap=True, target_region=Region.home)),
        atom(view=_v(Verb.SWAP, referent=_H)),
        atom(view=_v(Verb.GATHER, target_region=Region.home)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
    )
    end = type_check(node="RoundedBinary", steps=steps, voices=2, panel_ceiling=1)
    assert end.dominant_locked is True and end.terminal_owed is False


# --- Negative: each must raise a located Sigma error ----------------------------

def check_recap_without_retransition_rejected():
    """A recap whose lock came from a SPIN (which never locks) is stranded."""
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        atom(view=_v(Verb.SPIN, referent=_H, target_region=Region.dominant)),
        atom(view=_v(Verb.RESTATE, referent=_H, recap=True, target_region=Region.home)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
    )
    with pytest.raises(AssertionError, match=r"RESTATE\(recap\) requires dominant_locked"):
        type_check(node="bad", steps=steps, voices=2)


def check_contrast_over_ceiling_rejected():
    """Two CONTRAST panels under a ceiling of 1 fails the panel_ceiling Accept clause."""
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        panel(view=_v(Verb.CONTRAST), sub=(atom(view=_v(Verb.BREATHE)),)),
        panel(view=_v(Verb.CONTRAST), sub=(atom(view=_v(Verb.BREATHE)),)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
    )
    with pytest.raises(AssertionError, match=r"dim=panel_ceiling.*exceeds"):
        type_check(node="bad", steps=steps, voices=2, panel_ceiling=1)


def check_unbalanced_panel_depth_rejected():
    """An ATOMIC CONTRAST opens a bracket that never closes -- depth stays > 0."""
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        atom(view=_v(Verb.CONTRAST)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
    )
    with pytest.raises(AssertionError, match=r"dim=panel_depth.*unbalanced"):
        type_check(node="bad", steps=steps, voices=2)


def check_delegate_terminal_close_does_not_discharge_parent():
    """A delegate's terminal close clears its OWN frame; the parent still owes one."""
    delegate = (
        atom(view=_v(Verb.STATE, referent="D")),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
    )
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        panel(view=_v(Verb.CONTRAST), sub=delegate, fresh_frame=True),
    )
    with pytest.raises(AssertionError, match=r"dim=terminal_owed"):
        type_check(node="bad", steps=steps, voices=2, panel_ceiling=1)


def check_two_terminal_closes_rejected():
    """A second terminal home close in one frame is refused (exactly one per frame)."""
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
    )
    with pytest.raises(AssertionError, match=r"second terminal home"):
        type_check(node="bad", steps=steps, voices=2)


def check_answer_needs_two_voices():
    """ANSWER under a one-voice band is a located error."""
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        atom(view=_v(Verb.ANSWER, referent=_H)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
    )
    with pytest.raises(AssertionError, match=r"ANSWER needs >= 2 voices"):
        type_check(node="bad", steps=steps, voices=1)


def check_hanging_pedal_rejected():
    """A GATHER after the terminal close leaves a pedal Accept cannot allow."""
    steps = (
        atom(view=_v(Verb.STATE, referent=_H)),
        atom(view=_v(Verb.CLOSE, finality="terminal", locus_region=Region.home)),
        atom(view=_v(Verb.GATHER, target_region=Region.home)),
    )
    with pytest.raises(AssertionError, match=r"dim=pedal"):
        type_check(node="bad", steps=steps, voices=2)
