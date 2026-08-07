"""The ritornello model's directly-built HarmonicGrid (bwv1054_genre.md S6).

Free-form slots straight from the segment skeletons: half-bar falling-fifths
chains, dense cadence-walk bars, bar-long dim7 plateaus. Chord quality is
absolute (interval stack on the root pc); alterations_from_chord derives the
checker's warrant set, so every sharp-side chromatic the grammar needs (applied
leading tones, the lift, dim7 members, the flat-7 tilt's pc) is licensed. The
A-prime window replays the A slots shifted, truncated where the shared cadence
engine owns the final bars; those bars get the planner's own proto harmony
(mirrors harmonic_planner_cadence: PAC2 = IV|V, V|I; grande = IV|ii, V, I).
Validation mirrors composition_model/fortspinnung_grid (the direct-build
precedent): contiguity over [0, total), triad-or-larger slots.
"""

from fractions import Fraction

from common.domain import CadenceSpec, HarmonicGrid, HarmonicSlot
from grammar.plan_types import Chord, Segment
from grammar.figures.ritornello.ritornello_plan import RitornelloPlan
from theory.grid_harmony import alterations_from_chord, natural_scale_pcs

_BAR: Fraction = Fraction(1)  # 4/4, the Form's fixed metre (one whole note)
_H: Fraction = Fraction(1, 2)
_QUALITY_INTERVALS: dict[str, tuple[int, ...]] = {
    "maj": (0, 4, 7), "min": (0, 3, 7), "dom7": (0, 4, 7, 10), "dim7": (0, 3, 6, 9),
}


def _function_of(chord: Chord) -> str:
    if chord.quality in ("dom7", "dim7") or chord.degree == 5:
        return "D"
    return "T" if chord.degree == 1 else "PD"


def _slot(chord: Chord, start: Fraction, local_key: str) -> HarmonicSlot:
    scale: tuple[int, ...] = natural_scale_pcs(key=local_key)
    root_pc: int = (scale[chord.degree - 1] + (1 if chord.raised_root else 0)) % 12
    pcs: frozenset[int] = frozenset(
        (root_pc + iv) % 12 for iv in _QUALITY_INTERVALS[chord.quality]
    )
    return HarmonicSlot(
        start=start, end=start + chord.span, local_key=local_key,
        function=_function_of(chord), numeral=f"d{chord.degree}.{chord.quality}",
        root_pc=root_pc, chord_pcs=pcs,
        raised_natural_pcs=alterations_from_chord(
            chord_pcs=pcs, local_key=local_key)[0],
        is_dominant_prep=chord.quality == "dom7" and chord.span >= _BAR,
    )


def _segment_slots(seg: Segment, shift_bars: int) -> list[HarmonicSlot]:
    start: Fraction = (seg.start_bar - 1 + shift_bars) * _BAR
    out: list[HarmonicSlot] = []
    for chord in seg.harmony:
        out.append(_slot(chord=chord, start=start, local_key=seg.local_key))
        start += chord.span
    return out


def _cadence_chords(cadence: CadenceSpec) -> tuple[Chord, ...]:
    if cadence.bars == 3:  # the grande: IV | ii, V held, I
        return (Chord(degree=4, quality="maj", span=_H),
                Chord(degree=2, quality="min", span=_H),
                Chord(degree=5, quality="maj", span=_BAR),
                Chord(degree=1, quality="maj", span=_BAR))
    return (Chord(degree=4, quality="maj", span=_H),   # approach: PD | D
            Chord(degree=5, quality="maj", span=_H),
            Chord(degree=5, quality="maj", span=_H),   # resolution: D | T
            Chord(degree=1, quality="maj", span=_H))


def _truncated(slots: list[HarmonicSlot], at: Fraction) -> list[HarmonicSlot]:
    out: list[HarmonicSlot] = []
    for s in slots:
        if s.start >= at:
            continue
        if s.end > at:
            out.append(HarmonicSlot(
                start=s.start, end=at, local_key=s.local_key, function=s.function,
                numeral=s.numeral, root_pc=s.root_pc, chord_pcs=s.chord_pcs,
                raised_natural_pcs=s.raised_natural_pcs,
                is_dominant_prep=s.is_dominant_prep,
            ))
            continue
        out.append(s)
    return out


def build_grid(plan: RitornelloPlan, final_cadence: CadenceSpec) -> HarmonicGrid:
    slots: list[HarmonicSlot] = []
    for seg in plan.a_segments + plan.b_segments:
        slots.extend(_segment_slots(seg=seg, shift_bars=0))
    shift: int = plan.dacapo_start_bar - 1
    replay: list[HarmonicSlot] = []
    for seg in plan.a_segments:
        replay.extend(_segment_slots(seg=seg, shift_bars=shift))
    cadence_start: Fraction = (final_cadence.bar - final_cadence.bars) * _BAR
    slots.extend(_truncated(slots=replay, at=cadence_start))
    start: Fraction = cadence_start
    for chord in _cadence_chords(cadence=final_cadence):
        slots.append(_slot(chord=chord, start=start, local_key=plan.home_key))
        start += chord.span
    _validate(slots=slots, grid_end=plan.total_bars * _BAR)
    return HarmonicGrid(slots=tuple(slots))


def _validate(slots: list[HarmonicSlot], grid_end: Fraction) -> None:
    """The planner's grid contract, re-asserted for the direct build."""
    assert slots[0].start == Fraction(0), f"grid starts at {slots[0].start}, not 0"
    assert slots[-1].end == grid_end, f"grid ends at {slots[-1].end}, not {grid_end}"
    for a, b in zip(slots, slots[1:]):
        assert a.end == b.start, f"grid gap/overlap at {a.end} vs {b.start}"
    for s in slots:
        assert s.start < s.end, f"empty slot at {s.start}"
        assert len(s.chord_pcs) >= 3, f"slot at {s.start}: {len(s.chord_pcs)} pcs"
        assert s.function in ("T", "PD", "D"), f"bad function {s.function!r}"
