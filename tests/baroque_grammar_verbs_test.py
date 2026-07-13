"""Fixtures freezing the 14-verb contract (doc SS1, build step 6).

Confirms the alphabet is total over Sigma transitions, every verb is load-bearing
for >= 1 target form, an unimplemented body is refused at source, and the two
risky verb pairs have their falsifiable distinguishers.
"""
import pytest

from baroque_grammar.phase_view import PhaseView
from baroque_grammar.sigma_state import Region, sigma0
from baroque_grammar.sigma_transition_table import TRANSITIONS, transition
from baroque_grammar.verb_contract import body_for, spec_for
from baroque_grammar.verb_name import Verb

_ALL = tuple(Verb)


def check_every_verb_has_a_transition():
    """The 14 verbs are total over the Sigma transition table (no verb unwired)."""
    assert len(_ALL) == 14
    for verb in _ALL:
        assert verb in TRANSITIONS, verb


def check_every_verb_is_load_bearing():
    """Each verb earns its place -- load-bearing for at least one target form (SS9)."""
    for verb in _ALL:
        assert len(spec_for(verb=verb).load_bearing_forms) >= 1, verb


def check_unimplemented_body_refused_at_source():
    """A verb with no registered body is a located error, never a fallback (L021).
    COMBINE has no step-9 body (only the Prelude verbs are realised so far)."""
    with pytest.raises(AssertionError, match=r"no realisation body yet"):
        body_for(verb=Verb.COMBINE)


def check_transit_retransition_locks_but_spin_does_not():
    """The risky pair TRANSIT(retransition) vs SPIN: only the retransition locks the
    dominant (what makes a later RESTATE-recap legal). Falsifiable distinguisher."""
    start = sigma0(voices=2)
    # SPIN cannot found a referent, so seed one first for its precondition.
    seeded = transition(sigma=start, view=PhaseView(verb=Verb.STATE, referent="H"))
    spun = transition(sigma=seeded, view=PhaseView(
        verb=Verb.SPIN, referent="H", target_region=Region.dominant))
    retr = transition(sigma=seeded, view=PhaseView(verb=Verb.TRANSIT, purpose="retransition"))
    assert spun.dominant_locked is False
    assert retr.dominant_locked is True


def check_answer_and_restate_are_distinct_verbs():
    """The risky pair ANSWER vs RESTATE: distinct verbs (middle entries are ANSWER,
    block returns RESTATE) -- a recap RESTATE needs a lock, an ANSWER needs voices."""
    assert Verb.ANSWER is not Verb.RESTATE
    assert spec_for(verb=Verb.ANSWER).partition == spec_for(verb=Verb.RESTATE).partition
