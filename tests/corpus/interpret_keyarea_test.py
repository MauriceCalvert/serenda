"""Falsifiable tests for the key-area detector's S4 rules (dcml_programme.md S4, E007).

A change of key is kept only if the new area SOUNDS it -- what its key adds over the key in force,
or, where it adds nothing, the old key's own notes falling silent -- and lasts two bars; anything
else is a tonicisation folded into the key around it. Each rule is shown to fold the case it must
fold AND to keep the case it must keep: a rule that folded everything would pass the first half.
"""
from __future__ import annotations

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_keyarea import KeyArea, _bar_key
from corpus.tools.canonical.interpret_keyarea_detect import absorb_short, confirm, key_areas

_C, _CS, _D, _E, _F, _FS, _G, _GS, _A, _B = 0, 1, 2, 4, 5, 6, 7, 8, 9, 11
# Duration-weighted bar contents: tonic, third and fifth heavy, the rest of the scale light.
_C_MAJOR_BAR = {_C: 1.0, _E: 0.5, _G: 0.75, _D: 0.25, _F: 0.25, _A: 0.25, _B: 0.25}
_DOMINANT_BAR = {_G: 1.0, _B: 0.5, _D: 0.75, _A: 0.25, _C: 0.25, _E: 0.25}     # V, no F#
_G_MAJOR_BAR = {**_DOMINANT_BAR, _FS: 0.25}                                     # F# is 7%


def _bar_notes(bar: int, content: dict[int, float]) -> list[DecoNote]:
    out, t = [], float(bar - 1)
    for pc, dur in content.items():
        out.append(DecoNote(note_id=bar * 100 + pc, actuator=1, midi=60 + pc, offset=t,
                            duration=dur, duration_doubt=0, bar=bar, beat=1.0, mel_interval=None,
                            leap_or_step=None, contour=None, mel_doubt=0, beat_strength=1.0,
                            on_beat=1, degree=None, inflection=None, pitch_class=pc))
        t += dur / 4
    return out


def _piece(*sections: tuple[dict[int, float], int]) -> tuple[list[DecoNote], dict]:
    notes, bar = [], 1
    for content, count in sections:
        for _ in range(count):
            notes += _bar_notes(bar, content)
            bar += 1
    weights: dict[int, list[float]] = {}
    for n in notes:
        weights.setdefault(n.bar, [0.0] * 12)[n.midi % 12] += n.duration
    return notes, weights


def _area(lo: int, hi: int, key: str) -> KeyArea:
    return KeyArea(lo, hi, key, key.split()[1], 0.5)


def check_a_dominant_prolongation_with_no_new_accidental_stays_home() -> None:
    notes, weights = _piece((_C_MAJOR_BAR, 6), (_DOMINANT_BAR, 8))
    assert _bar_key(11, weights)[0] == _G, "fixture: the profile window must read G here"
    assert [a.key for a in key_areas(notes)] == ["C major"]


def check_a_modulation_that_sounds_its_new_note_is_kept() -> None:
    notes, _weights = _piece((_C_MAJOR_BAR, 6), (_G_MAJOR_BAR, 8))
    assert [a.key for a in key_areas(notes)] == ["C major", "G major"]


def check_a_minor_key_sounds_its_raised_seventh_without_leaving() -> None:
    # A minor -> E major adds C# and D#: G# alone (A minor's own leading tone) confirms nothing.
    held, area = _area(1, 4, "A minor"), _area(5, 8, "E major")
    leading_only = {b: [0.0] * 12 for b in range(1, 9)}
    for b in range(5, 9):
        leading_only[b][_E], leading_only[b][_GS], leading_only[b][_B] = 1.0, 0.5, 0.5
    assert confirm([held, area], leading_only) == [_area(1, 8, "A minor")]
    sounding = {b: list(v) for b, v in leading_only.items()}
    for b in range(5, 9):
        sounding[b][_CS] = 0.25
    assert [a.key for a in confirm([held, area], sounding)] == ["A minor", "E major"]


def check_the_relative_major_needs_the_old_leading_tone_silent() -> None:
    # A minor -> C major adds nothing; it stands only once A minor's G# (and F#) fall silent.
    held, area = _area(1, 4, "A minor"), _area(5, 8, "C major")
    plain = {b: [0.0] * 12 for b in range(1, 9)}
    for b in range(5, 9):
        plain[b][_C], plain[b][_E], plain[b][_G] = 1.0, 0.5, 0.5
    assert [a.key for a in confirm([held, area], plain)] == ["A minor", "C major"]
    leading = {b: list(v) for b, v in plain.items()}
    for b in range(5, 9):
        leading[b][_GS] = 0.25
    assert confirm([held, area], leading) == [_area(1, 8, "A minor")]


def check_a_one_bar_area_is_a_tonicisation() -> None:
    areas = [_area(1, 4, "C major"), _area(5, 5, "D minor"), _area(6, 9, "C major"),
             _area(10, 13, "G major")]
    assert absorb_short(areas) == [_area(1, 9, "C major"), _area(10, 13, "G major")]
    # the opening area is never folded, whatever its length
    assert absorb_short([_area(1, 1, "C major"), _area(2, 5, "G major")]) == [
        _area(1, 1, "C major"), _area(2, 5, "G major")]
