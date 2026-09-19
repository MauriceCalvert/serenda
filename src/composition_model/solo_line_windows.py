"""The solo line's FIGURE WINDOWS (S4a, `docs/Tier3_Design/cello_prelude.md` S8.14): what each one is seated on.

One window per tile of the model's own figure -- 1007's half bar, 1009's beat -- carrying everything the line
needs to fill it and nothing it draws: the bar's phase, its local key and chord root, the anchor the bar stands
on as a NATURAL pitch of that key (the grid raises what its chord declares when the line is spelled), the
highest pitch its line may reach, and its harmony against the window before it.

The CEILING is the bar's own TOP ANCHOR, the roof `solo_line_top` drew for it (S3e, section 13) -- not a
constant. It was the apex of the whole piece for every bar until then, which bounded the line without ever
aiming it: Bob heard "corrugation, not an arch", and the measurement was that the composed top leaps 0.634
of the time against BWV 1007's 0.341. The line must REACH the roof as it must sound the floor, so a bar's
two anchors are the two ends of its register and compound melody is a property of the plan. The CONTEXT is
the mine's, read from the plan the layers below already drew (S8.14): inside
a bar the walk holds one chord, so it is always `same_root`; at a bar line the root decides, and where it
changes, the bass anchor says whether it held or moved with it.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import BassAnchor, HarmonicGrid, ModelPlan, PlanApex, TopAnchor
from common.domain_figure import FIGURE_CONTEXTS
from composition_model.solo_line_tiles import Key, natural, scale, to_pos
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key

_SAME_ROOT, _HELD, _MOVES = FIGURE_CONTEXTS
_APEX_BAND = (-6, 6)             # the semitones below and above the model's apex its seat is drawn from
_BAR_LINE, _INSIDE = "bar_line", "inside"
_PITCH_CLASSES = 12
_STEPS = 7


@dataclass(frozen=True)
class BarSeat:
    """One bar of the piece: its phase, key and chord root (pitch class and diatonic class), the anchor it
    stands on -- as the line writes it, as the diatonic class it takes above the root, and as the plan drew
    it -- the highest pitch it may reach, and the roof the plan drew as the line WRITES it (the ceiling is
    that roof folded onto the bar's own scale, so the line can seat it)."""
    bar:          int
    phase:        str
    key:          Key
    root_pc:      int
    root_class:   int
    anchor:       int
    anchor_class: int
    planned:      int
    ceiling:      int
    roof:         int


@dataclass(frozen=True)
class LineWindow:
    """One CELL: the bar it sits in, where it starts, whether it opens the bar, its harmony against the
    cell before it, and which of its bar's FIGURE WINDOWS it belongs to.

    The figure window is the model's own (`plan.figure.window`) and it is the bass's CLOCK (S14): 1007's
    half bar of 8 sixteenths is the modal strike period of its pedal runs. A cell that OPENS a figure
    window is where the anchor may be re-struck, so the two grains are both carried -- the cell is what
    the line draws, the figure window is what the ear counts."""
    seat:    BarSeat
    start:   Fraction
    place:   str
    context: str
    figure:  int = 0
    opens_figure: bool = True


def apex_seat(*, apex: PlanApex, compass: tuple[int, int]) -> int:
    """The drawn key's apex pitch, seated in the band around the model's own apex (S8.14)."""
    found = [m for m in range(apex.model_midi + _APEX_BAND[0], apex.model_midi + _APEX_BAND[1])
             if m % _PITCH_CLASSES == apex.pitch_class]  # lawcheck: L028 pitch-class fold
    assert len(found) == 1, f"the apex class {apex.pitch_class} sits {len(found)} times beside {apex.model_midi}"
    assert compass[0] <= found[0] <= compass[1], (
        f"the apex seats at MIDI {found[0]}, outside the instrument's compass {compass}; this model's apex "
        f"cannot be reached in this key")
    return found[0]


def windows(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...],
            top: tuple[TopAnchor, ...], bar_length: Fraction, cell: Fraction) -> tuple[LineWindow, ...]:
    """Every window of the piece in order, each seated on its bar.

    The window is the family's own CELL -- the notated beat, the one grain all three preludes share
    (cello_prelude.md section 11), so a 4/4 piece takes four windows to the bar and a 3/4 piece three."""
    per_bar = bar_length / cell
    assert per_bar.denominator == 1, (
        f"{plan.model}: a {bar_length} bar does not hold a whole number of {cell} cells")
    assert len(top) == len(bass), f"{plan.model}: {len(top)} roofs for {len(bass)} bass anchors"
    seats = tuple(_seat(plan=plan, grid=grid, anchor=a, roof=r, bar_length=bar_length)
                  for a, r in zip(bass, top))
    per_figure = plan.figure.window / cell
    assert per_figure.denominator == 1 and per_figure >= 1, (
        f"{plan.model}: a figure window of {plan.figure.window} does not hold a whole number of "
        f"{cell} cells; the bass clock counts cells")
    return tuple(
        LineWindow(seat=seat, start=(seat.bar - 1) * bar_length + index * cell,
                   place=_BAR_LINE if index == 0 else _INSIDE,
                   context=_context(seat=seat, before=before, anchor=anchor) if index == 0 else _SAME_ROOT,
                   figure=index // int(per_figure), opens_figure=index % int(per_figure) == 0)
        for seat, before, anchor in zip(seats, (None,) + seats[:-1], (None,) + bass[:-1])
        for index in range(int(per_bar)))


def _seat(*, plan: ModelPlan, grid: HarmonicGrid, anchor: BassAnchor, roof: TopAnchor,
          bar_length: Fraction) -> BarSeat:
    slot = slot_at(grid=grid, onset=(anchor.bar - 1) * bar_length)
    key = parse_key(slot.local_key)
    rel = (slot.root_pc - key[0]) % _PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    assert rel in scale(key), (
        f"bar {anchor.bar}: the grid's root {slot.root_pc} is not diatonic in {slot.local_key}; a solo line "
        f"seats its figure on the scale and lets the grid raise what the chord declares")
    root_class = scale(key).index(rel)
    stands = natural(anchor.midi, key, slot.raised_natural_pcs)
    return BarSeat(bar=anchor.bar, phase=_phase(plan=plan, bar=anchor.bar), key=key, root_pc=slot.root_pc,
                   root_class=root_class, anchor=stands, planned=anchor.midi,
                   anchor_class=(to_pos(stands, key) - root_class) % _STEPS,  # lawcheck: L028 diatonic-degree wrap
                   ceiling=natural(roof.midi, key, slot.raised_natural_pcs), roof=roof.midi)


def _context(*, seat: BarSeat, before: BarSeat | None, anchor: BassAnchor | None) -> str:
    """The bar line's harmonic context: the piece's own first window has nothing before it to be read against."""
    if before is None or before.root_pc == seat.root_pc:
        return _SAME_ROOT
    assert anchor is not None, "a bar with a bar before it has an anchor before it"
    return _HELD if anchor.midi == seat.planned else _MOVES


def _phase(*, plan: ModelPlan, bar: int) -> str:
    return next(a.name for a in plan.arch if a.first_bar <= bar <= a.last_bar)
