"""playability.playability_body_reach.body_reach: a keyboard's reach is the instrument's own, every hand at the
stated span (the reach machinery of the S2 `playability_inner_seat`, moved at the parts core's K8, S9.1 S46).

Falsifiers first (E007). Every instrument file is read: a keyboard (two or more actuators, every one a `span`
hand -- the keyboard test `mix.consort_stereo.is_keyboard` reads) gets its own reach with only the span changed --
derived from the file, never a literal (L017) -- and every other instrument is refused by name, the harp's lone
`span` actuator (its two hands' whole spread) among them, and a one-hand keyboard built as a fixture. The span is
shown load-bearing at R8's ruled value (`keyboard_3`'s body span, the one the kept census tools pass): a stretch R8 admits
and the file's own span refuses, so a reach that kept the file's span (or any span but the stated one) fails. A
span that is not a positive semitone count is refused.
"""
import dataclasses
from pathlib import Path

import pytest
import yaml

from common.constants import INSTRUMENTS_DIR
from common.formation_load import load_formation
from playability import playability_body_reach
from playability.playability_body_reach import body_reach, hand_span_of, ruled_hand_span
from playability.playability_schema_loader import load_instrument_reach

_HAND = "span"
R8_HAND_SPAN: int = ruled_hand_span()   # R8(b), read off keyboard_3's body (KB3.0)
_INSTRUMENTS = sorted(p.stem for p in INSTRUMENTS_DIR.glob("*.yaml"))
_REACHES = {name: load_instrument_reach(INSTRUMENTS_DIR / f"{name}.yaml") for name in _INSTRUMENTS}
_KEYBOARDS = [name for name, reach in _REACHES.items()
              if len(reach.actuators) > 1 and all(a.method == _HAND for a in reach.actuators)]
_OTHERS = [name for name in _INSTRUMENTS if name not in _KEYBOARDS]
# The keyboards whose file span is narrower than R8's: the must-reject sweep below runs over them.
_NARROWER_THAN_R8 = [name for name in _KEYBOARDS
                     if any(a.span is not None and a.span < R8_HAND_SPAN for a in _REACHES[name].actuators)]


def check_the_data_holds_every_kind() -> None:
    """The three parametrised sweeps below are not vacuous: an empty one would skip silently."""
    assert _KEYBOARDS and _OTHERS and _NARROWER_THAN_R8


@pytest.mark.parametrize("instrument", _KEYBOARDS)
def check_a_keyboard_s_body_reach_is_its_own_at_the_stated_span(instrument: str) -> None:
    own = _REACHES[instrument]
    for span in (R8_HAND_SPAN, R8_HAND_SPAN + 1):
        reach = body_reach(instrument=instrument, hand_span=span)
        assert {a.span for a in reach.actuators} == {span}
        assert reach == dataclasses.replace(
            own, actuators=tuple(dataclasses.replace(a, span=span) for a in own.actuators))


@pytest.mark.parametrize("instrument", _OTHERS)
def check_an_instrument_that_is_not_a_keyboard_is_refused(instrument: str) -> None:
    with pytest.raises(AssertionError, match="keyboard hand"):
        body_reach(instrument=instrument, hand_span=R8_HAND_SPAN)


def check_a_one_hand_keyboard_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Must reject: one `span` actuator is not a keyboard's hands, whatever its span. Built from the harpsichord's
    own file with its left hand dropped, so the refusal is the actuator count and nothing else."""
    raw = yaml.safe_load((INSTRUMENTS_DIR / "harpsichord.yaml").read_text(encoding="utf-8"))
    raw["actuators"] = raw["actuators"][:1]
    raw["name"] = "one_hand"   # an instrument file's name is its stem
    (tmp_path / "one_hand.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(playability_body_reach, "INSTRUMENTS_DIR", tmp_path)
    assert [a.method for a in load_instrument_reach(tmp_path / "one_hand.yaml").actuators] == [_HAND]
    with pytest.raises(AssertionError, match="keyboard hand"):
        body_reach(instrument="one_hand", hand_span=R8_HAND_SPAN)


@pytest.mark.parametrize("span", [0, -12, 12.0, True, None], ids=["zero", "negative", "a float", "a bool", "none"])
def check_a_span_that_is_not_a_positive_semitone_count_is_refused(span: object) -> None:
    with pytest.raises(AssertionError, match="positive semitone count"):
        body_reach(instrument=_KEYBOARDS[0], hand_span=span)  # type: ignore[arg-type]


@pytest.mark.parametrize("instrument", _NARROWER_THAN_R8)
def check_a_hand_holds_the_r8_stretch_its_file_span_refuses(instrument: str) -> None:
    """Must reject: the file's own (narrower) span where R8's is stated. The R8 stretch -- the hand's lowest key to
    that key plus R8_HAND_SPAN -- is held by the R8 body reach's hand and refused by the file's."""
    own = _REACHES[instrument]
    stated = body_reach(instrument=instrument, hand_span=R8_HAND_SPAN)
    for file_hand, r8_hand in zip(own.actuators, stated.actuators, strict=True):
        stretch = (file_hand.lo, file_hand.lo + R8_HAND_SPAN)
        assert stretch[1] <= file_hand.hi, f"{instrument} {file_hand.name}: the stretch leaves the hand's range"
        assert r8_hand.can_hold(stretch)
        assert file_hand.span is not None and file_hand.can_hold(stretch) == (file_hand.span >= R8_HAND_SPAN)



def check_the_ruled_span_is_keyboard_3s_body_and_a_body_without_one_refuses() -> None:
    """KB3.0: R8's ruled 12 lives on `keyboard_3`'s keyboard body (its one home); a body that states no span (the
    two-voice keyboard, the canons' `keyboard_3_rh`) is refused by name, never defaulted (must reject)."""
    assert R8_HAND_SPAN == 12 == load_formation("keyboard_3").body("keyboard").hand_span
    for stem in ("keyboard_2", "keyboard_3_rh"):
        with pytest.raises(AssertionError, match="states no hand_span"):
            hand_span_of(formation=stem, body="keyboard")
