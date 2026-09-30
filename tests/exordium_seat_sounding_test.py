# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The exposition seats a line as it SOUNDS, its own alteration included (exordium_octave, exordium_safe_octave):
the answer and its transported countersubject carry the answer key's accidentals (#0436), so a line whose natural
top sits on the compass ceiling and whose alteration raises it sounds over the compass there -- inventions C/1008
and Am/1001 (2026-09-30) sounded F-sharp 6 over the harpsichord's F6. Properties only (E008)."""
from fractions import Fraction

from exordium.exordium_octave import _exposition_octaves
from exordium.exordium_safe_octave import _find_safe_octave

_KEY: str = "C"
_HARPSICHORD: tuple[int, int] = (29, 89)            # F1-F6
_DEGREES: list[int] = [2, 3, 4]                     # D E F, rising to F6 when opened at octave 6
_LEVELS: list[int] = [0, 1, 2]
_DURATIONS: list[Fraction] = [Fraction(1, 8)] * 3
_RAISED_TOP: list[int] = [0, 0, 1]                  # the answer key's raise on the F


def check_a_raised_note_on_the_ceiling_is_not_a_seat() -> None:
    """MUST-REJECT: D6 E6 F6 seats at octave 6 inside F1-F6; with its F raised it sounds F-sharp 6, so octave 6 is
    no seat and the search takes octave 5. Nothing else differs, so the refusal is the alteration's."""
    common: dict = dict(degrees=_DEGREES, pitch_levels=_LEVELS, durations=_DURATIONS, other_events=[],
                        home_key=_KEY, default_octave=6, compass=_HARPSICHORD, events_above=[], events_below=[],
                        floor=_HARPSICHORD[0], ceiling=_HARPSICHORD[1])
    assert _find_safe_octave(**common, alteration=None) == 6
    assert _find_safe_octave(**common, alteration=_RAISED_TOP) == 5


def check_the_opening_octave_is_judged_as_it_sounds() -> None:
    """MUST-REJECT: the exposition's first voice may open at octave 6 while diatonic, never once its top is
    raised over the ceiling; the raise removes that octave and adds none."""
    kwargs: dict = dict(degrees=_DEGREES, pitch_levels=_LEVELS, home_key=_KEY, default_octave=6,
                        floor=_HARPSICHORD[0], ceiling=_HARPSICHORD[1], compass=_HARPSICHORD)
    natural: list[int] = _exposition_octaves(**kwargs, alteration=None)
    raised: list[int] = _exposition_octaves(**kwargs, alteration=_RAISED_TOP)
    assert 6 in natural and 6 not in raised and set(raised) < set(natural)
