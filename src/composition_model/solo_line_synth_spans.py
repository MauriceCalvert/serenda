"""Tile a synthesised architecture into BARS (R10 stage S2; the draws are `solo_line_synth_draw`).

    synth_spans(plan=..., rules=..., bars=...) -> SynthSpans

Three steps, in this order and for a reason: `solo_line_synth` draws what `(slice, seed, mode)`
decides, `solo_line_synth_draw` draws what the LENGTH constrains, and this turns the second into bar
ranges and hands the result to `solo_line_synth_bands` to be judged. Drawing, tiling and judging stay
apart so that a failure says which of the three it was.

THE FRACTION CONVENTION IS THE MINE'S. A position `at` is `(first_bar - 1) / bars`, which is how
`arc.yaml` states every one of them -- BWV 1007's second block at 0.357 of 42 bars is bar 16, its
third at 0.857 is bar 37, BWV 1009's second at 0.5 of 88 is bar 45. Reading it any other way moves
every placement by a bar.

WHAT IS DERIVED RATHER THAN DRAWN. The last pedal block's first bar IS the close's first bar (a
law), so the close's length places it. The apex is not placed at all: the law says it sounds inside
a home-dominant block and `form.yaml` refuses an apex position outright, so the window returned here
is that block's own span and the line may reach its ceiling anywhere in it.

A draw that cannot be tiled at this length is REJECTED, never squeezed (L021, L030).
"""
from __future__ import annotations

from common.domain_form_rules import FormRules
from common.domain_synth import SynthForm, SynthPedal, SynthPlan
from common.domain_synth_spans import SynthBlock, SynthRegion, SynthSpan, SynthSpans
from composition_model.solo_line_synth_bands import check_spans
from composition_model.solo_line_synth_draw import draw_form

# The family's phase names are per piece and positional only at the ends (`form.yaml`
# laws.positional_phase_vocabulary), so only those two are named and the rest share one word.
_OPENING, _CLOSE, _MIDDLE = "opening", "close", "spin"


def bar_at(*, fraction: float, bars: int) -> int:
    """The 1-based bar a mined fraction names: the mine's own `(first_bar - 1) / bars`, inverted."""
    return round(fraction * bars) + 1


def _step(*, parts: list[int], index: int, total: int, floor: int) -> None:
    """Move one bar towards `total`, never taking a part below its floor."""
    if sum(parts) < total:
        parts[index] += 1
        return
    if sum(parts) > total and parts[index] > floor:
        parts[index] -= 1


def _cut(*, weights: tuple[float, ...], total: int, floor: int, what: str) -> tuple[int, ...]:
    """Split `total` bars across `weights` as whole bars, by LARGEST REMAINDER.

    S3.2 first said to round each share and put the residue on the longest part. That is right for a
    residue of a bar or two and wrong here: with eight to twelve phases and a three-bar floor the
    residue is routinely several bars, and giving them all to one phase pushed the longest phase
    outside the family's own 0.127-0.193 in about one draw in six. Handing the bars out one at a
    time to the largest fractional remainders is the same intent -- these shares, in whole bars --
    without inventing a long phase the shares never asked for."""
    assert total >= floor * len(weights), (
        f"{what}: {total} bars cannot hold {len(weights)} parts of at least {floor}")
    share = sum(weights)
    exact = [total * weight / share for weight in weights]
    parts = [max(floor, int(value)) for value in exact]
    order = sorted(range(len(parts)), key=lambda index: exact[index] % 1, reverse=True)
    for index in order * (abs(total - sum(parts)) + 1):
        _step(parts=parts, index=index, total=total, floor=floor)
    assert min(parts) >= floor and sum(parts) == total, (
        f"{what}: {parts} does not split {total} bars with every part at least {floor}")
    return tuple(parts)


def _ranges(*, parts: tuple[int, ...], first: int) -> list[tuple[int, int]]:
    """Consecutive 1-based inclusive bar ranges of the given lengths."""
    out: list[tuple[int, int]] = []
    at = first
    for length in parts:
        out.append((at, at + length - 1))
        at += length
    return out


def _phases(*, form: SynthForm, rules: FormRules) -> tuple[SynthSpan, ...]:
    parts = _cut(weights=form.phase_shares, total=form.bars, floor=rules.shortest_phase[0],
                 what="the phases")
    spans = _ranges(parts=parts, first=1)
    return tuple(
        SynthSpan(name=_OPENING if index == 0 else (_CLOSE if index == len(spans) - 1 else _MIDDLE),
                  first_bar=first, last_bar=last)
        for index, (first, last) in enumerate(spans))


def _regions(*, plan: SynthPlan, form: SynthForm) -> tuple[SynthRegion, ...]:
    home, away = plan.itinerary[0], plan.itinerary[1:-1]
    parts = _cut(weights=form.away_shares, total=form.final_return - form.first_departure, floor=1,
                 what="the away regions")
    middle = _ranges(parts=parts, first=form.first_departure)
    return ((SynthRegion(degree=home, first_bar=1, last_bar=form.first_departure - 1, home=True),)
            + tuple(SynthRegion(degree=degree, first_bar=first, last_bar=last, home=False)
                    for degree, (first, last) in zip(away, middle, strict=True))
            + (SynthRegion(degree=home, first_bar=form.final_return, last_bar=form.bars, home=True),))


def _block(*, pedal: SynthPedal, first: int, bars: int) -> SynthBlock:
    length = pedal.bars if pedal.bars is not None else round(pedal.share * bars)
    assert length >= 1, f"a pedal block of {pedal.share} of {bars} bars rounds to nothing"
    return SynthBlock(first_bar=first, last_bar=first + length - 1,
                      home_dominant=pedal.home_dominant)


def _blocks(*, form: SynthForm) -> tuple[SynthBlock, ...]:
    close_opens = form.bars - form.close_bars + 1
    firsts = [bar_at(fraction=p.at, bars=form.bars) for p in form.pedals[:-1]] + [close_opens]
    return tuple(_block(pedal=pedal, first=first, bars=form.bars)
                 for pedal, first in zip(form.pedals, firsts, strict=True))


def synth_spans(*, plan: SynthPlan, rules: FormRules, bars: int) -> SynthSpans:
    """The synthesised architecture at this length, or an assert naming what would not fit."""
    form = draw_form(plan=plan, rules=rules, bars=bars)
    blocks = _blocks(form=form)
    dominant = next(block for block in blocks if block.home_dominant)
    spans = SynthSpans(bars=bars, phases=_phases(form=form, rules=rules),
                       regions=_regions(plan=plan, form=form), blocks=blocks,
                       close=(bars - form.close_bars + 1, bars),
                       apex_bars=(dominant.first_bar, dominant.last_bar))
    check_spans(spans=spans, plan=plan, rules=rules)
    return spans
