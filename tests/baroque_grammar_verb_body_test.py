"""An unimplemented verb throws LOUDLY, never does nothing by omission (L021).

Every flattened phase reaches ``_specs_from_sized`` -> ``body_for`` (flatten and size
drop no phase), so a verb with no registered realisation body is a located hard error
naming the sentence + phase + verb -- not a silent skip. These are the falsifiable
fixtures the guard must REJECT: BREATHE is a real verb in the closed alphabet with no
body in the Prelude line, so deploying a phase that uses it must raise. If either guard
is deleted, the matching assertions below fail.
"""
from fractions import Fraction

import pytest

from baroque_grammar.phase import phase
from baroque_grammar.plan import Plan
from baroque_grammar.verb_contract import body_for, has_body
from baroque_grammar.verb_name import Verb
from common.domain import GestureCell
from composition_model.grammar_deploy import verb_deploy  # noqa: F401 -- registers bodies
from composition_model.grammar_deploy.deploy_sizing import SizedPhase
from composition_model.grammar_deploy.verb_deploy import _specs_from_sized

# A verb with a registered body vs one with none (never implemented in the Prelude line).
_IMPLEMENTED = Verb.STATE
_UNIMPLEMENTED = Verb.BREATHE


def _minimal_plan() -> Plan:
    """A valid Plan so any code past the body guard has a home key + cell to use."""
    return Plan(
        node_id="TestNode", seed=1000, home_key="Am",
        cell=GestureCell(intervals=(2,), durations=(Fraction(1, 16), Fraction(1, 16))),
        away_pole=None, picardy=False)


def check_has_body_true_for_implemented_verb():
    """A verb the engine implements reports a body (the positive control)."""
    assert has_body(verb=_IMPLEMENTED)


def check_has_body_false_for_unimplemented_verb():
    """A verb with no realisation body reports none -- so the guard has something to catch."""
    assert not has_body(verb=_UNIMPLEMENTED)


def check_body_for_unimplemented_verb_raises():
    """The low-level registry guard: asking for an unimplemented body is a loud error."""
    with pytest.raises(AssertionError, match=r"no realisation body"):
        body_for(verb=_UNIMPLEMENTED)


def check_deploy_rejects_unimplemented_verb_by_phase_and_node():
    """The deploy guard: a phase that uses an unimplemented verb raises a LOCATED error
    naming the offending phase id + verb (not a generic message, not a silent skip)."""
    sized = (SizedPhase(phase=phase(id="rest", verb=_UNIMPLEMENTED), start_bar=1, bars=2),)
    with pytest.raises(AssertionError, match=r"phase 'rest' uses verb BREATHE"):
        _specs_from_sized(sized=sized, plan=_minimal_plan(), node="TestNode")


def check_deploy_admits_implemented_verb():
    """The guard does NOT block a verb that has a body: a STATE phase deploys to a span.
    The grammar's material verbs render as the two-voice dialogue texture."""
    sized = (SizedPhase(
        phase=phase(id="state", verb=_IMPLEMENTED, params={
            "stations": (1, 2, 5, 1), "lead_role": "soprano"}),
        start_bar=1, bars=2),)
    specs = _specs_from_sized(sized=sized, plan=_minimal_plan(), node="TestNode")
    assert len(specs) == 1 and specs[0].figure_family == "spun_dialogue"
