"""Load the seed-selected capability chapter of a prize toccata."""

from dataclasses import dataclass
from fractions import Fraction
from random import Random

from common.domain import GeneratedSubjectPair, ResolvedBrief
from counterpoint.certify import triple_profiles
from planner.key_planner import dominant, subdominant
from composition_model.manual_development_rules import development_areas, development_groups, draw_development
from composition_model.manual_handoff_rules import BodyEntry, EntryOperation, PartRole
from composition_model.manual_prize_grammar import PrizeBlock, prize_form

_PRIZE_VARIANT = "prize_work"
_SALT = 459707
_RESTATEMENT_SALT = 459709
@dataclass(frozen=True)
class BodyPhrase:
    name: str
    area: str
    entries: tuple[BodyEntry, ...]
    blocks: tuple[PrizeBlock, ...] = ()


def prize_work(brief: ResolvedBrief) -> bool:
    return brief.variant == _PRIZE_VARIANT


def prize_final_motion(brief: ResolvedBrief) -> Fraction | None:
    return prize_form().final_subdivision if prize_work(brief) else None


def prize_dominant_values() -> tuple[Fraction, ...]:
    return prize_form().dominant_values


def max_prize_bars() -> int:
    form = prize_form()
    return max(sum(block.span for block in route) for route in form.routes) + max(map(len, form.closings))


def _draw(brief: ResolvedBrief) -> tuple[tuple[PrizeBlock, ...], tuple[BodyEntry, ...]]:
    rng = Random(brief.seed + _SALT)
    form = prize_form()
    return rng.choice(form.routes), rng.choice(form.closings)


def prize_subject_fits(*, brief: ResolvedBrief, pair: GeneratedSubjectPair) -> bool:
    """Check the pair's certificates for every technique the seeded route uses."""
    route, _ = _draw(brief)
    certificates = triple_profiles(pair)
    return all(
        (block.interval in certificates[block.pair].shift_by_distance if block.device == "exchange"
         else pair.answer_clean if block.device == "answer"
         else bool(pair.stretto_offsets) if block.device == "direct_stretto"
         else bool(pair.inversion_stretto_offsets))
        for block in route
    )


def prize_bars(brief: ResolvedBrief) -> int:
    if not prize_work(brief):
        return 0
    route, close = _draw(brief)
    return sum(block.span for block in route) + len(close)


def prize_key_marks(
    *, blocks: tuple[PrizeBlock, ...], start_bar: int, key: str, seed: int,
) -> tuple[tuple[int, str], ...]:
    if not blocks:
        return ()
    keys = {"dominant": dominant, "subdominant": subdominant}
    marks: list[tuple[int, str]] = []
    for block in blocks:
        if block.statements > 1:
            rng = Random(seed + _RESTATEMENT_SALT + start_bar)
            related = keys[rng.choice(prize_form().restatement_keys)](key)
            marks.append((start_bar + block.bars, related))
            if block.statements > 2:
                marks.append((start_bar + 2 * block.bars, key))
        start_bar += block.span
    return tuple(marks)


def draw_body_layout(brief: ResolvedBrief) -> tuple[BodyPhrase, ...]:
    phases = tuple((group, name, area, entries) for group, (name, entries), (area, _)
                   in zip(development_groups(), draw_development(seed=brief.seed), development_areas(), strict=True))
    if not prize_work(brief):
        return tuple(BodyPhrase(name, area, entries) for _, name, area, entries in phases)
    route, close = _draw(brief)
    placed = tuple(zip(prize_form().placements, route, strict=True))
    result: list[BodyPhrase] = []
    for group, name, area, entries in phases:
        cursor = 0
        fragment = 0
        for placement, block in placed:
            if placement.group != group:
                continue
            offset = placement.after
            assert cursor <= offset <= len(entries), f"organ_prize_toccata.yaml: {group} placement falls outside its phrase"
            if offset > cursor:
                label = name if fragment == 0 else f"{name}_continuation_{fragment}"
                result.append(BodyPhrase(label, area, entries[cursor:offset]))
                fragment += 1
            block_entry = BodyEntry(EntryOperation.PRIZE_SECTION, 1, PartRole.UPPER, (PartRole.LOWER,))
            result.append(BodyPhrase(block.name, placement.area or area, (block_entry,) * block.span, (block,)))
            cursor = offset
        if cursor < len(entries):
            label = name if fragment == 0 else f"{name}_continuation_{fragment}"
            result.append(BodyPhrase(label, area, entries[cursor:]))
    result.append(BodyPhrase("prize_closure", "home", close))
    return tuple(result)
