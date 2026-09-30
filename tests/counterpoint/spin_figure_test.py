"""The library spin's FIGURE operations (counterpoint.spin_figure; subject_quality_first.md P5 and its addendum):
the operations' contract EXHAUSTIVELY over incoming levels -7..7 x C / Am x opening degrees 1 / 5 x 200 seeds x a
fixture set of admitted heads, each operation's own shape, the refusals below its minimum (MUST-REJECT fixture tables),
the head-triad exclusion, the bound gesture_legal keeps live, and P5's worked examples. C major and level 0 = C
unless stated."""
import dataclasses
import random
from collections import Counter
from collections.abc import Callable, Iterator, Mapping
from fractions import Fraction

import pytest

from common.constants import SEQUENCE_STATEMENTS_MAX
from counterpoint.gesture_close import chord_tone_level
from counterpoint.gesture_figure import currency, run_band
from counterpoint.gesture_legal import FAULT_ASYMMETRY, legality_faults
from counterpoint.gesture_source import classify
from counterpoint.gesture_spin import Currency, decorate
from counterpoint.spin_seam import SpinContext, line_degrees
from counterpoint.spin_table import SpinTable, spin_tables
from counterpoint.spin_figure import arpeggio_levels, neighbour_levels, pedal_levels
from counterpoint.subject_heads_library import library_shapes_by_count
from theory.cell_sequence import longest_sequence_statements

Operation = Callable[..., list[int] | None]
_EIGHTH: Fraction = Fraction(1, 8)
_UNIT: Fraction = Fraction(1, 16)
_INCOMING: range = range(-7, 8)
_KEYS: tuple[str, ...] = ("C", "Am")
_OPENINGS: tuple[int, ...] = (1, 5)
_SEEDS: range = range(200)
# Admitted heads (each asserted admitted below): a scale, a triad (C E G), a head lying in TWO triads (C E C: I and
# vi), a head sounding ONE letter (C C, C: I, IV and vi), and one each at h = 4, 5 and 6 -- C F C F C lies in IV.
_HEADS: tuple[tuple[int, ...], ...] = (
    (0, 1, 2), (0, 2, 4), (0, 2, 0), (0, -7, 0), (0, -1, 0, 1), (0, 3, 0, 3, 0), (0, 1, 2, 3, 4),
    (0, 1, 2, 1, 0, -1))
_ONE_LETTER: tuple[int, ...] = (0, -7, 0)
_TRIADS: tuple[frozenset[int], ...] = tuple(
    frozenset(line_degrees(levels=(0, 2, 4), opening_degree=root)) for root in range(1, 8))
_SEVENTHS: tuple[frozenset[int], ...] = tuple(
    frozenset(line_degrees(levels=(0, 2, 4, 6), opening_degree=root)) for root in range(1, 8))
_NEIGH_SHAPES: frozenset[tuple[int, ...]] = frozenset(
    tuple(sign * offset for offset in form) for form in ((0, 1, 0), (0, 1, 0, -1), (0, 1, 0, -1, 0))
    for sign in (1, -1))


def _ctx(head: tuple[int, ...] = (0, 2, 4), key: str = "C", opening: int = 1,
         table: SpinTable | None = None) -> SpinContext:
    h = len(head)
    return SpinContext(head_levels=head, head_values=(_EIGHTH,) * h, head_class=classify(head),
                       opening_degree=opening, home_key=key, metre=(4, 4), h=h,
                       table=table if table is not None else spin_tables()[h], unit=_UNIT)


def _table(operation: str, sections: Mapping[str, Mapping[object, int]], entry: Mapping[int, int] | None = None,
           h: int = 3) -> SpinTable:
    """The committed table at *h* with *operation*'s parameter *sections* (and its entry table) replaced."""
    base = spin_tables()[h]
    params = {name: dict(section) for name, section in base.params.items()}
    params[operation] = {**params[operation], **sections}
    entries = {**base.entry, operation: dict(entry)} if entry is not None else base.entry
    return dataclasses.replace(base, params=params, entry=entries)


def _draws(operation: Operation, ctx: SpinContext, incoming: int = 0) -> list[list[int] | None]:
    return [operation(incoming=incoming, rng=random.Random(seed), ctx=ctx) for seed in _SEEDS]


def _grid(operation: Operation) -> Iterator[tuple[SpinContext, int, list[int] | None]]:
    """Every (context, incoming, output) of the exhaustive contract grid."""
    for head in _HEADS:
        for key in _KEYS:
            for opening in _OPENINGS:
                ctx = _ctx(head, key, opening)
                for incoming in _INCOMING:
                    for seed in _SEEDS:
                        yield ctx, incoming, operation(incoming=incoming, rng=random.Random(seed), ctx=ctx)


def _contract(incoming: int, out: list[int]) -> None:
    """The operations' contract: entered off the incoming note, no zero interval, no cell stated three times."""
    assert out[0] != incoming, f"{out} enters on the incoming {incoming}"
    assert all(after != before for before, after in zip(out, out[1:])), f"{out} holds a zero interval"
    assert longest_sequence_statements(out) <= SEQUENCE_STATEMENTS_MAX, f"{out} states a cell three times"


def check_the_fixture_heads_are_admitted() -> None:
    """The fixture heads are heads the library draws."""
    admitted = library_shapes_by_count()
    assert all(head in {shape for shape, _count in admitted[len(head)]} for head in _HEADS)


def check_neighbour_levels_keeps_the_contract_exhaustively() -> None:
    """NEIGH over the whole grid: never None on the committed table; a neighbour, turn4 or turn5 about the entered
    note, in either first direction."""
    for _ctx_, incoming, out in _grid(neighbour_levels):
        assert out is not None
        _contract(incoming, out)
        assert tuple(level - out[0] for level in out) in _NEIGH_SHAPES, out


def check_pedal_levels_keeps_the_contract_exhaustively() -> None:
    """OSC over the whole grid: never None on the committed table; a pedal of an offered length on the entered note,
    struck every other note, under a moving voice that STEPS on one side of it a third or more away -- so two
    moving notes are never one pitch, and the line never alternates two pitches (a b a b)."""
    for ctx, incoming, out in _grid(pedal_levels):
        assert out is not None
        _contract(incoming, out)
        pedal, moving = out[0], out[1::2]
        assert len(out) in ctx.table.offered("osc", "length") and len(out) >= 5, out
        assert all(level == pedal for level in out[0::2]), out
        side = 1 if moving[0] > pedal else -1
        assert all((level - pedal) * side >= 2 for level in moving), out
        assert all(abs(after - before) == 1 for before, after in zip(moving, moving[1:])), out
        steps = [after - before for before, after in zip(out, out[1:])]
        assert not any(steps[i] == steps[i + 2] == -steps[i + 1] for i in range(len(steps) - 2)), out


def check_arpeggio_levels_keeps_the_contract_exhaustively() -> None:
    """ARP over the whole grid: 3-4 tones, every interval a third or wider, all of one triad or seventh chord, never
    its own tone two back, its first three tones three distinct letters, and never lying with the head in one
    triad. It is None only for the head sounding one letter (every chord holding that letter holds a triad the
    head lies in)."""
    refused: Counter[tuple[int, ...]] = Counter()
    for ctx, incoming, out in _grid(arpeggio_levels):
        if out is None:
            refused[ctx.head_levels] += 1
            continue
        _contract(incoming, out)
        assert len(out) in (3, 4) and all(abs(after - before) >= 2 for before, after in zip(out, out[1:])), out
        degrees = set(line_degrees(levels=out, opening_degree=ctx.opening_degree))
        assert any(degrees <= chord for chord in _TRIADS + _SEVENTHS), out
        assert all(out[i] != out[i - 2] for i in range(2, len(out))), out
        assert len(set(line_degrees(levels=out[:3], opening_degree=ctx.opening_degree))) == 3, out
        head = set(line_degrees(levels=ctx.head_levels, opening_degree=ctx.opening_degree))
        assert not any(head | degrees <= triad for triad in _TRIADS), (ctx.head_levels, out)
    assert set(refused) <= {_ONE_LETTER}, refused


def check_the_operations_draw_only_from_their_rng() -> None:
    """One seed, one output: nothing but the rng passed in is drawn from."""
    for operation in (neighbour_levels, pedal_levels, arpeggio_levels):
        assert _draws(operation, _ctx()) == _draws(operation, _ctx())


def check_neighbour_refuses_when_the_table_offers_no_form_or_direction() -> None:
    """MUST-REJECT: a table whose neigh forms are all zero, or which offers no direction, gives no figure."""
    no_form = _table("neigh", {"form": {"neighbour": 0, "turn4": 0, "turn5": 0}})
    no_way = _table("neigh", {"direction": {}})
    assert _draws(neighbour_levels, _ctx(table=no_form)) == [None] * len(_SEEDS)
    assert _draws(neighbour_levels, _ctx(table=no_way)) == [None] * len(_SEEDS)


def check_pedal_refuses_below_its_minimum() -> None:
    """MUST-REJECT: no pedal length offered; a five-note pedal (two moving notes) asked only to turn; a table
    offering a four-note pedal (the pedal struck twice) is refused outright. A turning draw on a five-note pedal is
    restricted away, never forced."""
    assert _draws(pedal_levels, _ctx(table=_table("osc", {"length": {}}))) == [None] * len(_SEEDS)
    turn_only = _table("osc", {"length": {5: 4}, "direction": {"turning": 7}})
    assert _draws(pedal_levels, _ctx(table=turn_only)) == [None] * len(_SEEDS)
    mostly_turning = _table("osc", {"length": {5: 4}, "direction": {"turning": 7, "up": 1}})
    for out in _draws(pedal_levels, _ctx(table=mostly_turning)):
        assert out is not None and out[3] - out[1] == 1, out
    with pytest.raises(AssertionError, match="struck at least three times"):
        pedal_levels(incoming=0, rng=random.Random(0), ctx=_ctx(table=_table("osc", {"length": {4: 3}})))


def check_arpeggio_refuses_below_three_tones() -> None:
    """MUST-REJECT: a table offering only arpeggios of five tones or more, or no quality, gives no 3-4-tone ARP."""
    long_only = _table("arp", {"length": {5: 18, 6: 8}})
    no_quality = _table("arp", {"quality": {"triad": 0, "seventh": 0}})
    assert _draws(arpeggio_levels, _ctx(table=long_only)) == [None] * len(_SEEDS)
    assert _draws(arpeggio_levels, _ctx(table=no_quality)) == [None] * len(_SEEDS)


def check_arpeggio_never_offers_the_heads_own_triad() -> None:
    """MUST-REJECT (Bob, prize_C_21_20: "outlines a single triad for its entire length"): with only the C major
    triad offered, the head C E G gets no arpeggio at all; so with only the seventh chords that hold it (on C and
    on A). DEFECT DEMONSTRATION that the exclusion is live: the same tables give the scale head C D E arpeggios
    of those chords, and the seventh on F (F A C E, no C major triad) is still offered after C E G."""
    for root, quality in ((1, "triad"), (1, "seventh"), (6, "seventh")):
        only = _table("arp", {"root": {root: 1}, "quality": {quality: 1}})
        assert _draws(arpeggio_levels, _ctx(head=(0, 2, 4), table=only)) == [None] * len(_SEEDS)
        scale = [out for out in _draws(arpeggio_levels, _ctx(head=(0, 1, 2), table=only)) if out is not None]
        assert scale, (root, quality)
    fourth = _table("arp", {"root": {4: 1}, "quality": {"seventh": 1}})
    arps = [out for out in _draws(arpeggio_levels, _ctx(head=(0, 2, 4), table=fourth)) if out is not None]
    assert arps and all(set(line_degrees(levels=out, opening_degree=1)) <= {4, 6, 1, 3} for out in arps)


def check_arpeggio_skips_only_its_own_tone_two_back() -> None:
    """MUST-REJECT: after the head C E G and an incoming B, the E-minor arpeggio entered on the G below rises to
    B -- a return to the incoming note, x then -x, which D006 allows. Skipping B as well would sound G E G', C-major
    letters only, and re-outline the head's triad."""
    minor = _table("arp", {"root": {3: 1}, "quality": {"triad": 1}, "length": {3: 1}, "shape": {"up": 1}},
                   entry={-2: 1})
    outs = {tuple(out) for out in _draws(arpeggio_levels, _ctx(head=(0, 2, 4), table=minor), incoming=-1)}
    assert outs == {(-3, -1, 2)}


def check_arpeggio_draws_only_an_offered_chord_holding_the_entered_note() -> None:
    """MUST-REJECT: with only the dominant seventh offered, every arpeggio lies in G B D F, and one entered off
    it has no chord to be (None)."""
    dominant = _table("arp", {"root": {5: 1}, "quality": {"seventh": 1}})
    outs = _draws(arpeggio_levels, _ctx(head=(0, 1, 2), table=dominant), incoming=2)
    assert any(out is None for out in outs) and any(out is not None for out in outs)
    assert all(set(line_degrees(levels=out, opening_degree=1)) <= {5, 7, 2, 4} for out in outs if out is not None)


def check_a_table_form_the_operations_do_not_author_is_refused() -> None:
    """MUST-REJECT: a regenerated table naming a neigh form, an arp shape or an osc direction no operation authors."""
    with pytest.raises(AssertionError, match="turn6"):
        neighbour_levels(incoming=0, rng=random.Random(0), ctx=_ctx(table=_table("neigh", {"form": {"turn6": 3}})))
    with pytest.raises(AssertionError, match="zigzag"):
        arpeggio_levels(incoming=0, rng=random.Random(0), ctx=_ctx(table=_table("arp", {"shape": {"zigzag": 3}})))
    with pytest.raises(AssertionError, match="sideways"):
        pedal_levels(incoming=0, rng=random.Random(0), ctx=_ctx(table=_table("osc", {"direction": {"sideways": 3}})))


def check_the_worked_neighbour() -> None:
    """P5: NEIGH (incoming C, turn4, entry -1) is B C B A. (Joined to the incoming C it reads C B C B -- x, -x, x
    -- which spin_seam.admissible refuses at the seam, so the chain redraws it.)"""
    table = _table("neigh", {"form": {"turn4": 1}, "direction": {"up": 1}}, entry={-1: 1})
    assert neighbour_levels(incoming=0, rng=random.Random(0), ctx=_ctx(table=table)) == [-1, 0, -1, -2]


def check_the_worked_arpeggio_keeps_its_two_back_rule() -> None:
    """P5: ARP (incoming E, V7, 4 notes, entry +1). Falling, it is F D B G; turning, F D B F or F B D G. P5's
    example F D B D is never drawn: its last D returns to the note two back, which P5's own rule forbids."""
    def arps(shape: str) -> set[tuple[int, ...]]:
        table = _table("arp", {"root": {5: 1}, "quality": {"seventh": 1}, "length": {4: 1}, "shape": {shape: 1}},
                       entry={1: 1})
        return {tuple(out) for out in _draws(arpeggio_levels, _ctx(head=(0, 1, 2), table=table), incoming=2)}
    assert arps("down") == {(3, 1, -1, -3)}
    assert arps("turning") == {(3, 1, -1, 3), (3, 6, 8, 4)}


def check_the_worked_pedal() -> None:
    """P5: OSC pedal on G, five notes, the moving voice rising: G B G C G or G C G D G above, G D G E G or
    G C G D G below -- P5's G C G D G among them, each drawn."""
    table = _table("osc", {"length": {5: 1}, "direction": {"up": 1}}, entry={4: 1})
    outs = Counter(tuple(out) for out in _draws(pedal_levels, _ctx(table=table)))
    assert set(outs) == {(4, 6, 4, 7, 4), (4, 7, 4, 8, 4), (4, 1, 4, 2, 4), (4, 0, 4, 1, 4)}


def check_gesture_legal_refuses_a_two_pitch_alternation_and_not_a_pedal() -> None:
    """The bound is live: gesture_legal refuses a hand-built alternation G B G B inside a line (D006), and not the
    pedal G B G C that pedal_levels lays."""
    def faults(levels: tuple[int, ...]) -> tuple[str, ...]:
        degrees = tuple(line_degrees(levels=levels, opening_degree=1))
        values = (_EIGHTH,) * (len(levels) - 2) + (Fraction(1, 16), Fraction(1, 4))
        return legality_faults(degrees, levels, values, "C", (4, 4))
    assert FAULT_ASYMMETRY in faults((0, 2, 4, 6, 4, 6, 4, 3))
    assert FAULT_ASYMMETRY not in faults((0, 2, 4, 6, 4, 7, 4, 3))


def check_defect_demonstration_the_canons_neighbour_tail_opens_on_the_incoming_note() -> None:
    """DEFECT DEMONSTRATION: after a note on degree 2, 4 or 6 the canons' neighbour tail seats its axis on the
    tonic-triad tone below and opens on the neighbour above it -- the incoming note again. NEIGH never does."""
    for incoming in (1, 3, 5):
        draw = Currency(currency("V.neighbour"), _UNIT, run_band("V.neighbour"), random.Random(0))
        tail = decorate(chord_tone_level(incoming, 1), currency=draw, budget_cells=16)
        assert tail[0][0] == incoming
        assert all(out is not None and out[0] != incoming for out in _draws(neighbour_levels, _ctx(), incoming))
