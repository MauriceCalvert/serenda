"""The solo line's FIGURE WINDOWS (S4a, `docs/Tier3_Design/cello_prelude.md` S8.14): what each one is seated on.

One window per tile of the model's own figure -- 1007's half bar, 1009's beat -- carrying everything the line
needs to fill it and nothing it draws: the bar's phase, its local key and chord root, the anchor the bar stands
on as a NATURAL pitch of that key (the grid raises what its chord declares when the line is spelled), the
highest pitch its line may reach, and its harmony against the window before it.

The CEILING is the WINDOW's own TOP ANCHOR, the roof `solo_line_top` drew for it (S19; S3e drew one per
bar, section 13) -- not a constant, and no longer one to the bar. It was the apex of the whole piece for
every bar until S3e, which bounded the line without ever aiming it: Bob heard "corrugation, not an arch",
and the measurement was that the composed top leaps 0.634 of the time against BWV 1007's 0.341. S3e then
aimed it once a bar, which is a quarter of the rate its strand actually moves at. The line must REACH the
roof as it must sound the floor, so a window's two anchors are the two ends of its register and compound
melody is a property of the plan. The CONTEXT is
the mine's, read from the plan the layers below already drew (S8.14): inside
a bar the walk holds one chord, so it is always `same_root`; at a bar line the root decides, and where it
changes, the bass anchor says whether it held or moved with it.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import BassAnchor, HarmonicGrid, ModelPlan, PlanApex, TopAnchor
from common.domain_figure import FIGURE_CONTEXTS
from composition_model.solo_line_bass import bar_chord
from composition_model.solo_line_tiles import Key, natural, scale, to_pos
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key

_SAME_ROOT, _HELD, _MOVES = FIGURE_CONTEXTS
_BAR_LINE, _INSIDE = "bar_line", "inside"
_PITCH_CLASSES = 12
_STEPS = 7


@dataclass(frozen=True)
class BarGround:
    """What a bar gives all of its figure windows: its phase, its key and the naturals its slot raises,
    its chord root (pitch class and diatonic class), and the bass anchor it stands on -- as the line
    writes it, as the diatonic class it takes above the root, and as the plan drew it.

    It is everything a `BarSeat` holds except the roof, and it is a type of its own because the SOPRANO
    needs it before any roof exists: `solo_line_top` reads a window's phase, its position in the bar and
    its anchor's diatonic class to know which roofs the line could actually reach there (S19), and the
    roof it then draws is what turns a ground into a seat."""
    bar:          int
    phase:        str
    key:          Key
    raised:       frozenset[int]
    root_pc:      int
    root_class:   int
    anchor:       int
    anchor_class: int
    planned:      int


@dataclass(frozen=True)
class BarSeat:
    """One FIGURE WINDOW of the piece: its bar's phase, key and chord root (pitch class and diatonic
    class), the anchor its bar stands on -- as the line writes it, as the diatonic class it takes above
    the root, and as the plan drew it -- the highest pitch it may reach, and the roof the plan drew for
    THIS WINDOW as the line WRITES it (the ceiling is that roof folded onto the bar's own scale, so the
    line can seat it).

    Everything above the roof is the BAR's, shared by the bar's windows, because the walk holds one chord
    and one bass anchor to the bar; only the two roof fields are the window's own (S19)."""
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


def apex_seat(*, apex: PlanApex, grid: HarmonicGrid, bar_length: Fraction, band: tuple[int, int],
              compass: tuple[int, int]) -> int:
    """The apex PITCH: the highest member of the apex bar's own chord inside the slice's top band.

    The band is the slice's one register authority for the upper strand -- mined from its own pieces
    (`walk_top.yaml`, "a band of REGISTER, not of key") -- so the ceiling is whatever instrument and
    style the slice was measured on, and nothing here names one. The chord is the walk's, so the apex
    follows the key and the harmony: over a dominant pedal in C it is G4, in G the chord's F#4, in D
    its E4. A pitch fixed before the walk (the retired `apex_ceiling` law, G4 in every key) left a V
    chord in G or D nothing to hold, and every such piece refused (rules_layer S12.7)."""
    assert compass[0] <= band[0] and band[1] <= compass[1], (
        f"the slice's top band {band} leaves the instrument's compass {compass}; a solo line's grammar "
        f"belongs to the instrument its family was written for")
    _root, pcs = bar_chord(grid=grid, onset=(apex.bars[0] - 1) * bar_length)
    found = [m for m in range(band[0], band[1] + 1) if m % _PITCH_CLASSES in pcs]  # lawcheck: L028 pitch-class fold
    assert found, f"bar {apex.bars[0]}: its chord {sorted(pcs)} has no member inside the top band {band}"
    return max(found)


def windows(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...],
            top: tuple[TopAnchor, ...], bar_length: Fraction, cell: Fraction) -> tuple[LineWindow, ...]:
    """Every window of the piece in order, each seated on its bar.

    The window is the family's own CELL -- the notated beat, the one grain all three preludes share
    (cello_prelude.md section 11), so a 4/4 piece takes four windows to the bar and a 3/4 piece three."""
    per_bar = bar_length / cell
    assert per_bar.denominator == 1, (
        f"{plan.model}: a {bar_length} bar does not hold a whole number of {cell} cells")
    per_window = plan.figure.windows_per_bar(bar_length)
    assert len(top) == len(bass) * per_window, (
        f"{plan.model}: {len(top)} roofs for {len(bass)} bars of {per_window} figure windows")
    seats = tuple(tuple(_seat(ground=ground, roof=r)
                        for r in top[i * per_window:(i + 1) * per_window])
                  for i, ground in enumerate(grounds(plan=plan, grid=grid, bass=bass,
                                                     bar_length=bar_length)))
    per_figure = plan.figure.window / cell
    assert per_figure.denominator == 1 and per_figure >= 1, (
        f"{plan.model}: a figure window of {plan.figure.window} does not hold a whole number of "
        f"{cell} cells; the bass clock counts cells")
    return tuple(
        LineWindow(seat=bar_seats[index // int(per_figure)],
                   start=(bar_seats[0].bar - 1) * bar_length + index * cell,
                   place=_BAR_LINE if index == 0 else _INSIDE,
                   context=_context(seat=bar_seats[0], before=before, anchor=anchor) if index == 0
                   else _SAME_ROOT,
                   figure=index // int(per_figure), opens_figure=index % int(per_figure) == 0)
        for bar_seats, before, anchor in zip(seats, (None,) + tuple(s[0] for s in seats[:-1]),
                                             (None,) + bass[:-1])
        for index in range(int(per_bar)))


def grounds(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...],
            bar_length: Fraction) -> tuple[BarGround, ...]:
    """What every bar gives its windows, in bar order. Read by the SOPRANO before it draws a roof and by
    `windows` after, so the two cannot seat the same bar differently."""
    return tuple(_ground(plan=plan, grid=grid, anchor=anchor, bar_length=bar_length) for anchor in bass)


def _ground(*, plan: ModelPlan, grid: HarmonicGrid, anchor: BassAnchor,
            bar_length: Fraction) -> BarGround:
    slot = slot_at(grid=grid, onset=(anchor.bar - 1) * bar_length)
    key = parse_key(slot.local_key)
    rel = (slot.root_pc - key[0]) % _PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    assert rel in scale(key), (
        f"bar {anchor.bar}: the grid's root {slot.root_pc} is not diatonic in {slot.local_key}; a solo line "
        f"seats its figure on the scale and lets the grid raise what the chord declares")
    root_class = scale(key).index(rel)
    stands = natural(anchor.midi, key, slot.raised_natural_pcs)
    return BarGround(bar=anchor.bar, phase=_phase(plan=plan, bar=anchor.bar), key=key,
                     raised=frozenset(slot.raised_natural_pcs), root_pc=slot.root_pc,
                     root_class=root_class, anchor=stands, planned=anchor.midi,
                     anchor_class=(to_pos(stands, key) - root_class) % _STEPS)  # lawcheck: L028 diatonic-degree wrap


def _seat(*, ground: BarGround, roof: TopAnchor) -> BarSeat:
    """One window's seat: its bar's ground, plus the roof the soprano drew for THIS window."""
    assert ground.bar == roof.bar, f"roof of bar {roof.bar} seated on bar {ground.bar}"
    return BarSeat(bar=ground.bar, phase=ground.phase, key=ground.key, root_pc=ground.root_pc,
                   root_class=ground.root_class, anchor=ground.anchor,
                   anchor_class=ground.anchor_class, planned=ground.planned,
                   ceiling=natural(roof.midi, ground.key, ground.raised), roof=roof.midi)


def _context(*, seat: BarSeat, before: BarSeat | None, anchor: BassAnchor | None) -> str:
    """The bar line's harmonic context: the piece's own first window has nothing before it to be read against."""
    if before is None or before.root_pc == seat.root_pc:
        return _SAME_ROOT
    assert anchor is not None, "a bar with a bar before it has an anchor before it"
    return _HELD if anchor.midi == seat.planned else _MOVES


def _phase(*, plan: ModelPlan, bar: int) -> str:
    return next(a.name for a in plan.arch if a.first_bar <= bar <= a.last_bar)
