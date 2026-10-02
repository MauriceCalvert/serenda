# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The grammar-rest pass's clips answer to the woven veto as well as the gate (`weave_rest_pass._clip`).

A clip shortens a tail; it can still leave a vetoed pair fused, colliding, struck or in moving octaves (organ_trio
G seed 1, bar 14, raised in `weave_realise` before the veto gated the clip). A clip the veto refuses is not taken;
one it admits is.

REJECT half (E007): a veto that names a hit on the clipped surface leaves the surface unclipped.
"""
from fractions import Fraction

import pytest

from weave import weave_rest_pass
from weave.weave_complex import example_a
from weave.weave_note import Placed

_KEY: tuple[int, Fraction] = (0, Fraction(0))


def _surface() -> list[Placed]:
    return [Placed(pitch=69, onset=Fraction(0), duration=Fraction(1, 2), voice=0, degree=1, role="S", prov="t",
                   local_key="Am"),
            Placed(pitch=57, onset=Fraction(0), duration=Fraction(1, 2), voice=2, degree=1, role="CS1", prov="t",
                   local_key="Am")]


def check_a_clip_the_veto_admits_is_taken(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(weave_rest_pass, "veto_faults", lambda **_: ())
    clipped = weave_rest_pass._clip(example_a(), _surface(), _KEY)
    assert clipped[0].duration == Fraction(3, 8), "the eighth breath is clipped off the tail"


def check_a_clip_the_veto_refuses_is_not_taken(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(weave_rest_pass, "veto_faults", lambda **_: ((Fraction(0), 0, 2),))
    assert weave_rest_pass._clip(example_a(), _surface(), _KEY) == _surface()
