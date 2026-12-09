"""The imitative journey's RESERVATION: the bars each key area must hold, imposed on the arrival DRAW
(fingerprints W1 S4.7) and solved for the body's length floor (S4.7a).

The rule: the journey reserves, for EACH key area, exactly what the development draw's fit check
(`development_tiler.lay_out`) will demand of it -- never a fraction of a total, never a tunable.

  * Every area holds its opening ground: one subject statement and the shortest renderable
    episode (`minimum`), plus -- since #0490 took the invention out of the continuous class -- the
    CARRIED interior cadence that resolves at the next arrival minus one. The tiler tiles around
    those cadence bars, so an area that did not pay for them is an area no block fits in.
  * The FAR POINT's area opens on the pile the exhibition ledger owes there
    (`development_draw.spaced_pile_opener`), which is longer than `minimum` by one entry per piled
    combination, and by an episode for every extra WAVE the pile breaks into when its strettos
    cannot run back to back (`planner.pile_waves`, operator ruling 2026-09-28). The cadence bar is
    still the cadence's. The last wave also gets room for a longer episode if
    another floor-length gap would exceed W1. The pile's excess is ON TOP of the
    uniform area, never in competition with it (the O3 fix, 2026-09-23: sinfonia C/1's 21-bar body
    sat on the uniform floor, its Em far point got 3 bars against a 4-bar pile opener, and all 64
    walks were refused).
  * The first arrival sits a full uniform area past the exposition; the LAST area carries the
    return statement, its link, the peroration and the dominant preparation of the close.
  * SOME area -- whichever the jitter makes room in -- holds the walk's shortest SEQUENCE panel past
    its own bound (`any_area_extra_bars`, toccata_implement.md S4g.2): every walk of the inventions
    grammar carries a sequence, and a journey that spread its development evenly left no area that
    could seat one, so the fugue planner refused a quarter of all seeds whatever the subject
    (S4g.1). The arrival draw is conditioned on it, never an arrival moved afterwards.

`brief.subject_length_bars` is the frame the subject library is INDEXED by, so it is the
statement's length; `ImitativeModel.build_spans` asserts the identity against the drawn pair. The
PILE is the pair's -- how many self and mirror strettos it certifies -- so the reservation reads the
same ledger `build_spans` places (`exhibition_ledger.ledger_for`), and the far point by the same
rule the draw stacks it at (`development_stations.far_point_index`). A journey that never leaves
home (every canon, which inherits this reservation with the imitative material) has no far point,
reserves no pile and never builds the ledger here.
"""
from __future__ import annotations

from common.constants import CADENCE_TEMPLATES_PATH, DOMINANT_PREP_BARS_FINAL, MIN_EPISODE_BARS
from common.domain import GeneratedSubjectPair, ResolvedBrief
from cadence.cadence_interior_span import interior_arrival_bars
from composition_model.woven import is_woven
from planner.development_draw import spaced_pile_opener
from planner.development_ruler import bach_bound
from planner.development_grammar import development_grammar
from planner.development_panels import load_panel_corpus, shortest_sequence_panel
from planner.development_stations import far_point_index
from planner.exhibition_ledger import ledger_for
from planner.development_exchange import exchange_area_counts, exchange_panel_lengths
from planner.key_planner import arrival_count, merged_keys
from planner.key_planner_arrival_jitter import JourneyBounds
from planner.pile_waves import pile_waves


def imitative_journey_bounds(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
) -> JourneyBounds:
    """The five bounds the imitative journey's arrival draw is held to, as `allocate_key_bars`
    keywords: the uniform area, the last area, the first arrival, the far point's extra, and the
    room one area must hold for a sequence panel (the draw conditioned on it, S4g.2)."""
    entry_bars: int = brief.subject_length_bars
    min_area: int = entry_bars + MIN_EPISODE_BARS + interior_arrival_bars(
        brief=brief, templates_path=CADENCE_TEMPLATES_PATH)
    # The journey index of the far point's opening arrival, over the MERGED keys -- the indices
    # `allocate_key_bars` places.
    far: int | None = far_point_index(keys=merged_keys(keys=brief.subject_key_path))
    extras, sequence_room = _panel_room(brief=brief, pair=pair, entry_bars=entry_bars)
    # A home-only journey (every canon) has no arrival, so no rigid run to bound and no
    # device_grammar slice to read it from: the ruler is consulted only where a development exists.
    rigid_run_gaps: int = (
        bach_bound(slice_name=brief.device_grammar) + 1 if arrival_count(keys=brief.subject_key_path) else 0)
    if far is not None:
        extras[far] = extras.get(far, 0) + _pile_extra(brief=brief, pair=pair, entry_bars=entry_bars)
    return JourneyBounds(
        min_area_bars=min_area,
        last_area_min_bars=2 * entry_bars + MIN_EPISODE_BARS + max(
            DOMINANT_PREP_BARS_FINAL, brief.woven_idioms.closing_episode_bars),
        # The exposition, then one whole area: the first arrival sits a full `min_area` past the
        # exposition, written as that term so the two cannot drift (the bug this line carried
        # until 2026-09-19 was exactly a restatement that had).
        first_arrival_min_bar=1 + brief.thematic_voices * entry_bars + min_area + extras.pop(0, 0),
        # No far point, no pile to seat: a ledger that owes one anyway is refused by name where
        # the pile is sized (`development_cells.pile_size_for`), never here.
        area_extra_bars=extras,
        # SOME area holds the walk's shortest sequence panel past its own ground (S4g.2): a journey
        # with an arrival has a development, and every walk of the inventions grammar carries a
        # sequence. A home-only journey (every canon) has no development and reserves none.
        any_area_extra_bars=sequence_room,
        # Fixed equal gaps across tight areas are the W1 ruler's run, bound + 1 of them.
        rigid_gap_bars=entry_bars + MIN_EPISODE_BARS,
        rigid_run_gaps=rigid_run_gaps,
    )


def _panel_room(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, entry_bars: int,
) -> tuple[dict[int, int], int]:
    arrivals = arrival_count(keys=brief.subject_key_path)
    if arrivals == 0:
        return {}, 0
    corpus = load_panel_corpus(slice_name=brief.device_grammar, grammar=development_grammar(brief=brief))
    exchanges = len(ledger_for(brief=brief, pair=pair).exchanges()) if pair is not None else 0
    if exchanges:
        lengths = exchange_panel_lengths(corpus=corpus, entry_bars=entry_bars, floor=MIN_EPISODE_BARS)
        assert lengths, f"{brief.device_grammar} has no playable exchange sequences."
        quotas = exchange_area_counts(corpus=corpus, areas=arrivals + 1, exchanges=exchanges)
        return {area: count * max(lengths.values()) for area, count in quotas.items()}, 0
    return {}, shortest_sequence_panel(corpus=corpus, entry_bars=entry_bars, floor=MIN_EPISODE_BARS)


def _pile_extra(*, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, entry_bars: int) -> int:
    """What the far point's opening ground needs past `minimum`: one entry per combination the
    ledger piles there and any W1 spacing reserve in addition to an episode per extra wave (`pile_waves`), and 0 when it piles none."""
    assert pair is not None, (
        f"the {'-'.join(brief.subject_key_path)} journey has a far point, and the imitative "
        f"reservation sizes its area by the pile the pair's certified strettos owe there, so it "
        f"needs the subject pair: formal_planner must pass the pair it plans the spans with")
    waves: tuple[int, ...] = pile_waves(
        ledger=ledger_for(brief=brief, pair=pair), pair=pair, entry_bars=entry_bars,
        woven=is_woven(brief=brief, pair=pair))
    opener: int = spaced_pile_opener(
        waves=waves, entry_bars=entry_bars, slice_name=brief.device_grammar)
    return opener - (entry_bars + MIN_EPISODE_BARS)
