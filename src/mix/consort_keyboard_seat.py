"""The global left-hand seat (operator ruling 2026-09-16, "yes", generalising the unified harpsichord seat of
2026-07-12): every keyboard body's bass voice sits ``_BASS_UNDER_DB`` under its other voices, so the plucked
or piped low strings do not dominate. docs/Tier4_Specs/render_mix.md section 5.3.

The class is the register spread's (``mix.consort_stereo``): a KEYBOARD body (``is_keyboard``) of two or more
voices. Its bass is the body's lowest register seat, the seat ``driver_scoring.keyboard_scoring`` gives the
left hand -- never a position in the file. The rule OWNS every seat of such a body, so an authored
``level_db`` on any of its voices is refused (it would count the seat twice, or break "under its other
voices"). Every other voice keeps its authored ``level_db``, unity when none: a single-actuator body (the
harp) is not a keyboard, and its seat stays a per-instrument choice. The accompaniment rule
(``mix.consort_accompaniment``) stacks on top of these seats.
"""
from mix.consort_descriptor import Consort, ConsortVoice
from mix.consort_stereo import is_keyboard

_BASS_UNDER_DB: float = -3.0
_UNITY_DB: float = 0.0


def seated_levels(consort: Consort, bodies: tuple[tuple[int, ...], ...]) -> tuple[float, ...]:
    """Every voice's static seat before any accompaniment step, voice-index-ordered."""
    levels: list[float] = [_UNITY_DB if v.level_db is None else v.level_db for v in consort.voices]
    for body in bodies:
        if not is_keyboard(consort, body) or len(body) == 1:
            continue
        for seat in body:
            _assert_unauthored(consort, seat)
            levels[seat] = _UNITY_DB
        levels[body[-1]] = _BASS_UNDER_DB
    return tuple(levels)


def _assert_unauthored(consort: Consort, seat: int) -> None:
    voice: ConsortVoice = consort.voices[seat]
    assert voice.level_db is None, (
        f"consort {consort.name!r} voice {seat} authors `level_db: {voice.level_db}` on a hand of the "
        f"keyboard {voice.instrument!r}, whose seats the global left-hand rule derives (its bass "
        f"{_BASS_UNDER_DB} dB under its other voices; mix/consort_keyboard_seat.py, render_mix.md section "
        f"5.3); delete the key")
