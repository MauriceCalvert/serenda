"""playability.playability_inner_seat: the inner seat's reach is the instrument's own, every hand at R8's span.

Falsifiers first (E007). Every instrument file is read: a keyboard (two or more actuators, every one a `span`
hand -- the keyboard test `mix.consort_stereo.is_keyboard` reads) gets its own reach with only the span changed --
derived from the file, never a literal (L017) -- and every other instrument is refused by name, the harp's lone
`span` actuator (its two hands' whole spread) among them, and a one-hand keyboard built as a fixture. The R8 span
is shown load-bearing: a stretch R8 admits and the file's own span refuses, so a reach that kept the file's span
(or any span but R8's) fails.
"""
import dataclasses
from pathlib import Path

import pytest
import yaml

from common.constants import INSTRUMENTS_DIR
from common.constants_texture import R8_HAND_SPAN
from playability import playability_inner_seat
from playability.playability_inner_seat import inner_seat_reach
from playability.playability_schema_loader import load_instrument_reach

_HAND = "span"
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
def check_a_keyboard_s_inner_seat_reach_is_its_own_at_r8(instrument: str) -> None:
    own = _REACHES[instrument]
    inner = inner_seat_reach(instrument=instrument)
    assert {a.span for a in inner.actuators} == {R8_HAND_SPAN}
    assert inner == dataclasses.replace(
        own, actuators=tuple(dataclasses.replace(a, span=R8_HAND_SPAN) for a in own.actuators))


@pytest.mark.parametrize("instrument", _OTHERS)
def check_an_instrument_that_is_not_a_keyboard_is_refused(instrument: str) -> None:
    with pytest.raises(AssertionError, match="keyboard hand"):
        inner_seat_reach(instrument=instrument)


def check_a_one_hand_keyboard_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Must reject: one `span` actuator is not a keyboard's hands, whatever its span. Built from the harpsichord's
    own file with its left hand dropped, so the refusal is the actuator count and nothing else."""
    raw = yaml.safe_load((INSTRUMENTS_DIR / "harpsichord.yaml").read_text(encoding="utf-8"))
    raw["actuators"] = raw["actuators"][:1]
    raw["name"] = "one_hand"   # an instrument file's name is its stem
    (tmp_path / "one_hand.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(playability_inner_seat, "INSTRUMENTS_DIR", tmp_path)
    assert [a.method for a in load_instrument_reach(tmp_path / "one_hand.yaml").actuators] == [_HAND]
    with pytest.raises(AssertionError, match="keyboard hand"):
        inner_seat_reach(instrument="one_hand")


@pytest.mark.parametrize("instrument", _NARROWER_THAN_R8)
def check_a_hand_holds_the_r8_stretch_its_file_span_refuses(instrument: str) -> None:
    """Must reject: the file's own (narrower) span on the inner seat. The R8 stretch -- the hand's lowest key to
    that key plus R8_HAND_SPAN -- is held by the inner seat's hand and refused by the file's."""
    own = _REACHES[instrument]
    for file_hand, seat_hand in zip(own.actuators, inner_seat_reach(instrument=instrument).actuators, strict=True):
        stretch = (file_hand.lo, file_hand.lo + R8_HAND_SPAN)
        assert stretch[1] <= file_hand.hi, f"{instrument} {file_hand.name}: the stretch leaves the hand's range"
        assert seat_hand.can_hold(stretch)
        assert file_hand.span is not None and file_hand.can_hold(stretch) == (file_hand.span >= R8_HAND_SPAN)
