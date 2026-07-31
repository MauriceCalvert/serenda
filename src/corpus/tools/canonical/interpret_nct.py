"""Non-chord-tone role classification (Tier 2, T3). Pure + deterministic.

Ported from the retired `analysis/interpret/nct.py`, unchanged: its inputs are intervals, a
metric weight and three booleans, none of which the re-keying touches.

Given a note's harmonic membership (is it a chord tone of the span it sits in?), its
melodic approach/departure intervals (directed semitones), its metric weight, and its
neighbours' chord membership, ``classify`` assigns one of the eight roles with a
confidence. R015 -- a dissonance leapt TO or left BY leap is a fault -- is exposed as a
filter (``r015_flagged``) over the labelled notes, NOT as a role: appoggiatura, escape
and free dissonances all still get flagged, while the pedal exemption is honoured.
"""
from __future__ import annotations

from dataclasses import dataclass

_STEP = 2       # <= a whole tone is a step (matches decorate_line._STEP)
_STRONG = 0.75  # beat_strength at/above which the beat is metrically strong
# Every role `classify` can return -- the certify field rule is built from this set, so a new
# role must be declared here to pass the gate rather than slipping through it.
ROLES: frozenset[str] = frozenset({"chord", "pedal", "suspension", "anticipation", "passing",
                                   "neighbour", "appoggiatura", "escape"})


@dataclass(frozen=True)
class NoteRole:
    role: str
    confidence: float


def _is_step(iv: int | None) -> bool:
    return iv is not None and 0 < abs(iv) <= _STEP


def _is_leap(iv: int | None) -> bool:
    return iv is not None and abs(iv) > _STEP


def _same_dir(a: int, d: int) -> bool:
    return (a > 0) == (d > 0)


def classify(is_chord: bool, approach: int | None, departure: int | None,
             beat_strength: float, prev_chord: bool, next_chord: bool,
             is_pedal: bool) -> NoteRole:
    """One (role, confidence) for a note. ``approach`` = directed semitones FROM the
    previous same-voice note; ``departure`` = TO the next (the Tier-1 ``mel_interval``)."""
    if is_chord:
        return NoteRole("chord", 0.9)
    if is_pedal:
        return NoteRole("pedal", 0.5)
    strong = beat_strength >= _STRONG
    a_step, d_step = _is_step(approach), _is_step(departure)
    if approach == 0 and strong and departure in (-1, -2) and prev_chord:
        return NoteRole("suspension", 0.8)          # prepared, strong, resolves down
    if departure == 0 and not strong and next_chord:
        return NoteRole("anticipation", 0.7)        # departs to the next chord tone
    if a_step and d_step:                           # step in AND step out
        if _same_dir(approach, departure):
            return NoteRole("passing", 0.85)
        return NoteRole("neighbour", 0.85 if approach == -departure else 0.6)
    if _is_leap(approach) and d_step:
        return NoteRole("appoggiatura", 0.7 if strong else 0.5)
    if a_step and _is_leap(departure):
        return NoteRole("escape", 0.6)
    # residual: a free dissonance (leapt to AND from, or an unpaired edge) -- the R015
    # anomaly. Labelled by its approach so the role stays honest; low confidence.
    return NoteRole("appoggiatura" if _is_leap(approach) else "passing", 0.2)


def r015_flagged(role: str, approach: int | None, departure: int | None) -> bool:
    """True when a non-chord tone (dissonance) is leapt TO or leapt AWAY from -- the
    R015 dissonance-treatment fault, used as a filter over the labelled notes. ``chord``
    (consonant) and ``pedal`` (R015 pedal exemption) are never flagged."""
    if role in ("chord", "pedal"):
        return False
    return _is_leap(approach) or _is_leap(departure)
