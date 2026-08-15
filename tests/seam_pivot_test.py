"""The elided seam pivot (`_apply_seam_applied_dominant`).

At an interior key change the last outgoing bar is re-stamped a secondary dominant
of the incoming key (V/incoming), carried by the running figure with no cadence --
so a modulation is a subtle harmonic joint, not a stated interior cadence (operator
2026-08-14: Bach never wrote a blunt interior cadence, and neither do we).

Falsifiable: the pass MUST voice a fifth-up figuration->figuration seam, and MUST
NOT voice a dialogue/pedal seam (false relation), a non-fifth seam (wrong applied
root), a seam abutting a cadence (the cadence owns its approach), or a non-seam bar.
"""

from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

from planner.harmonic_planner_dominant import _apply_seam_applied_dominant
from planner.harmonic_planner_proto import _Proto
from planner.key_planner import dominant

_BL: Fraction = Fraction(1)              # one whole-bar slot per bar (4/4)
_HOME: str = "C"
_DOM: str = dominant(key=_HOME)          # the incoming key of a fifth-up modulation


def _proto(bar: int, key: str, degree: int) -> _Proto:
    return _Proto(
        start=(bar - 1) * _BL, end=bar * _BL, local_key=key, root_degree=degree,
        force_dominant=False, secondary_target=None, numeral_override=None,
        is_dominant_prep=False,
    )


def _figuration_owner(total_bars: int, family: str = "spun_gesture") -> dict:
    spec = SimpleNamespace(figure_family=family)
    return {b: ("figuration", spec) for b in range(1, total_bars + 1)}


def _run(*, protos, journey, owner):
    return _apply_seam_applied_dominant(
        protos=protos, key_journey=journey, owner=owner,
        total_bars=len(protos), bl=_BL,
    )


def check_voices_fifth_up_seam() -> None:
    """The last outgoing bar of a fifth-up modulation becomes V/incoming."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5),
              _proto(3, _DOM, 1), _proto(4, _DOM, 5)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)],
               owner=_figuration_owner(4))
    seam = out[1]                        # bar 2, the last outgoing bar
    assert seam.secondary_target == _DOM, seam
    assert seam.numeral_override == "V/V", seam
    assert seam.local_key == _HOME, "local_key must stay the OUTGOING key (clash-free)"
    # every non-seam bar is left exactly as planned
    assert out[0].secondary_target is None
    assert out[2].secondary_target is None
    assert out[3].secondary_target is None


def check_leaves_dialogue_seam_unvoiced() -> None:
    """A dialogue peer would false-relate on the raised leading tone -- skip it."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _DOM, 1)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)],
               owner=_figuration_owner(3, family="spun_dialogue"))
    assert out[1].secondary_target is None, "dialogue seam must stay un-voiced"


def check_leaves_pedal_seam_unvoiced() -> None:
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _DOM, 1)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)],
               owner=_figuration_owner(3, family="pedal"))
    assert out[1].secondary_target is None, "pedal seam must stay un-voiced"


def check_leaves_non_fifth_seam_unvoiced() -> None:
    """`secondary_target=incoming` only names the right V/x for a fifth-up arrival."""
    not_a_fifth = "D"                    # D is not the dominant of C
    assert not_a_fifth != _DOM
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, not_a_fifth, 1)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, not_a_fifth)],
               owner=_figuration_owner(3))
    assert out[1].secondary_target is None, "non-fifth seam must stay un-voiced"


def check_leaves_cadence_abutting_seam_unvoiced() -> None:
    """A seam where the incoming bar is a cadence -- the cadence owns its approach."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _DOM, 1)]
    owner = _figuration_owner(3)
    owner[3] = ("cadence", SimpleNamespace())
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)], owner=owner)
    assert out[1].secondary_target is None, "cadence-abutting seam must stay un-voiced"


def check_leaves_non_modulating_body_untouched() -> None:
    """No key change -> no pivot anywhere."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _HOME, 1)]
    out = _run(protos=protos, journey=[(1, _HOME)], owner=_figuration_owner(3))
    assert all(p.secondary_target is None for p in out)


def check_leaves_already_dominant_seam_untouched() -> None:
    """A seam bar already carrying a functioning dominant (a cadence's own prep) is
    not re-stamped."""
    protos = [_proto(1, _HOME, 1), replace(_proto(2, _HOME, 5), force_dominant=True),
              _proto(3, _DOM, 1)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)],
               owner=_figuration_owner(3))
    assert out[1].secondary_target is None, "an existing dominant must be left alone"
