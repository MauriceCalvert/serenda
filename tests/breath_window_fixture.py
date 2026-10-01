"""Hand-built fill-2 fixtures for the phrase-breath role-table tests (stage BR, the BR design's S5): a `BreathTouch` over
`tests/breath_runner_fixture`'s hand-written `PhraseBreath` of bar 2 (4/4, the felt beat a crotchet, the bar [1, 2)),
and a principal `SpunWindow` of that bar carrying it -- every geometry written out, never planned.

The breaths (`breath_runner_fixture.breath`): the full comma lands at 3/2 (P = 1, W = [3/2, 2)); the thinning comma
arrives at 5/4 and lands at 3/2 (P = 1); the plain landing at 3/2 in a tonic bar (P = 1, W = [1, 2)); every release
at 15/8. The windows are C major, the runner part 0, the principal part 1 seated at *base_pos* (positions: 21 is C3,
25 G3, 35 C5, 39 G5).
"""
from fractions import Fraction

from common.constants_breath import (
    BREATH_CARRIER_PRINCIPAL,
    BREATH_CARRIER_RUNNER,
    BREATH_MEMBER_ROOT,
    BREATH_MEMBER_THIRD,
    BREATH_MODE_APPROACH,
    BREATH_MODE_HOLD,
    BREATH_MODE_LANDS_AT_P,
)
from common.domain import Note
from common.domain_breath import BreathTouch
from common.domain_line_plan import RawNote
from realizer.spun_request import SpunWindow
from tests import breath_runner_fixture as fx
from tests.spun_window_fixture import a_spun_window

QUAVER: Fraction = Fraction(1, 8)
BAR: tuple[Fraction, Fraction] = (Fraction(1), Fraction(2))
COMMA, THINNING, PLAIN = fx.COMMA, fx.THINNING, fx.PLAIN
# Lower-principal seats (the runner above) and upper-principal seats (the runner below), C major.
C3, G3, C5, G5 = 21, 25, 35, 39


def a_touch(*, kind: str, mode: str = BREATH_MODE_APPROACH, rhythm: tuple[Fraction, ...] = (QUAVER,)) -> BreathTouch:
    """Bar 2's breath of *kind* as fill 1 resolved it: the runner walking the approach (*mode* approach), holding the
    comma's dominant (hold) or landing at P (lands_at_p); the principal carries where the runner does not walk."""
    breath = fx.breath(kind=kind)
    member: int = BREATH_MEMBER_ROOT if kind == COMMA or mode == BREATH_MODE_HOLD else BREATH_MEMBER_THIRD
    carrier: str = BREATH_CARRIER_RUNNER if mode == BREATH_MODE_APPROACH else BREATH_CARRIER_PRINCIPAL
    return BreathTouch(breath=breath, runner_mode=mode, carrier=carrier, runner_member=member,
                       approach_rhythm=rhythm, continuation_rhythm=rhythm if kind == THINNING else None,
                       slowed=False, opening=BREATH_MEMBER_ROOT if mode == BREATH_MODE_HOLD else member)


def a_breath_window(*, touch: BreathTouch | None, runner_above: bool, base_pos: int,
                    bounds: tuple[Fraction, Fraction] = BAR, runner_notes: tuple[RawNote, ...] | None = None,
                    prev_second: tuple[Note, ...] = (), prev_runner: tuple[Note, ...] = (),
                    compass: tuple[int, int] = (29, 89)) -> SpunWindow:
    """A principal window of bar 2 over *bounds*, carrying *touch*; its clearance far on the runner's side, so every
    position of the compass is on the principal's own side. Its runner notes default to one C held over the window
    (C6 above the principal, C2 below it)."""
    if runner_notes is None:
        runner_notes = ((bounds[0], bounds[1] - bounds[0], 84 if runner_above else 36, 1),)
    return a_spun_window(runner_notes=runner_notes, base_pos=base_pos, runner_above=runner_above, compass=compass,
                         clear_midi=127 if runner_above else 0, bounds=bounds, bar_span=BAR, key=(2, 0),
                         prev_second=prev_second, prev_runner=prev_runner, breath=touch)


def a_note(*, onset: Fraction, pitch: int, duration: Fraction = QUAVER, voice: int = 1) -> Note:
    """One seed note (a part's last note before the window)."""
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


LANDS_AT_P: str = BREATH_MODE_LANDS_AT_P
HOLDS: str = BREATH_MODE_HOLD
