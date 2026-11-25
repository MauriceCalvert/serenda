"""The CARRIER's notes in one window (`docs/Tier3_Design/intrada/_readme.md` S6.2): the cell's rhythm, each note the
diatonic step its cell names from the part's previous note, fitted to the window. A note on the window line is a
chord tone; an off-line note may be a passing or neighbour tone only where it moves by step into a chord tone of
the same cell or the next chord; the last note takes the clausula's degree or the tone a following tie needs. Left to right, the best
local choice, no backtracking (plan_execute.md)."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from composition_model.phrase_exchange_pitch import parallel, pitches, scale_of, stepped
from composition_model.phrase_exchange_records import Cell
from common.domain import HarmonicSlot

Note = tuple[Fraction, Fraction, int]
_REACH = 5                          # semitones either side of the stepped target a chord tone may sit
_PARALLEL_COST = 6
_STEP = 2                           # the widest step (in semitones) a passing or neighbour tone may take
_PULL = 0.25                        # the price per semitone of a chord tone away from the part's home register


@dataclass(frozen=True)
class CarrierAsk:
    """What the window asks of its carrier's notes beyond the cell."""
    low: int
    high: int
    first: frozenset[int] | None    # the pitch classes the first note must take (the bass's chord bass)
    last: frozenset[int] | None     # the pitch classes the last note must take (a clausula, a tie's common tone)
    bass: tuple[int | None, int | None]   # the foundation's previous and current pitch, for the parallel price
    home: int                       # the part's home register, which every choice is drawn back toward
    allowed: frozenset[int] | None
    next_chord: frozenset[int] | None     # the following window's chord, which a last passing tone must step into


def _chord_tone(*, target: int, prev: int | None, pcs: frozenset[int], ask: CarrierAsk) -> int:
    legal = [p for p in pitches(pcs, ask.low, ask.high) if ask.allowed is None or p in ask.allowed]
    near = [p for p in legal if abs(p - target) <= _REACH] or legal
    assert near, f"no pitch of {sorted(pcs)} inside {ask.low}..{ask.high}"
    return min(near, key=lambda p: (abs(p - target) + _PARALLEL_COST * parallel(prev, p, *ask.bass)
                                    + _PULL * abs(p - ask.home), p))


def _passes(*, prev: int | None, target: int, rest: tuple[int, ...], scale: tuple[int, ...], chord: frozenset[int],
            nxt: frozenset[int] | None) -> bool:
    """An off-chord tone approached by step, and the cell's following steps -- each a single step -- reach a chord
    tone (a passing chain through as many scale tones as a run takes), or the cell ends a step from the next chord."""
    if prev is None or not 0 < abs(target - prev) <= _STEP:
        return False
    pitch = target
    for step in rest:
        if abs(step) != 1:
            return False
        pitch = stepped(pitch, step, scale)
        if pitch % 12 in chord:  # lawcheck: L028 pitch-class fold
            return True
    return nxt is not None and any(stepped(pitch, s, scale) % 12 in nxt for s in (-1, 0, 1))  # lawcheck: L028 pitch-class fold


def carrier_notes(*, slot: HarmonicSlot, cell: Cell, unit: Fraction, prev: int | None, centre: int,
                  ask: CarrierAsk) -> tuple[bool, list[Note]]:
    """(whether the first note ties over from *prev*, the notes the window attacks)."""
    scale = scale_of(slot)
    onsets, clock = [], slot.start
    for weight in cell.weights:
        if weight > 0:
            onsets.append((clock, weight * unit))
        clock += abs(weight) * unit
    tie = cell.steps[0] is None
    notes: list[Note] = []
    last_pitch, turn = prev, 1
    for index, ((onset, length), step) in enumerate(zip(onsets, cell.steps, strict=True)):
        if index == 0 and tie:
            continue
        if last_pitch is None:
            target = centre
        else:
            target = stepped(last_pitch, step * turn, scale)
            if not ask.low <= target <= ask.high:  # a run meeting its band's edge turns, and stays turned
                turn = -turn
                target = stepped(last_pitch, step * turn, scale)
        final = index == len(onsets) - 1
        pcs = (ask.first if index == 0 and ask.first else ask.last if final and ask.last else slot.chord_pcs)
        rest = tuple(st * turn for st in cell.steps[index + 1:])
        if (onset > slot.start and target % 12 not in pcs and ask.low <= target <= ask.high  # lawcheck: L028 pitch-class fold
                and (ask.allowed is None or target in ask.allowed)
                and not (final and ask.last)
                and _passes(prev=last_pitch, target=target, rest=rest, scale=scale, chord=slot.chord_pcs,
                            nxt=ask.next_chord)):
            pitch = target
        else:
            pitch = _chord_tone(target=target, prev=last_pitch, pcs=pcs, ask=ask)
        notes.append((onset, length, pitch))
        last_pitch = pitch
    return tie, notes
