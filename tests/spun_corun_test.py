"""realizer.spun_corun: the co-runner's notes in one chord window, by the runner's own builder (design S3.6). A
hand-stamped one-bar keyboard span in C major, 4/4: the runner v0 above, the co-runner v1 seated at C3 (position 21).

- every statement opens on the window's root at its seat (C3);
- MUST REJECT (design S5): a rosalia march (a develop span's co-run states its derivation in place: the same notes as
  on a state span, where the runner's own builder marches); a walk bar at the running value (every duration doubled);
  a note past its limit (the builder stops at a breath's approach); a span that is not elaborate (no walk to take).
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import GestureCell
from common.testing.dto_builders import a_figuration_spec, a_slot, a_textured
from common.testing.scoring_builders import a_keyboard_scoring
from realizer.spun_bar import bar_fig_notes
from realizer.spun_corun import corun_window_notes
from realizer.spun_window import SpanFrame, span_frame
from register.chord_window import ChordWindow

_S = Fraction(1, 16)
_HEAD = GestureCell(intervals=(-4, 1, 1, 1, -4), durations=(_S,) * 6)
_INV = GestureCell(intervals=(4, -1, -1, -1, 4), durations=(_S,) * 6)
_BAR = (Fraction(0), Fraction(1))
_WINDOWS = (ChordWindow(win_start=Fraction(0), win_end=Fraction(1), slot=a_slot()),)
_C3 = 21


def _frame(*, develop: str | None = None, elaborate: bool = True) -> SpanFrame:
    scoring = a_keyboard_scoring(voice_count=2)
    spec = replace(a_figuration_spec(bars=1, lead_part=0), spun_cell=_HEAD, figure_family="spun_dialogue",
                   elaborate=elaborate, relief_bars=frozenset(), spun_develop=develop)
    return span_frame(spec=a_textured(spec=spec, scoring=scoring), scoring=scoring, metre=(4, 4), opens_on_root=False)


def _notes(frame: SpanFrame, *, walk: frozenset[int] = frozenset(), limit: Fraction = Fraction(1)):
    return corun_window_notes(frame=frame, bar=1, bar_span=_BAR, windows=_WINDOWS, w=0, cell=_INV, seats=(_C3,),
                              walk=walk, limit=limit)


def check_the_co_run_opens_on_its_root_at_its_seat() -> None:
    notes = _notes(_frame())
    assert notes and notes[0][0] == 0 and notes[0][2] == 48, f"the window's root C3 opens the co-run: {notes[:2]}"
    assert all(d == _S for _o, d, _m, _g in notes), "a running bar keeps the cell's value"


def check_a_develop_span_never_marches_a_rosalia() -> None:
    develop, state = _frame(develop="descend"), _frame()
    assert _notes(develop) == _notes(state)
    marched = bar_fig_notes(
        spec=develop.spec, cell=_INV, fig_base=_C3, up=4, down=0, fig_inst=develop.sup_inst, bar=1, bar_start=_BAR[0],
        bar_end=_BAR[1], metre=(4, 4), pos_midi=develop.pos_midi, opening_offset=0, figure_below=True,
        slot=_WINDOWS[0].slot)
    assert marched != _notes(state), "the fixture is falsifiable: the runner's builder marches on a develop span"


def check_a_walk_bar_doubles_every_duration() -> None:
    walk = _notes(_frame(), walk=frozenset({1}))
    assert walk and all(d == 2 * _S for _o, d, _m, _g in walk), walk


def check_the_notes_stop_at_the_limit() -> None:
    cut = _notes(_frame(), limit=Fraction(1, 2))
    assert cut and all(o + d <= Fraction(1, 2) for o, d, _m, _g in cut)
    with pytest.raises(AssertionError, match="a limit inside the bar"):
        _notes(_frame(), limit=Fraction(3, 2))


def check_a_span_that_is_not_elaborate_is_refused() -> None:
    with pytest.raises(AssertionError, match="walks by the relief rhythm"):
        _notes(_frame(elaborate=False))
