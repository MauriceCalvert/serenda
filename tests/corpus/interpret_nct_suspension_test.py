"""Falsifiable tests for tVertical-based suspension detection (Tier 2, T3, R015, E007).

An upper line's C5 held from beat 1-and across the half-bar strong beat, where the lower line moves
and the pair sounds a dissonance, resolving DOWN a step to B4 -- a textbook suspension. Each reject
fixture removes exactly one requirement (resolves up / consonant / weak beat / unprepared /
doubtful length) and the note must then NOT be a suspension.

Re-keyed with the port: rows are `DecoNote`, lines are ACTUATORS, `tVertical` gives
`actuator_hi`/`actuator_lo`, and the strong-beat test reads the note's OWN stored `beat_strength`
rather than recomputing a bar position -- recomputing is what produced #0214 one tier down.
"""
from __future__ import annotations

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_nct_suspension import suspensions

_HI, _LO = 1, 2


def _n(note_id: int, actuator: int, midi: int, offset: float, duration: float,
       beat_strength: float, *, doubt: int = 0) -> DecoNote:
    return DecoNote(note_id=note_id, actuator=actuator, midi=midi, offset=offset,
                    duration=duration, duration_doubt=doubt, bar=1, beat=1.0,
                    mel_interval=None, leap_or_step=None, contour=None, mel_doubt=0,
                    beat_strength=beat_strength, on_beat=1, degree=1, inflection=0,
                    pitch_class=midi % 12)


# hi: C5 held 0.25 -> 0.75 across the strong half-bar (0.5), resolving to B4. lo: the mover.
_SUS = _n(1, _HI, 72, 0.25, 0.5, 0.5)
_RES = _n(2, _HI, 71, 0.75, 0.25, 0.5)
_PREP = _n(3, _LO, 50, 0.0, 0.5, 1.0)
_MOVE = _n(4, _LO, 52, 0.5, 0.5, 0.75)          # struck ON the strong half-bar
_NOTES = [_SUS, _RES, _PREP, _MOVE]
_DEP = {1: -1, 2: None, 3: 2, 4: None}          # the suspension resolves down a step
_DISS = [(0.5, _HI, _LO, "dissonant")]          # dissonant on the strong half-bar


def check_a_held_suspension_is_detected() -> None:
    assert suspensions(_NOTES, _DISS, _DEP) == {1}


def check_reject_resolves_up() -> None:
    assert suspensions(_NOTES, _DISS, {**_DEP, 1: 1}) == set()


def check_reject_consonant() -> None:
    assert suspensions(_NOTES, [(0.5, _HI, _LO, "imperfect")], _DEP) == set()


def check_reject_weak_beat() -> None:
    """The same dissonance where nothing struck there carries a strong weight is not a
    suspension arrival."""
    weak = [_SUS, _RES, _PREP, _n(4, _LO, 52, 0.5, 0.5, 0.25)]
    assert suspensions(weak, _DISS, _DEP) == set()


def check_reject_unprepared_attack() -> None:
    """The line attacks ON the strong beat at a different pitch from its predecessor -- so it is a
    leaned-on dissonance (an appoggiatura), not a prepared suspension."""
    attack = _n(1, _HI, 72, 0.5, 0.25, 0.75)
    before = _n(5, _HI, 60, 0.0, 0.5, 1.0)                      # a different pitch before it
    assert suspensions([before, attack, _RES, _PREP, _MOVE], _DISS,
                       {**_DEP, 5: 12}) == set()


def check_reject_a_doubtful_held_length() -> None:
    """REJECT: 'held over the dissonance' claimed on a length the corpus flagged. The stored
    duration is then an inter-onset truncation, so the note cannot be shown to have been held."""
    doubted = [_n(1, _HI, 72, 0.25, 0.5, 0.5, doubt=1), _RES, _PREP, _MOVE]
    assert suspensions(doubted, _DISS, _DEP) == set()


def check_reject_a_movement_with_no_metre() -> None:
    """REJECT: no metre, so no strong beat. Every `beat_strength` is NULL and no dissonance can be
    a suspension arrival -- rather than every dissonance becoming one."""
    metreless = [DecoNote(note_id=n.note_id, actuator=n.actuator, midi=n.midi, offset=n.offset,
                          duration=n.duration, duration_doubt=0, bar=None, beat=None,
                          mel_interval=None, leap_or_step=None, contour=None, mel_doubt=0,
                          beat_strength=None, on_beat=None, degree=None, inflection=None,
                          pitch_class=n.pitch_class) for n in _NOTES]
    assert suspensions(metreless, _DISS, _DEP) == set()


def check_verticals_carry_integer_actuators(tmp_path) -> None:
    """REJECT the type seam that silently zeroed the pass.

    `suspensions` indexes its streams by `DecoNote.actuator`, an INT. `interpret_roles`
    reads the pair out of `tVertical` and used to `str()` both columns -- correct while the
    stream was a '<track>:<channel>' label, and silently wrong after the re-key: a string
    key matches no int key, every candidate list comes back empty, and the pass reports
    ZERO suspensions over the whole corpus without raising anything.

    That is the failure this checks. Nothing else could: the unit checks above pass ints in
    directly, so they stay green while the real caller hands over strings. Measured on the
    full build the day it was caught -- 1,987,312 notes, 0 suspensions.
    """
    from corpus.tools.canonical.interpret_roles import _verticals
    from certify_fixture import build_decorated
    conn, _db, _sources = build_decorated(tmp_path)
    rows = _verticals(conn, 1)
    assert rows, "the decorated fixture produced no verticals to type-check"
    assert all(isinstance(hi, int) and isinstance(lo, int) for _o, hi, lo, _c in rows), (
        f"tVertical actuators must reach `suspensions` as ints, got "
        f"{[(type(hi).__name__, type(lo).__name__) for _o, hi, lo, _c in rows[:3]]}")
