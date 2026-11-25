"""Write ONE window into the score (`docs/Tier3_Design/intrada/_readme.md` S6.2): the foundation's chord bass, then the
carrier's cell (and the part doubling it a third below), then the foundation's notes, then every other part
(`phrase_exchange_others`)."""
from __future__ import annotations

from fractions import Fraction

from composition_model.phrase_exchange_carrier import CarrierAsk, carrier_notes
from composition_model.phrase_exchange_grid import Window
from composition_model.phrase_exchange_others import write_others
from composition_model.phrase_exchange_pitch import bass_pc, degree_pc, pitches, scale_of, stepped
from composition_model.phrase_exchange_records import ExchangeRules
from composition_model.phrase_exchange_score import Note, Score

_THIRD_BELOW = (3, 9)               # semitones under the carrier a doubling part's chord tone may sit
_DIATONIC_THIRD = -2
_OCTAVE = 12
_PULL = 0.5                         # how hard a part is drawn back to its home register, per semitone away


def _bass(score: Score, w: Window) -> int:
    part = score.roles["foundation"]
    low, high = score.band(part)
    prev, home = score.last(part), score.centre(part)
    anchor = prev if prev is not None else home
    return min(pitches(frozenset({bass_pc(w.slot)}), low, high), key=lambda p: (abs(p - anchor) + _PULL * abs(p - home), p))


def _ask(score: Score, w: Window, nxt: Window | None, rules: ExchangeRules, part: int,
         bass: tuple[int | None, int | None]) -> CarrierAsk:
    low, high = score.band(part)
    last = frozenset({degree_pc(w.slot, w.row.top)}) if w.row.top else None
    if nxt is not None and nxt.cell and nxt.row.carrier == w.row.carrier and rules.cells[nxt.cell].steps[0] is None:
        last = w.slot.chord_pcs & nxt.slot.chord_pcs
    first = frozenset({bass_pc(w.slot)}) if part == score.roles["foundation"] else None
    return CarrierAsk(low=low, high=high, first=first, last=last, bass=bass, home=score.centre(part),
                      allowed=score.pitch_sets.get(part), next_chord=nxt.slot.chord_pcs if nxt is not None else None)


def _tie(score: Score, part: int, w: Window, length: Fraction) -> None:
    held = score.last(part)
    assert held is not None and held % _OCTAVE in w.slot.chord_pcs, f"window {w.start}: the tie holds no chord tone"  # lawcheck: L028 pitch-class fold
    assert score.extend(part, at=w.start, length=length, pitch=held), f"window {w.start}: part {part} has no note to tie"


def _carry(score: Score, w: Window, nxt: Window | None, rules: ExchangeRules, bass: int | None) -> list[Note]:
    part = score.roles[w.row.carrier]
    foundation = score.roles["foundation"]
    pair = (None, None) if part == foundation or bass is None else (score.last(foundation), bass)
    cell = rules.cells[w.cell]
    tie, notes = carrier_notes(slot=w.slot, cell=cell, unit=rules.unit, prev=score.last(part),
                               centre=score.centre(part), ask=_ask(score, w, nxt, rules, part, pair))
    first = cell.weights[0] * rules.unit
    if tie:
        _tie(score, part, w, first)
    for note in notes:
        score.add(part, note)
    if w.row.third:
        _third(score, w, notes, tie=tie, first=first)
    return notes


def _third(score: Score, w: Window, notes: list[Note], *, tie: bool, first: Fraction) -> None:
    part = score.roles[w.row.third]
    low, high = score.band(part)
    if tie:
        _tie(score, part, w, first)
    for onset, length, pitch in notes:
        under = [p for p in pitches(w.slot.chord_pcs, low, high) if _THIRD_BELOW[0] <= pitch - p <= _THIRD_BELOW[1]]
        target = max(under) if onset == w.start and under else stepped(pitch, _DIATONIC_THIRD, scale_of(w.slot))
        assert low <= target <= high, f"part {part} cannot double MIDI {pitch} a third below inside {low}..{high}"
        score.add(part, (onset, length, target))


def _foundation(score: Score, w: Window, notes: list[Note], bass: int) -> None:
    part = score.roles["foundation"]
    struck = [o for o, _, p in notes if o > w.start and p % _OCTAVE in w.slot.chord_pcs]  # lawcheck: L028 pitch-class fold
    times = [w.start, *(struck if w.row.bass == "follow" else [])]
    for t, end in zip(times, [*times[1:], w.end], strict=True):
        if t > w.start or not score.extend(part, at=t, length=end - t, pitch=bass):
            score.add(part, (t, end - t, bass))


def write_window(score: Score, w: Window, nxt: Window | None, rules: ExchangeRules) -> None:
    foundation = score.roles["foundation"]
    bass = None if w.row.bass in ("carry", "rest") else _bass(score, w)
    notes = _carry(score, w, nxt, rules, bass) if w.row.carrier else []
    if w.row.bass == "rest":
        score.silence(foundation)
    elif bass is not None:
        _foundation(score, w, notes, bass)
    write_others(score, w, notes)
