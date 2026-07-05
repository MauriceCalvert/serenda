"""The modulating HarmonicGrid for the FortspinnungModel (finding 0124).

One HarmonicSlot per PlanStep -- the grid modulates per chord, mirroring the
tour -- plus a final tonic slot for the tower's close, padded to the bar
boundary so the grid covers [0, total_bars*bl) contiguously (theory.grid_harmony
.slot_at asserts coverage). Chord pcs come from ``step_chord`` -- the tower's OWN
derivation (harmonic minor) -- so the grid's harmony matches the SOUNDED pitches
and the checker's chromatic warrant stays clean; the natural-scale ``triad_pcs``
the shared builder uses would mis-spell a harmonic-minor V. Function/numeral come
from the canonical function table (A007); the leading tone is marked raised by
``raised_from_chord``.
"""

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.period import step_chord
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.scale import chord_pcs as _scale_chord_pcs
from planner.harmonic_planner_functions import _load_function_table
from theory.grid_harmony import raised_from_chord

from composition_model.fortspinnung_sections import key_name


def _step_slot(
    ps: PlanStep, start: Fraction, end: Fraction,
    table: dict[str, dict[int, tuple[str, str]]],
) -> HarmonicSlot:
    """One PlanStep as a HarmonicSlot in its own (modulating) local key."""
    local: str = key_name(Key(ps.key_pc, ps.mode))
    pcs, root, _pin = step_chord(ps.step, key_pc=ps.key_pc, mode=ps.mode)
    numeral, function = table[ps.mode][ps.step.degree]
    return HarmonicSlot(
        start=start, end=end, local_key=local, function=function,
        numeral=numeral, root_pc=root, chord_pcs=pcs,
        raised_natural_pcs=raised_from_chord(chord_pcs=pcs, local_key=local),
        is_dominant_prep=False,
    )


def _close_slot(last: PlanStep, start: Fraction, end: Fraction) -> HarmonicSlot:
    """The tonic slot the tower's final close (close_pac / cadential_close)
    sounds in, in the home key -- padded to the last bar so the grid is
    contiguous to total_bars*bl."""
    local: str = key_name(Key(last.key_pc, last.mode))
    pcs, root = _scale_chord_pcs(last.key_pc, last.mode, 1)
    return HarmonicSlot(
        start=start, end=end, local_key=local, function="T",
        numeral="i" if last.mode == "minor" else "I", root_pc=root,
        chord_pcs=pcs,
        raised_natural_pcs=raised_from_chord(chord_pcs=pcs, local_key=local),
        is_dominant_prep=False,
    )


def build_grid(
    plan: tuple[PlanStep, ...], onsets: tuple[Fraction, ...],
    spans: tuple[Fraction, ...], total_bars: int, bl: Fraction,
) -> HarmonicGrid:
    """The per-PlanStep modulating grid + the padded close slot."""
    table = _load_function_table()
    slots: list[HarmonicSlot] = [
        _step_slot(ps, onsets[i], onsets[i] + spans[i], table)
        for i, ps in enumerate(plan)
    ]
    close_start: Fraction = onsets[-1] + spans[-1]
    grid_end: Fraction = total_bars * bl
    assert grid_end > close_start, (
        f"total_bars {total_bars} ({grid_end} WN) does not cover the tour's "
        f"close at {close_start} WN -- pre-compute total_bars from the length"
    )
    slots.append(_close_slot(plan[-1], close_start, grid_end))
    _validate(slots, grid_end)
    return HarmonicGrid(slots=tuple(slots))


def _validate(slots: list[HarmonicSlot], grid_end: Fraction) -> None:
    """Contiguity + non-empty + triad-or-larger, over [0, grid_end)."""
    assert slots[0].start == Fraction(0), f"grid starts at {slots[0].start}, not 0"
    assert slots[-1].end == grid_end, f"grid ends at {slots[-1].end}, not {grid_end}"
    for a, b in zip(slots, slots[1:]):
        assert a.end == b.start, f"grid gap/overlap at {a.end} vs {b.start}"
    for s in slots:
        assert s.start < s.end, f"empty slot at {s.start}"
        assert len(s.chord_pcs) >= 3, f"slot at {s.start}: {len(s.chord_pcs)} pcs"
