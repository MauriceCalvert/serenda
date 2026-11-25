"""FIGURES OF OUR OWN: every cycle a slice's figure rules admit, and the seed's choice among them
(`docs/Tier3_Design/violin_prelude.md` S13.10, ruling V2-B).

    fall_cycles(metre=..., per_beat=..., cls=...) -> every admitted fall cycle of the class, in a fixed order
    pin_cycles(metre=..., per_beat=..., places=..., kind=...) -> every admitted pin cycle, in a fixed order
    drawn_figures(rules=..., metre=..., roles=..., rng=...) -> each passage section's drawn cycle

A cycle is one tuple of rank names per beat, a bar long (`SurfaceRules`). The rules (`passages.yaml`
`figure_rules`) and the invariants the surface already holds every figure to are the whole definition:

  * a FALL sounds its bass on the bar's first slot only (V1's clock, G2), every other slot one of the chord's three
    upper ranks, every rank at least once, and never one rank twice running -- the line never re-strikes a pitch.
    Its class is `held_beat` (every beat after the first is one shape) or `free` (any such cycle);
  * a PIN sounds its walker on the bar's first slot and its pin at the same `places` of every beat; the other
    slots are the walker or the other rank, every rank sounds, and no rank twice running. A STOPPED pin never
    restates one beat throughout (a literal rut, which the checker's P1 refuses; an open string's pedal may).

The enumeration order is the product's, so a seed's choice is reproducible. The draw consumes the frame's own
stream after the lengths, in section order: a fall section draws its class, then a cycle; a pin section draws, for
each pin kind in turn, its places, then a cycle -- its kind is known only once a key places it.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from functools import lru_cache
from itertools import product

from checker.repetition import find_loops
from common.domain import Note
from common.domain_frame import FIGURES, PIN_KINDS, DrawnFigure
from common.domain_frame_rules import FrameRules
from common.domain_passage_rules import FALL_CLASSES, FALL_RANKS, PIN_RANKS, Cycle, Metre
from rng import RngSource
from theory.metre import bar_length, beat_length

_BASS, _UPPERS = FALL_RANKS[0], FALL_RANKS[1:]
_WALKER, _PIN, _OTHER = PIN_RANKS
_HELD = FALL_CLASSES[0]
_STOPPED = PIN_KINDS[1]
_FALL, _PIN_FIGURE = FIGURES
# The PROBE the literal-repeat gate judges a cycle on: one distinct pitch per rank, two bars -- a fall over a walk hold
# (the one bar a held figure sounds twice, which the walk guard allows once), a pin with its walker a step lower in
# the second bar (it moves every bar). A scaffold for reading the cycle, never a register decision: only pitch
# IDENTITY reaches the gate, so any distinct pitches give the same verdict.
_PROBE_FALL = ({"bass": 48, "inner": 55, "upper": 60, "top": 64},) * 2
_PROBE_PIN = ({"walker": 62, "pin": 67, "other": 71}, {"walker": 60, "pin": 67, "other": 71})
_PROBE_DEGREE = 1


def _never_twice(slots: Sequence[str]) -> bool:
    """No rank struck twice running."""
    return all(a != b for a, b in zip(slots, slots[1:]))


def _beats(slots: Sequence[str], per_beat: int) -> Cycle:
    """The slots cut into beats of `per_beat`."""
    return tuple(tuple(slots[i:i + per_beat]) for i in range(0, len(slots), per_beat))


def loops(*, cycle: Cycle, metre: Metre, probe: tuple[dict[str, int], ...]) -> bool:
    """True when the checker's own literal-repeat gate (`checker.repetition.find_loops`, hard; one authority, A007)
    finds a loop in `cycle` laid over `probe`, one bar per entry: a cycle whose short cell triples inside the bar is
    an ERROR the surface may never sound, so the generator never offers it (D010: generators prevent)."""
    grain = beat_length(metre=metre) / len(cycle[0])  # lawcheck: L028 a beat over its slots, one unit
    notes, onset = [], Fraction(0)
    for ranks in probe:
        for rank in (r for beat in cycle for r in beat):
            notes.append(Note(pitch=ranks[rank], onset=onset, duration=grain, voice=0, degree=_PROBE_DEGREE))
            onset += grain
    return bool(find_loops(by_voice={0: notes}, metre=metre, hard=True, open_strings=None))


@lru_cache(maxsize=None)
def fall_cycles(*, metre: Metre, per_beat: int, cls: str) -> tuple[Cycle, ...]:
    """Every fall cycle of a bar of `metre` in beats of `per_beat` slots the rules admit, in class `cls`, none the
    literal-repeat gate refuses."""
    assert cls in FALL_CLASSES, f"a fall class is one of {FALL_CLASSES}, got {cls!r}"
    beats = int(bar_length(metre=metre) / beat_length(metre=metre))  # lawcheck: L028 bar over beat, one unit
    out: list[Cycle] = []
    for rest in product(_UPPERS, repeat=beats * per_beat - 1):
        slots = (_BASS, *rest)
        if not _never_twice(slots) or set(slots) != set(FALL_RANKS):
            continue
        cycle = _beats(slots, per_beat)
        if (cls != _HELD or len(set(cycle[1:])) == 1) and not loops(cycle=cycle, metre=metre, probe=_PROBE_FALL):
            out.append(cycle)
    assert out, f"no {cls} fall cycle of a {metre} bar in beats of {per_beat} satisfies the figure rules"
    return tuple(out)


@lru_cache(maxsize=None)
def pin_cycles(*, metre: Metre, per_beat: int, places: tuple[int, ...], kind: str) -> tuple[Cycle, ...]:
    """Every pin cycle with the pin at `places` of every beat the rules admit, for a pin of `kind`; a STOPPED pin's
    none the literal-repeat gate refuses (an open string's pedal is P1's, which spares it)."""
    beats = int(bar_length(metre=metre) / beat_length(metre=metre))  # lawcheck: L028 bar over beat, one unit
    assert kind in PIN_KINDS and places and all(0 < p < per_beat for p in places), (
        f"a pin cycle is of a kind among {PIN_KINDS}, its places beat positions 1-{per_beat - 1}; got {kind!r} "
        f"{places}")
    free = [i for i in range(per_beat) if i not in places]
    out: list[Cycle] = []
    for fill in product((_WALKER, _OTHER), repeat=beats * len(free)):
        chosen = iter(fill)
        slots = [_PIN if i in places else next(chosen) for _beat in range(beats) for i in range(per_beat)]
        if slots[0] != _WALKER or not _never_twice(slots) or set(slots) != set(PIN_RANKS):
            continue
        cycle = _beats(slots, per_beat)
        if kind != _STOPPED or (len(set(cycle)) > 1 and not loops(cycle=cycle, metre=metre, probe=_PROBE_PIN)):
            out.append(cycle)
    assert out, f"no {kind} pin cycle with the pin at {places} of a {metre} bar satisfies the figure rules"
    return tuple(out)


def drawn_figures(*, rules: FrameRules, metre: Metre, roles: Sequence[tuple[str, int]],
                  rng: RngSource) -> tuple[DrawnFigure, ...]:
    """Each passage section's cycle, drawn in section order; none where the slice states no figure rules."""
    figure_rules = rules.surface.figure_rules
    if figure_rules is None:
        return ()
    per_beat = int(beat_length(metre=metre) / rules.surface.grain)  # lawcheck: L028 a beat over the grain, one unit
    by_role = {s.role: s for s in rules.sections}
    out: list[DrawnFigure] = []
    for role, _bars in roles:
        passage = by_role[role].passage
        if passage == _FALL:
            cls = rng.choice(figure_rules.fall_classes)
            out.append((role, _FALL, rng.choice(fall_cycles(metre=metre, per_beat=per_beat, cls=cls))))
        if passage == _PIN_FIGURE:
            for kind in PIN_KINDS:
                places = rng.choice(figure_rules.pin_places)
                out.append((role, kind, rng.choice(
                    pin_cycles(metre=metre, per_beat=per_beat, places=places, kind=kind))))
    return tuple(out)
