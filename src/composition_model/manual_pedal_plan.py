"""A compact organ plan distilled from the processes in the BWV 565 corpus study.

The opening states and echoes a falling broken-chord call. The feet enter beneath
a running figure. Runs then alternate with four-part replies and widen into the close.
The phase lengths and harmonic route are authored for the pilot.
"""

from collections import defaultdict
from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_CHORDAL
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import CadenceSpec, FigurationSpec, HarmonicGrid, HarmonicSlot, ResolvedBrief, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.section_parts import SectionParts, section_parts
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from theory.grid_harmony import slot_at
from tracer import Tracer

_PHASES: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("manual call and echo", (1, 1, 5, 1)),
    ("pedal entry and sequence", (1, 4, 6, 5)),
    ("runs and chordal replies", (1, 4, 5, 1)),
)
_QUARTER = Fraction(1, 4)
_HALF = Fraction(1, 2)
_THREE_QUARTERS = Fraction(3, 4)
_EIGHTH = Fraction(1, 8)
_SIXTEENTH = Fraction(1, 16)
_ROOT, _THIRD, _FIFTH = range(3)


def body_length() -> int:
    return sum(len(roots) for _, roots in _PHASES)


def _stack(slot: HarmonicSlot, octave: int) -> tuple[int, ...]:
    """A closed triad whose root sits in the planned scientific octave."""
    cycle = PIECE_OCTAVE_SEMITONES
    root = (octave + 1) * cycle + slot.root_pc
    return tuple(sorted(root + (pc - slot.root_pc) % cycle for pc in slot.chord_pcs))


def _call(*, bar: int, chord: tuple[int, ...]) -> Line:
    pattern = (_FIFTH, _THIRD, _FIFTH, _THIRD, _ROOT) if bar != 2 else (_FIFTH, _THIRD, _ROOT)
    attack = (_EIGHTH, _SIXTEENTH, _SIXTEENTH, _EIGHTH, _QUARTER) if bar != 2 else (
        _EIGHTH, _EIGHTH, _QUARTER)
    return tuple((bar - 1 + sum(attack[:i], Fraction(0)), length, chord[tone])
                 for i, (tone, length) in enumerate(zip(pattern, attack, strict=True)))


def _run(*, onset: Fraction, chord: tuple[int, ...], reply: bool, rhythm: tuple[Fraction, ...]) -> Line:
    pattern = (_FIFTH, _THIRD, _ROOT, _THIRD, _FIFTH, _THIRD, _ROOT, _THIRD) if reply else (
        _ROOT, _THIRD, _FIFTH, _THIRD, _ROOT, _FIFTH, _THIRD, _FIFTH)
    return tuple((onset + sum(rhythm[:i], Fraction(0)), length, chord[tone])
                 for i, (tone, length) in enumerate(zip(pattern, rhythm)))


# Each entry is a bar in the phrase. The first pedal entry is exposed, the
# third bar broadens the line, and the first and last chordal replies lead.
_PEDAL_RUNS = (
    (_QUARTER, (_EIGHTH,) * 4),
    (Fraction(0), (_SIXTEENTH,) * 8),
    (Fraction(0), (_EIGHTH, _EIGHTH, _QUARTER)),
    (Fraction(0), (_SIXTEENTH,) * 4 + (_EIGHTH,) * 4),
)
_CHORDAL_RUNS = (
    (_QUARTER, (_SIXTEENTH,) * 8),
    (Fraction(0), (_SIXTEENTH,) * 8),
    (Fraction(0), (_EIGHTH, _SIXTEENTH, _SIXTEENTH, _QUARTER)),
    (_HALF, ()),
)

def _phase(*, spec: FigurationSpec, grid: HarmonicGrid, parts: SectionParts, name: str, phase: int) -> ChordalPlan:
    alto, tenor = parts.inner
    lines: dict[int, list[tuple[Fraction, Fraction, int]]] = defaultdict(list)
    strikes: list[ChordalStrike] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        onset = Fraction(bar - 1)
        slot = slot_at(grid=grid, onset=onset)
        bass = _stack(slot, 2)[_ROOT]
        middle = _stack(slot, 3)
        upper = _stack(slot, 5 if phase == 0 and bar != 2 and slot.root_pc < 5 else 4)
        strikes.append(ChordalStrike(onset=onset, duration=Fraction(1), bass=bass, opens_slot=True))
        if phase == 0:
            lines[parts.lead].extend(_call(bar=bar, chord=upper))
            continue
        lines[parts.foundation].append((onset, Fraction(1), bass))
        offset, rhythm = (_PEDAL_RUNS if phase == 1 else _CHORDAL_RUNS)[bar - spec.start_bar]
        reply_first = phase == 2 and offset > 0
        lines[parts.lead].extend(_run(onset=onset + offset, chord=upper, reply=phase == 2, rhythm=rhythm))
        held = offset if reply_first else 1 - offset - sum(rhythm, Fraction(0))
        reply_at = onset if reply_first else onset + offset + sum(rhythm, Fraction(0))
        fifth_above = phase == 2 and (bar == spec.start_bar or len(rhythm) == 4)
        if held > 0:
            top = _THIRD if phase == 1 else (_FIFTH if fifth_above else _ROOT)
            lines[parts.lead].append((reply_at, held, upper[top]))
        if phase == 2:
            high, low = (_THIRD, _ROOT) if fifth_above else (_FIFTH, _THIRD)
            lines[alto].append((reply_at, held, middle[high]))
            lines[tenor].append((reply_at, held, middle[low]))
    return ChordalPlan(witness=name, strikes=tuple(strikes), lines={p: tuple(sorted(line)) for p, line in lines.items()},
                       suspensions=(), cost=0, tried=0, fallbacks=())


def plan_manual_pedal(
    *, brief: ResolvedBrief, scoring: Scoring, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
    total_bars: int, tracer: Tracer,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    assert brief.metre == (4, 4), f"manual and pedal sections are authored in 4/4, got {brief.metre}"
    parts = section_parts(scoring=scoring)
    specs: list[FigurationSpec] = []
    bar = 1
    for _, roots in _PHASES:
        specs.append(FigurationSpec(start_bar=bar, bars=len(roots), from_key=brief.home_key,
                                   progression=roots, lead_part=parts.lead, figure_family=FIGURE_FAMILY_CHORDAL))
        bar += len(roots)
    validate_figuration_invariants(figurations=specs, cadences=cadences, total_bars=total_bars)
    grid = plan_harmonic_grid(
        key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=total_bars,
        metre=brief.metre, figurations=specs, applied_dominants=False,
        authored=frozenset(range(1, bar)), tracer=tracer)
    return [replace(spec, chordal=_phase(spec=spec, grid=grid, parts=parts, name=name, phase=i))
            for i, (spec, (name, _)) in enumerate(zip(specs, _PHASES, strict=True))], grid
