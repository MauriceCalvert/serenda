# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; the chain's values are grid cells of _UNIT

"""The library spin chain (counterpoint.spin_chain, spin_chain_kinds, spin_chain_leftover, spin_chain_extend;
subject_quality_first.md P6 and addendum A6, the RUN extension decided 2026-09-30): its structure over seeded
chains on the committed spin tables, and every refusal on fixture tables derived from them. Properties only,
never past output (E008)."""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants import LIBRARY_LINE_RESTRIKE_MAX, SPIN_RESTATEMENT_OPERATIONS
from counterpoint import spin_chain
from counterpoint.line_restrikes import restrikes
from counterpoint.spin_chain import SpinChain, draw_chain
from counterpoint.spin_chain_extend import extended
from counterpoint.spin_chain_leftover import ChainSlot, lay_exact, seated
from counterpoint.spin_seam import SpinContext, admissible, clean_seam
from counterpoint.spin_table import SPIN_BANDS, SpinTable, band_of, spin_tables
from counterpoint.spin_line import block_seams
from theory.metric_grid import MetricState, state_after

_UNIT: Fraction = Fraction(1, 16)
_EIGHTH: Fraction = Fraction(1, 8)
_METRE: tuple[int, int] = (4, 4)
_HELD: int = 4                       # a crotchet breath, in cells
_CLOSE: int = 6                      # an 8th lead and a crotchet final, in cells
_CELLS_PER_BAR: int = 16
# One fixture head per head length, with its class: a broken chord, a scale, a turn, an arch.
_HEADS: tuple[tuple[tuple[int, ...], str], ...] = (
    ((0, 2, 4), "arpeggio"), ((0, 1, 2, 3), "scale"), ((0, -1, 0, 1, 2), "neighbour"),
    ((0, 2, 4, 2, 0, -1), "arpeggio"))
_BROKEN_HEADS: frozenset[str] = frozenset({"arpeggio", "octave_frame"})
_SEEDS: range = range(120)


def _ctx(head: tuple[int, ...], cls: str, key: str = "C", opening: int = 1,
         table: SpinTable | None = None) -> SpinContext:
    h = len(head)
    return SpinContext(head_levels=head, head_values=(_EIGHTH,) * h, head_class=cls, opening_degree=opening,
                       home_key=key, metre=_METRE, h=h, table=table or spin_tables()[h], unit=_UNIT)


def _frame(ctx: SpinContext, bars: int) -> tuple[int, str]:
    """(the chain's budget in cells, its band): a *bars*-bar frame less the head and the close, the band read
    from the continuation's duration (head excluded, close included), as the composer reads it."""
    after_head: int = bars * _CELLS_PER_BAR - sum(int(v / _UNIT) for v in ctx.head_values)
    return after_head - _CLOSE, band_of(after_head * _UNIT)


def _chains() -> list[tuple[SpinContext, int, SpinChain]]:
    """Every chain drawn over the fixture heads x C/Am x openings 1/5 x 1- and 2-bar frames x the seeds."""
    out: list[tuple[SpinContext, int, SpinChain]] = []
    for head, cls in _HEADS:
        for key in ("C", "Am"):
            for opening in (1, 5):
                ctx = _ctx(head, cls, key, opening)
                for bars in (1, 2):
                    budget, band = _frame(ctx, bars)
                    if budget <= 0:          # a head that leaves no spin time: the caller refuses it
                        continue
                    for seed in _SEEDS:
                        chain = draw_chain(ctx=ctx, budget=budget, band=band, held=_HELD, rng=random.Random(seed))
                        if chain is not None:
                            out.append((ctx, budget, chain))
    return out


def check_every_chain_keeps_its_structure() -> None:
    """Over the seeded chains: the time is exactly the budget and every value seats from where the head ends;
    no two adjacent slots share a kind; a restatement operation at most once; at most one broken-chord figure (ARP,
    and after an arpeggio or octave_frame head any restatement); no more distinct kinds than drawn; every slot
    enters off the incoming note and holds no zero interval; the whole line re-strikes no more than the cap.
    Non-vacuous: hundreds of chains, both frame lengths, some holding a breath."""
    chains = _chains()
    assert len(chains) > 1000, f"only {len(chains)} chains laid: the property batch would be vacuous"
    held = 0
    for ctx, budget, chain in chains:
        kinds = [slot.kind for slot in chain.slots]
        assert sum(chain.cells) == budget
        assert seated(cells=chain.cells, state=state_after(values=ctx.head_values, metre=ctx.metre),
                      unit=ctx.unit) == chain.state
        assert all(a != b for a, b in zip(kinds, kinds[1:])), kinds
        assert all(kinds.count(operation) <= 1 for operation in SPIN_RESTATEMENT_OPERATIONS), kinds
        broken = {"arp", *(SPIN_RESTATEMENT_OPERATIONS if ctx.head_class in _BROKEN_HEADS else ())}
        assert sum(kind in broken for kind in kinds) <= 1, kinds
        assert len(set(kinds)) <= chain.k, (kinds, chain.k)
        line: list[int] = list(ctx.head_levels)
        for slot in chain.slots:
            assert slot.levels[0] != line[-1] and all(b != a for a, b in zip(slot.levels, slot.levels[1:])), slot
            line.extend(slot.levels)
        assert restrikes(line, None) <= LIBRARY_LINE_RESTRIKE_MAX
        held += chain.hold is not None
    assert held > 0, "no chain held a breath: the hold property would be vacuous"


def check_a_chain_is_a_pure_function_of_its_stream() -> None:
    ctx = _ctx(*_HEADS[1])
    budget, band = _frame(ctx, 2)
    first = [draw_chain(ctx=ctx, budget=budget, band=band, held=_HELD, rng=random.Random(s)) for s in range(40)]
    again = [draw_chain(ctx=ctx, budget=budget, band=band, held=_HELD, rng=random.Random(s)) for s in range(40)]
    assert first == again and any(first)


def check_a_k_table_offering_only_zero_is_refused() -> None:
    """MUST-REJECT: k = 0 is measured and never offered (a head with no spin is 'a head and a full stop')."""
    head, cls = _HEADS[0]
    table = spin_tables()[len(head)]
    zero = replace(table, k={band: {0: 5} for band in SPIN_BANDS})
    ctx = _ctx(head, cls, table=zero)
    budget, band = _frame(ctx, 1)
    with pytest.raises(AssertionError, match="k = 0 is never offered"):
        draw_chain(ctx=ctx, budget=budget, band=band, held=_HELD, rng=random.Random(0))


def check_a_kind_that_cannot_be_laid_is_struck(monkeypatch: pytest.MonkeyPatch) -> None:
    """An operation that never lays is struck and another kind laid: no chain holds it, and chains are still laid."""
    monkeypatch.setitem(spin_chain._OPERATIONS, "run", lambda **_: None)
    chains = _chains()
    assert chains and all("run" not in {slot.kind for slot in chain.slots} for _c, _b, chain in chains)


def check_a_operation_entered_only_by_the_unison_is_never_offered() -> None:
    """An operation whose only entries are unisons is not drawable (A9) and never appears in a chain."""
    head, cls = _HEADS[1]
    table = spin_tables()[len(head)]
    unison = replace(table, entry={**table.entry, "neigh": {0: 9}})
    assert not unison.drawable("neigh")
    ctx = _ctx(head, cls, table=unison)
    for bars in (1, 2):
        budget, band = _frame(ctx, bars)
        assert budget > 0
        for seed in _SEEDS:
            chain = draw_chain(ctx=ctx, budget=budget, band=band, held=_HELD, rng=random.Random(seed))
            assert chain is None or "neigh" not in {slot.kind for slot in chain.slots}


def check_no_breath_when_the_census_holds_none() -> None:
    """A hold[band] of no held subject never places a breath (presence drawn at held:total, A2)."""
    head, cls = _HEADS[1]
    table = spin_tables()[len(head)]
    dry = replace(table, hold={band: {"held": 0, "total": 10} for band in SPIN_BANDS})
    ctx = _ctx(head, cls, table=dry)
    for bars in (1, 2):
        budget, band = _frame(ctx, bars)
        assert budget > 0
        for seed in _SEEDS:
            chain = draw_chain(ctx=ctx, budget=budget, band=band, held=_HELD, rng=random.Random(seed))
            assert chain is None or chain.hold is None


def check_lay_exact_refuses_an_unreachable_total() -> None:
    """MUST-REJECT: three notes of 16ths and 8ths can make neither 2 nor 100 cells; a reachable total is exact."""
    state = MetricState(metre=_METRE)
    rng = random.Random(0)
    assert lay_exact(figure="F.scale", n=3, total=2, state=state, unit=_UNIT, rng=rng) is None
    assert lay_exact(figure="F.scale", n=3, total=100, state=state, unit=_UNIT, rng=rng) is None
    laid = lay_exact(figure="F.scale", n=3, total=4, state=state, unit=_UNIT, rng=rng)
    assert laid is not None and sum(laid) == 4 and len(laid) == 3


def check_the_absorber_prefers_the_last_run() -> None:
    """The leftover's slot is the chain's last RUN, else its last NEIGH, else none (A6 as amended)."""
    def slot(kind: str) -> ChainSlot:
        return ChainSlot(kind=kind, levels=(1, 2, 3), cells=(1, 1, 1), figure="F.scale")
    assert spin_chain._absorber([slot("run"), slot("neigh"), slot("arp")]) == 0
    assert spin_chain._absorber([slot("neigh"), slot("arp"), slot("neigh")]) == 2
    assert spin_chain._absorber([slot("arp"), slot("seq")]) is None


def _run_then_arp(ctx: SpinContext) -> tuple[ChainSlot, ...]:
    """A RUN rising from E to G, then a broken chord a third above it: a chain the extension can lengthen."""
    return (ChainSlot(kind="run", levels=(5, 6, 7), cells=(1, 1, 1), figure="F.scale"),
            ChainSlot(kind="arp", levels=(9, 7, 4), cells=(2, 2, 2), figure="F.arpeggio"))


def check_the_extension_continues_the_run_and_moves_what_follows() -> None:
    """An absorbing RUN extends by step in its own direction to a longer length Bach's run.length offers; the
    slot after it moves with it, so its seam keeps its interval; the run takes its time plus the leftover
    exactly; the line still joins under the seam predicate slot by slot."""
    ctx = _ctx((0, 2, 4), "arpeggio")
    slots = _run_then_arp(ctx)
    start = state_after(values=ctx.head_values, metre=ctx.metre)
    grown = None
    for seed in range(40):
        grown = extended(slots=slots, index=0, extra=5, state=start, ctx=ctx, tries=8, rng=random.Random(seed))
        if grown is not None:
            break
    assert grown is not None, "the extension never lengthened a rising run by five cells"
    run, arp = grown
    more = len(run.levels) - 3
    assert more > 0 and run.levels == tuple(5 + i for i in range(len(run.levels)))
    assert len(run.levels) in ctx.table.offered("run", "length")
    assert arp.levels == tuple(level + more for level in slots[1].levels)
    assert arp.levels[0] - run.levels[-1] == slots[1].levels[0] - slots[0].levels[-1]
    assert sum(run.cells) == 3 + 5 and arp.cells == slots[1].cells
    line: list[int] = list(ctx.head_levels)
    for slot in grown:
        assert admissible(line_levels=line, cand_levels=slot.levels, ctx=ctx,
                          restatement=slot.kind in SPIN_RESTATEMENT_OPERATIONS, leap_fill_seam=False)
        line.extend(slot.levels)


def check_only_a_run_extends() -> None:
    """MUST-REJECT: the extension lengthens a RUN and nothing else."""
    ctx = _ctx((0, 2, 4), "arpeggio")
    slots = _run_then_arp(ctx)
    start = state_after(values=ctx.head_values, metre=ctx.metre)
    with pytest.raises(AssertionError, match="only a RUN extends"):
        extended(slots=slots, index=1, extra=4, state=start, ctx=ctx, tries=8, rng=random.Random(0))


def check_a_run_at_its_longest_does_not_extend() -> None:
    """MUST-REJECT: a run already as long as any Bach wrote at this head length has no longer length to draw."""
    ctx = _ctx((0, 2, 4), "arpeggio")
    longest = max(n for n in ctx.table.offered("run", "length") if isinstance(n, int))
    run = ChainSlot(kind="run", levels=tuple(5 - i for i in range(longest)), cells=(1,) * longest, figure="F.scale")
    start = state_after(values=ctx.head_values, metre=ctx.metre)
    assert extended(slots=(run,), index=0, extra=4, state=start, ctx=ctx, tries=8, rng=random.Random(0)) is None


def _run_then_sequence(ctx: SpinContext, length: int) -> tuple[tuple[ChainSlot, ...], SpinContext]:
    """In C major after the head C E G: a RUN rising A B C, then a SEQ_NEW of the neighbour cell E F E stated
    again a fourth higher -- its block seam E-A a perfect fourth -- with a spin table whose run.length offers
    only *length*, so the extension can move what follows by exactly one number of steps."""
    params = {**ctx.table.params, "run": {**ctx.table.params["run"], "length": {length: 5}}}
    one = replace(ctx, table=replace(ctx.table, params=params))
    return (ChainSlot(kind="run", levels=(5, 6, 7), cells=(1, 1, 1), figure="F.scale"),
            ChainSlot(kind="seq_new", levels=(2, 3, 2, 5, 6, 5), cells=(1,) * 6, figure="F.scale")), one


def check_an_extension_that_alters_a_moved_block_seam_is_refused() -> None:
    """MUST-REJECT (A7 falsifier trip, census 2026-09-30): lengthening the run by one step moves the SEQ_NEW up
    a step, and its block seam E-A becomes F-B, an augmented fourth -- the entry seam stays clean (a falling
    sixth), so only the block-seam replay refuses it. Moved by two steps (G-C) it is clean and the extension
    lays."""
    head = _ctx((0, 2, 4), "arpeggio")
    start = state_after(values=head.head_values, metre=head.metre)
    slots, one_step = _run_then_sequence(head, 4)
    assert all(extended(slots=slots, index=0, extra=5, state=start, ctx=one_step, tries=8,
                        rng=random.Random(seed)) is None for seed in range(40))
    slots, two_steps = _run_then_sequence(head, 5)
    grown = [extended(slots=slots, index=0, extra=5, state=start, ctx=two_steps, tries=8, rng=random.Random(seed))
             for seed in range(40)]
    laid = [g for g in grown if g is not None]
    assert laid, "the two-step extension never laid: the must-reject half above would be vacuous"
    for run, sequence in laid:
        line = [*head.head_levels, *run.levels, *sequence.levels]
        at = len(head.head_levels) + len(run.levels)
        assert sequence.levels[0] == 4 and all(
            clean_seam(levels=line, at=at + b, ctx=two_steps, restatement=True, leap_fill_seam=False)
            for b in block_seams(len(sequence.levels)))
