"""Rank eligible keys and lengths of an automatic, prize-only subject draw."""

from collections.abc import Iterator
from dataclasses import dataclass, replace

from brief.brief_resolver import resolve, resolve_genre_point
from brief.brief_resolver_affect import resolve_affect
from brief.brief_resolver_journey import home_key_order
from brief.brief_resolver_subject_length import subject_length_order, subject_length_shares
from common.constants import INTRICACY_SOLO
from common.domain_brief import ResolvedBrief
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from subject_source import DEFAULT_SUBJECT_SOURCE


@dataclass(frozen=True)
class PrizeOption:
    home_key: str
    bars: int
    subject: str


def draws_prizes(resolved: ResolvedBrief) -> bool:
    return resolved.composition_model == "imitative" and resolved.intricacy != INTRICACY_SOLO


def _first_prize(brief: ResolvedBrief) -> str:
    stem = DEFAULT_SUBJECT_SOURCE.generate(brief=replace(brief, subject_prizes_only=True)).source_stem
    assert stem, "The selected library prize must have a stem."
    return stem


def prize_frames(*, brief: dict, resolved: ResolvedBrief, automatic_only: bool = False) -> tuple[tuple[int, str], ...]:
    """Mined lengths filter by prize eligibility, then rank on the seeded length stream."""
    if not draws_prizes(resolved) or resolved.subject_stem is not None:
        return ()
    if "subject_length_bars" in brief:
        return () if automatic_only else ((resolved.subject_length_bars, _first_prize(resolved)),)
    _, genre = resolve_genre_point(genres_dir=GENRES_DIR, brief=brief)
    shares = subject_length_shares(merged=genre.merged)
    if not shares:
        return () if automatic_only else ((resolved.subject_length_bars, _first_prize(resolved)),)

    eligible: dict[int, str] = {}
    failures: list[str] = []
    for bars in sorted(shares):
        try:  # lawcheck: L001 the production prize selector signals an ineligible frame by assertion
            candidate = resolve(GENRES_DIR, AFFECTS_DIR, {**brief, "subject_length_bars": bars})
            eligible[bars] = _first_prize(candidate)
        except AssertionError as error:
            failures.append(f"{bars} bars: {error}")
    assert eligible, "No eligible prize across the mined subject lengths. " + " ".join(failures)
    weights = {bars: shares[bars] for bars in eligible}
    return tuple((bars, eligible[bars]) for bars in subject_length_order(seed=resolved.seed, shares=weights))


def prize_options(*, brief: dict, resolved: ResolvedBrief, automatic_only: bool = False) -> Iterator[PrizeOption]:
    """Walk the automatically selected dimensions while keeping every input pin."""
    if not draws_prizes(resolved) or resolved.subject_stem is not None:
        return
    if brief.get("home_key") not in (None, "auto"):
        for bars, stem in prize_frames(brief=brief, resolved=resolved, automatic_only=automatic_only):
            yield PrizeOption(home_key=resolved.home_key, bars=bars, subject=stem)
        return

    affect = resolve_affect(affects_dir=AFFECTS_DIR, affect_name=resolved.affect)
    failures: list[str] = []
    admitted = False
    for key in home_key_order(seed=resolved.seed, key_set=affect.key_set):
        choice = {**brief, "home_key": key}
        try:  # lawcheck: L001 a key without an eligible prize gives way to the next authored Auto key
            option = resolved if key == resolved.home_key else resolve(GENRES_DIR, AFFECTS_DIR, choice)
            frames = prize_frames(brief=choice, resolved=option)
        except AssertionError as error:
            failures.append(f"{key}: {error}")
            continue
        for bars, stem in frames:
            admitted = True
            yield PrizeOption(home_key=key, bars=bars, subject=stem)
    assert admitted, "No eligible prize in the affect's Auto keys. " + " ".join(failures)
