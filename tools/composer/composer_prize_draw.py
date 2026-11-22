"""Resolve the first prize draw and its eligible length frame for Composer."""

from dataclasses import replace

from brief.brief_resolver import resolve
from brief.brief_resolver_subject_length import draw_subject_length, subject_length_shares
from common.constants import INTRICACY_SOLO
from common.domain_brief import ResolvedBrief
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from subject_source_dcp import DcpSubjectSource


def prize_draw(*, brief: dict, resolved: ResolvedBrief, preset: dict) -> tuple[int, str] | None:
    if resolved.composition_model != "imitative" or resolved.intricacy == INTRICACY_SOLO:
        return None
    source = DcpSubjectSource()
    shares = subject_length_shares(merged=preset)
    if not shares:
        return (resolved.subject_length_bars, _first_prize(source=source, resolved=resolved))

    eligible: dict[int, str] = {}
    failures: list[str] = []
    for bars in sorted(shares):
        try:  # lawcheck: L001 the production prize selector signals an ineligible frame by assertion
            candidate = resolve(GENRES_DIR, AFFECTS_DIR, {**brief, "subject_length_bars": bars})
            eligible[bars] = _first_prize(source=source, resolved=candidate)
        except AssertionError as error:
            failures.append(f"{bars} bars: {error}")
    assert eligible, "No eligible prize across the mined subject lengths. " + " ".join(failures)
    weights = {bars: shares[bars] for bars in eligible}
    bars = draw_subject_length(seed=resolved.seed, shares=weights)
    return bars, eligible[bars]


def _first_prize(*, source: DcpSubjectSource, resolved: ResolvedBrief) -> str:
    stem = source.generate(brief=replace(resolved, subject_prizes_only=True)).source_stem
    assert stem, "The selected library prize must have a stem."
    return stem
