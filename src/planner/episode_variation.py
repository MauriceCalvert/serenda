# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The walked episodes' AUTHORED variation, drawn at plan time (docs/Tier3_Design/toccata/toccata_implement.md S4c
items 2, 5 and 6; the capriccio's fugue alone, where its brief names a restatement slice; "" plans the walk as before):

- MATERIAL (item 6; filler S7 rule 10: in 5 of the nine fugues the filler shares the ideas' rhythm and interval mix,
  not their order): every line of the complex VARIED (`paired_vary.vary`, rhythm kept, intervals at the mined odds),
  legal in the episode's key; the walk cuts its runs' windows from these lines first (`weave_walk_fill`).
- LAPS (item 2, "little excursions"): each run bar's second lap is the chain's second unit, varied at Bach's link-2
  odds (`link_rules`, exact 51 : varied 14 over the gaps and sequences of the toccatas), by the mined count of
  strikes, at the join at the mined share. A lapped bar is a two-unit chain, so the excursion kind (free units, then
  the model again) has no room here: it is the capriccio body's (`sequence_link_variation`).
- RETURN (item 5; 5 of the nine fugues bring a whole sequence back, `link_rules.returns`): at those odds the last
  development episode of three bars or more restates the first such episode ending `return_gap_bars` or more before
  it (the walk ranks the earlier episode's runs first, transposed: `weave_ep_authored`).

Seeded on the piece (A005, `SEED_EPISODE_VARIATION_SALT`), episodes in plan order; each drawn fact is traced.
"""
import random
from dataclasses import replace

from common.constants_form import SEED_EPISODE_VARIATION_SALT
from common.domain import EpisodeSpec, GeneratedSubjectPair
from common.domain_development import PREP_DEVICE
from paired_ideas.paired_idea import chance, draw
from paired_ideas.paired_rules import PairedRules, load_rules
from planner.entry_variation import SLICES, complex_lines, drawn_levels
from planner.link_rules import EXACT, VARIED, LinkRules, load_links, position
from tracer import Tracer

_RETURN_MIN_BARS: int = 3       # a sequence that can return: two lapped bars and the landing
_SECOND_LAP: int = 2            # a lapped bar's second unit is its chain's second link


def _laps(ep: EpisodeSpec, links: LinkRules, rng: random.Random) -> tuple[tuple[int, bool], ...]:
    """Per run bar (every bar but the landing), the second lap: (0, False) plain, else (strikes, at the join)."""
    odds: dict[str, int] = {k: links.by_link[position(_SECOND_LAP)][k] for k in (EXACT, VARIED)}
    out: list[tuple[int, bool]] = []
    for _bar in range(ep.bars - 1):
        varied: bool = draw(odds, rng) == VARIED
        out.append((draw(links.strikes_changed, rng), chance(links.join_only, rng)) if varied else (0, False))
    return tuple(out)


def _material(ep: EpisodeSpec, pair: GeneratedSubjectPair, rules: PairedRules, rng: random.Random
              ) -> tuple[tuple[int, ...], ...] | None:
    """Every line of the complex varied in the episode's key; None where no line could be."""
    lines = complex_lines(pair)
    drawn = tuple(drawn_levels(line, ep.from_key, pair.metre, rules, rng) for line in lines)
    return None if all(d == line[0] for d, line in zip(drawn, lines)) else drawn


def _returning(episodes: list[EpisodeSpec], links: LinkRules) -> tuple[int, int] | None:
    """(the returning episode, the one it restates), plan indices, or None where no pair qualifies."""
    long = [i for i, ep in enumerate(episodes) if ep.bars >= _RETURN_MIN_BARS and ep.device != PREP_DEVICE]
    if len(long) < 2:
        return None
    last = long[-1]
    first = next((i for i in long if episodes[i].start_bar + episodes[i].bars + links.return_gap_bars
                  <= episodes[last].start_bar), None)
    return None if first is None else (last, first)


def vary_episodes(*, episodes: list[EpisodeSpec], pair: GeneratedSubjectPair, slice_name: str, seed: int,
                  tracer: Tracer) -> list[EpisodeSpec]:
    """*episodes* with their drawn material, laps and return (module docstring); unchanged when *slice_name* is ""."""
    if not slice_name:
        return episodes
    assert slice_name in SLICES, f"restatement_variation {slice_name!r} names no mined slice; one of {sorted(SLICES)}"
    rules: PairedRules = load_rules(SLICES[slice_name])
    links: LinkRules = load_links()
    rng: random.Random = random.Random(seed + SEED_EPISODE_VARIATION_SALT)
    out: list[EpisodeSpec] = [replace(ep, material=_material(ep, pair, rules, rng), laps=_laps(ep, links, rng))
                              for ep in episodes]
    back = _returning(out, links) if chance(links.returns, rng) else None
    if back is not None:
        out[back[0]] = replace(out[back[0]], returns=back[1])
    for ep in out:
        varied: list[int] = [ep.start_bar + u for u, (k, _j) in enumerate(ep.laps) if k]
        tracer.trace_decision(
            f"L2 Episode bars {ep.start_bar}-{ep.start_bar + ep.bars - 1}: material "
            f"{'varied' if ep.material is not None else 'plain'}; second laps varied at bars {varied or 'none'}"
            + ("" if ep.returns is None else f"; RETURNS the episode at bar {out[ep.returns].start_bar}"))
    return out
