"""Resolve a prize-only Composer subject against its eligible length frames."""

from brief.brief_resolver import resolve
from brief.brief_resolver_subject_length import draw_subject_length, subject_length_shares
from common.domain_brief import ResolvedBrief
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from subject_source_dcp import DcpSubjectSource


def prize_pin(*, brief: dict, resolved: ResolvedBrief, preset: dict) -> dict:
    if resolved.composition_model != "imitative" or resolved.intricacy == "solo":
        return {}
    source = DcpSubjectSource(prizes_only=True)
    shares = subject_length_shares(merged=preset)
    if not shares:
        return _pin(source=source, resolved=resolved)

    eligible: dict[int, dict] = {}
    failures: list[str] = []
    for bars in sorted(shares):
        try:  # lawcheck: L001 the production prize selector signals an ineligible frame by assertion
            candidate = resolve(GENRES_DIR, AFFECTS_DIR, {**brief, "subject_length_bars": bars})
            eligible[bars] = _pin(source=source, resolved=candidate)
        except AssertionError as error:
            failures.append(f"{bars} bars: {error}")
    assert eligible, "No eligible prize across the mined subject lengths. " + " ".join(failures)
    weights = {bars: shares[bars] for bars in eligible}
    return eligible[draw_subject_length(seed=resolved.seed, shares=weights)]


def _pin(*, source: DcpSubjectSource, resolved: ResolvedBrief) -> dict:
    stem = source.generate(brief=resolved).source_stem
    assert stem, "The selected library prize must have a stem."
    return {"subject_stem": stem, "subject_length_bars": resolved.subject_length_bars}
