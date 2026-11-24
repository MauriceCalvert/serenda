"""Translate a device schedule's total request into its body budget."""

from dataclasses import replace

from common.constants import CADENCE_TEMPLATES_PATH, MIN_BODY_BARS
from common.domain import ResolvedBrief, Scoring
from composition_model.base import CompositionModel
from planner.cadence_final_draw import appended_close_bars
from theory.metre import bar_length
from theory.tempo_seconds import seconds_of


def duration_body_bars(*, brief: ResolvedBrief, duration: int, close_span: int) -> int:
    """Translate an elapsed-time request to a body budget in written bars."""
    tempo = brief.playback_tempo_bpm or brief.tempo_bpm
    seconds_per_bar = seconds_of(duration=bar_length(metre=brief.metre), tempo_bpm=tempo)
    return round(duration / seconds_per_bar) - close_span  # lawcheck: L028 seconds ratio gives written bar count


def schedule_length(*, brief: ResolvedBrief, model: CompositionModel, scoring: Scoring,
               total_bars: int | None) -> ResolvedBrief:
    """*brief* with its body request (`schedule_bars`): the `--bars` total less the appended final close, refused below
    MIN_BODY_BARS, or None where no total was asked (the Form schedules its own)."""
    duration = brief.duration_seconds
    assert total_bars is None or duration is None, "choose --bars or a duration target, not both"
    if total_bars is None and (duration is None or model.name not in {"device_schedule", "canon_engine"}):
        return replace(brief, schedule_bars=None)
    close_span: int = appended_close_bars(
        request=model.final_cadence_request(brief=brief, scoring=scoring),
        templates_path=CADENCE_TEMPLATES_PATH)
    if duration is not None:
        body_request = duration_body_bars(brief=brief, duration=duration, close_span=close_span)
        return replace(brief, schedule_bars=max(MIN_BODY_BARS, body_request))
    assert total_bars is not None
    body_request = total_bars - close_span
    assert body_request >= MIN_BODY_BARS, (
        f"--bars {total_bars} leaves a body of {body_request} once the "
        f"{close_span}-bar final close is taken off, below MIN_BODY_BARS "
        f"({MIN_BODY_BARS})"
    )
    return replace(brief, schedule_bars=body_request)
