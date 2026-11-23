"""Rank the eligible lengths of an automatic, prize-only subject draw."""

from dataclasses import replace

from brief.brief_resolver import resolve, resolve_genre_point
from brief.brief_resolver_subject_length import subject_length_order, subject_length_shares
from common.constants import INTRICACY_SOLO
from common.domain_brief import ResolvedBrief
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from subject_source import DEFAULT_SUBJECT_SOURCE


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
