"""The global left-hand seat (operator ruling 2026-09-16, "yes", generalising the unified harpsichord seat of
2026-07-12): every keyboard body's bass voice sits ``keyboard_bass_seat_db`` under its other voices, so the
plucked or piped low strings do not dominate. docs/Tier4_Specs/render_mix.md section 5.3. The number is DATA
(``data/humanisation/balance.yaml``, operator ruling 2026-09-18), not a constant here.

The class is the register spread's (``mix.consort_stereo``): a KEYBOARD body (``is_keyboard``) of two or more
voices. Its bass is the LAST sounding part of the body's order (``BodySpec.order``, the formation's; the parts
core's K9b), the foundation part its consort row puts on the left hand -- never a position in the file and
never a register read. The rule OWNS every seat of such a body, so an authored
``level_db`` on any of its voices is refused (it would count the seat twice, or break "under its other
voices"). Every other voice keeps its authored ``level_db``, unity when none: a single-actuator body (the
harp) is not a keyboard, and its seat stays a per-instrument choice. The accompaniment rule
(``mix.consort_accompaniment``) stacks on top of these seats.
"""
from mix.balance_house import load_house_balance
from mix.consort_descriptor import Consort, ConsortVoice
from mix.consort_stereo import is_keyboard

_UNITY_DB: float = 0.0


def seated_levels(consort: Consort, bodies: tuple[tuple[int, ...], ...]) -> tuple[float, ...]:
    """Every voice's static seat before any accompaniment step, voice-index-ordered. *bodies* are
    ``mix.consort_stereo.consort_bodies``': each body's sounding parts in its order, so its last is the seat."""
    bass_db: float = load_house_balance().keyboard_bass_seat_db
    levels: list[float] = [_UNITY_DB if v.level_db is None else v.level_db for v in consort.voices]
    for body in bodies:
        if not is_keyboard(consort, body) or len(body) == 1:
            continue
        for seat in body:
            _assert_unauthored(consort, seat, bass_db)
            levels[seat] = _UNITY_DB
        levels[body[-1]] = bass_db
    return tuple(levels)


def _assert_unauthored(consort: Consort, seat: int, bass_db: float) -> None:
    voice: ConsortVoice = consort.voices[seat]
    assert voice.level_db is None, (
        f"consort {consort.name!r} voice {seat} authors `level_db: {voice.level_db}` on a hand of the "
        f"keyboard {voice.instrument!r}, whose seats the global left-hand rule derives (its bass "
        f"{bass_db} dB under its other voices; data/humanisation/balance.yaml, render_mix.md section "
        f"5.3); delete the key")
