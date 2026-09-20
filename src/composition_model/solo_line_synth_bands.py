"""Hold a tiled synthesis to the family's BANDS (R10 stage S2; the tiling is `solo_line_synth_spans`).

`SynthSpans` checks that the architecture is coherent -- the spans tile the piece, the blocks do not
overlap, the close ends it and opens on the last block, the apex sits inside a dominant pedal. That
is structure, and it would pass for a piece nothing in the family resembles. This is the other half:
every quantity the family put a band on, measured on the REALISED bars and held to it.

WHY IT IS CHECKED HERE RATHER THAN DRAWN THERE. Four of these are not drawn at all -- the home
share, the bars per phase, the longest phase and the last block's placement are CONSEQUENCES of
quantities that were drawn independently, which is precisely the recombination R4 forbade and R9/R10
allowed. The bands are what stands in for R4's refusal: a recombination that lands outside one is
rejected (L021, L030), not nudged into range. A failure here is a draw that should not have been
made, and the message says which quantity and by how much, so the next question is always whether
the band or the draw is wrong.
"""
from __future__ import annotations

from common.domain_form_rules import FormRules
from common.domain_synth import SynthPlan
from common.domain_synth_spans import SynthSpans


def _within(*, value: float, band: tuple[float, float], what: str, where: str) -> None:
    assert band[0] <= value <= band[1], (
        f"{where}: {what} is {value}, outside the family's observed {band[0]} to {band[1]} -- the "
        f"draw is rejected rather than moved into range")


def _home_share(*, spans: SynthSpans, rules: FormRules, where: str) -> None:
    """How much of the realised piece stands at home -- a consequence of the departure and return."""
    home = sum(r.last_bar - r.first_bar + 1 for r in spans.regions if r.home)
    _within(value=round(home / spans.bars, 3), band=rules.home_share,
            what="the home share of the bars", where=where)


def _phases(*, spans: SynthSpans, rules: FormRules, where: str) -> None:
    """The tiling's own two bands: how long a phase runs on average, and the longest one."""
    lengths = [p.last_bar - p.first_bar + 1 for p in spans.phases]
    _within(value=round(spans.bars / len(lengths), 3), band=rules.bars_per_phase,
            what="the bars per phase", where=where)
    _within(value=round(max(lengths) / spans.bars, 3), band=rules.longest_phase,
            what="the longest phase as a fraction", where=where)
    assert min(lengths) >= rules.shortest_phase[0], (
        f"{where}: a phase of {min(lengths)} bars, under the family's shortest "
        f"{rules.shortest_phase[0]}")


def _regions(*, spans: SynthSpans, rules: FormRules, where: str) -> None:
    """Every away region's length, and the region count the mode attests."""
    for region in spans.regions:
        if region.home:
            continue
        _within(value=round((region.last_bar - region.first_bar + 1) / spans.bars, 3),
                band=rules.away_length, what=f"the {region.degree} region's length", where=where)


def _blocks(*, spans: SynthSpans, rules: FormRules, where: str) -> None:
    """Each block where the family puts it, and the dominant ones long enough to be heard."""
    for index, block in enumerate(spans.blocks):
        _within(value=round((block.first_bar - 1) / spans.bars, 3), band=rules.block_at[index],
                what=f"pedal block {index + 1}'s placement", where=where)
    dominant = [b for b in spans.blocks if b.home_dominant]
    _within(value=len(dominant), band=rules.dominant_count,
            what="how many blocks carry the home dominant", where=where)
    for block in dominant:
        _within(value=round((block.first_bar - 1) / spans.bars, 3), band=rules.dominant_at,
                what="a dominant pedal's placement", where=where)
        _within(value=block.last_bar - block.first_bar + 1, band=rules.dominant_bars,
                what="a dominant pedal's length", where=where)


def check_spans(*, spans: SynthSpans, plan: SynthPlan, rules: FormRules) -> None:
    """Every band the family states, measured on the realised bars."""
    where = f"{plan.where} at {spans.bars} bars"
    assert len(spans.regions) == rules.mode(plan.mode).regions, (
        f"{where}: {len(spans.regions)} key regions, but a {plan.mode} prelude has "
        f"{rules.mode(plan.mode).regions}")
    _within(value=next(r.last_bar for r in spans.regions if r.home) + 1,
            band=rules.first_departure, what="the first departure's bar", where=where)
    _within(value=spans.close[1] - spans.close[0] + 1, band=rules.close_bars,
            what="the close's length", where=where)
    _home_share(spans=spans, rules=rules, where=where)
    _phases(spans=spans, rules=rules, where=where)
    _regions(spans=spans, rules=rules, where=where)
    _blocks(spans=spans, rules=rules, where=where)
