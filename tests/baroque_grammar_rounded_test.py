"""Step-9 STAGE B2: the RoundedBinaryMinor deploy modulates home->away->home (doc SS9).

The crux is ALIGNMENT: each span's from_key must equal key_at_bar(journey,
start_bar), because the grid derives its per-bar key from the journey while the
span carries from_key -- if they disagree the harmony desyncs mid-span. Both come
from ONE source (phase region -> resolve_key), so they cannot disagree; this test
is the falsifiable guard, and ships a fixture that MUST reject a mismatch.
"""
import random
from dataclasses import replace

import pytest

from baroque_grammar.cell_vocab_mined import mined_cells
from baroque_grammar.planner_draw import draw_plan
from baroque_grammar.prelude_ids import RB_MINOR, TC_MAJOR
from baroque_grammar.prelude_tree import registry
from baroque_grammar.resolve import resolve
from composition_model.grammar_deploy.away_poles import away_poles_for
from composition_model.grammar_deploy.verb_deploy import deploy
from planner.key_planner import key_at_bar

_HOME = "Am"
_AWAY = away_poles_for(home_key=_HOME, mode="minor")   # (C, Em)


def _deploy(*, leaf: str, home: str, away: tuple, seed: int, body_end: int):
    ground = resolve(registry=registry(), leaf_id=leaf)
    plan = draw_plan(ground=ground, cells=mined_cells(), rng=random.Random(seed),
                     seed=seed, home_keys=(home,), away_poles=away)
    specs, journey = deploy(ground=ground, plan=plan, body_end=body_end)
    return plan, specs, journey


def check_away_pole_domain_is_relative_and_minor_dominant():
    """A minor home's away poles are the relative major then the minor dominant."""
    assert away_poles_for(home_key="Am", mode="minor") == ("C", "Em")
    # Cm's relative is Eb major (key names use proper enharmonic spelling, not the
    # internal-sharp default), its minor dominant Gm.
    assert away_poles_for(home_key="Cm", mode="minor") == ("Eb", "Gm")


def check_rounded_binary_journey_is_home_away_home():
    """The RB journey has three anchors: home, the drawn away pole, home again."""
    plan, _, journey = _deploy(leaf=RB_MINOR, home=_HOME, away=_AWAY, seed=1001, body_end=30)
    keys = [k for _, k in journey]
    assert keys == [_HOME, plan.away_pole, _HOME]
    assert plan.away_pole in _AWAY
    assert journey[0][0] == 1 and journey[1][0] < journey[2][0]


def check_every_span_from_key_matches_the_journey():
    """The alignment invariant: from_key == key_at_bar(journey, start_bar) for all spans."""
    _, specs, journey = _deploy(leaf=RB_MINOR, home=_HOME, away=_AWAY, seed=1001, body_end=30)
    for spec in specs:
        assert spec.from_key == key_at_bar(journey, spec.start_bar), spec.start_bar


def check_medial_is_elided_no_span():
    """The interior (medial) CLOSE emits NO span -- it is elided (D017); the running
    spun spans cover strain A then strain B with no cadential gap."""
    _, specs, _ = _deploy(leaf=RB_MINOR, home=_HOME, away=_AWAY, seed=1001, body_end=30)
    # 10 phases minus the two CLOSE (medial + fin, both None) = 8 rendered spans.
    assert len(specs) == 8
    spun = [s for s in specs if s.figure_family == "spun_gesture"]
    assert len(spun) == 7  # state, spinA, relaunch, spinB, retrans, reprise, swap
    assert len([s for s in specs if s.figure_family == "pedal"]) == 1  # the tonic gather


def check_alignment_guard_rejects_a_mismatch():
    """The falsifiable guard: a hand-built journey that disagrees with a span's
    from_key is caught by the key_at_bar comparison (a straddling/mismatched span)."""
    _, specs, journey = _deploy(leaf=RB_MINOR, home=_HOME, away=_AWAY, seed=1001, body_end=30)
    away_span = next(s for s in specs if s.from_key != _HOME)
    bad = [(1, _HOME)]  # a single-key journey that lies about the away span
    with pytest.raises(AssertionError):
        assert away_span.from_key == key_at_bar(bad, away_span.start_bar)


def check_through_composed_journey_stays_single_key():
    """Regression: the ThroughComposed leaf resolves to a single-key journey (its
    byte-identical arch is unaffected by the modulation machinery)."""
    _, _, journey = _deploy(leaf=TC_MAJOR, home="C", away=(), seed=1000, body_end=30)
    assert journey == [(1, "C")]
