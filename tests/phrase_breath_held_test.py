"""planner.phrase_breath_held: what a phrase breath holds (the BR design's S4.2, S5.3).

- `continue_hold`: a hold struck at P whose part's previous note in the same window ends at P on the hold's pitch
  CONTINUES it as one RawNote from that note's onset; another pitch, a gap before P, or no note before it in the window
  leaves the notes untouched -- must reject a hold re-strike written;
- `held_layers`: every layer the role table names a fixed point is held; at a plain breath the LOWER part's onset just
  before its landing in the same window is held too; an upper part's, another window's, or a comma's is not.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants_breath import BREATH_CARRIER_RUNNER, BREATH_MODE_APPROACH
from common.domain_breath import BreathTouch
from planner.line_kernel import Layer
from planner.line_kernel_types import Place
from planner.phrase_breath_held import continue_hold, held_layers
from tests import breath_runner_fixture as fx

_P = Fraction(1)
_Q = Fraction(1, 8)


def check_a_hold_on_its_parts_sounding_pitch_continues_that_note() -> None:
    """The bass's G2 from 7/8 to P, then the hold G2 from P: one G2 from 7/8. Must reject the re-strike: no note is
    struck at P on the pitch sounding into it."""
    notes = ((Fraction(3, 4), _Q, 45, 6), (Fraction(7, 8), _Q, 43, 5), (_P, Fraction(1, 2), 43, 5))
    got = continue_hold(notes, _P)
    assert got == ((Fraction(3, 4), _Q, 45, 6), (Fraction(7, 8), _Q + Fraction(1, 2), 43, 5))
    assert not any(o == _P for o, _d, _m, _g in got)


def check_another_pitch_a_gap_or_no_earlier_note_leaves_the_hold_struck() -> None:
    other = ((Fraction(7, 8), _Q, 45, 6), (_P, Fraction(1, 2), 43, 5))
    gap = ((Fraction(3, 4), _Q, 43, 5), (_P, Fraction(1, 2), 43, 5))
    first = ((_P, Fraction(1, 2), 43, 5), (Fraction(3, 2), Fraction(3, 8), 48, 1))
    assert continue_hold(other, _P) == other and continue_hold(gap, _P) == gap and continue_hold(first, _P) == first


@dataclass(frozen=True)
class _Window:
    """The two facts `held_layers` reads off a SpunWindow: its breath and whether its runner sounds above it."""
    breath: BreathTouch | None
    runner_above: bool


def _touch(kind: str) -> BreathTouch:
    breath = fx.breath(kind=kind)
    return BreathTouch(breath=breath, runner_mode=BREATH_MODE_APPROACH, carrier=BREATH_CARRIER_RUNNER,
                       runner_member=0 if kind == fx.COMMA else 2, approach_rhythm=(_Q,),
                       continuation_rhythm=(_Q,) if kind == fx.THINNING else None, slowed=False, opening=2)


def _layers(window: _Window, onsets: tuple[Fraction, ...], *, other: _Window | None = None) -> tuple[Layer, ...]:
    """One layer per onset in *window* (the first in *other* where given), G's picks arbitrary."""
    return tuple(Layer(adapter=None, window=other if other is not None and i == 0 else window, onset=o,
                       place=Place(part=1, bar=2, onset=o, end=o + _Q, window=(2, 0), quality=frozenset(),
                                   seventh=None),
                       pick=0, midi=48, sounds=None, spelling=None, state=None, rank=0, resets=False, held=False)
                 for i, o in enumerate(onsets))


_ONSETS = (Fraction(5, 4), Fraction(11, 8), Fraction(3, 2))


def _held(layers: tuple[Layer, ...], *, fixed: frozenset[Fraction]) -> list[bool]:
    got = held_layers(layers=layers, fixed=lambda layer: layer.onset in fixed,
                      lands=lambda layer: layer.onset == Fraction(3, 2))
    assert all(layer.breath == layer.held for layer in got), "a layer the breath holds says so (`Layer.breath`)"
    return [layer.held for layer in got]


def check_the_role_tables_fixed_points_are_held() -> None:
    upper = _Window(breath=_touch(fx.PLAIN), runner_above=False)
    assert _held(_layers(upper, _ONSETS), fixed=frozenset({Fraction(5, 4), Fraction(3, 2)})) == [True, False, True]


def check_a_lower_parts_onset_before_its_plain_landing_is_held() -> None:
    lower = _Window(breath=_touch(fx.PLAIN), runner_above=True)
    assert _held(_layers(lower, _ONSETS), fixed=frozenset({Fraction(3, 2)})) == [False, True, True]


def check_an_upper_part_another_window_or_a_comma_holds_no_onset_before_its_landing() -> None:
    upper = _Window(breath=_touch(fx.PLAIN), runner_above=False)
    comma = _Window(breath=_touch(fx.COMMA), runner_above=True)
    lower = _Window(breath=_touch(fx.PLAIN), runner_above=True)
    landing_only = frozenset({Fraction(3, 2)})
    assert _held(_layers(upper, _ONSETS), fixed=landing_only) == [False, False, True]
    assert _held(_layers(comma, _ONSETS), fixed=landing_only) == [False, False, True]
    two = _ONSETS[1:]
    assert _held(_layers(lower, two, other=_Window(breath=None, runner_above=True)), fixed=landing_only) == [
        False, True]
