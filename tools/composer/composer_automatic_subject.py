"""Resolve automatic Composer draws from the flat subject catalogue."""
from collections.abc import Callable
from dataclasses import dataclass

from brief.brief_prize_frames import prize_frames
from brief.brief_resolver import resolve_genre_point
from brief.brief_resolver_affect import resolve_affect
from brief.brief_resolver_journey import home_key_order
from brief.brief_resolver_subject_length import subject_length_order, subject_length_shares
from common.constants import INTRICACY_SOLO
from common.domain_brief import ResolvedBrief
from composer_subject_import import subject_frame
from composer_subject_library import library_frames
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from subject_generator.subject_dcp_flat_library import flat_manifest
from subject_generator.subject_dcp_frame import LIBRARY_ROOT
from subject_source import DEFAULT_SUBJECT_SOURCE
from subject_source_dcp_select import _select_row


@dataclass(frozen=True)
class SubjectOption:
    home_key: str
    bars: int
    subject: str


def draws_library_subject(brief: ResolvedBrief) -> bool:
    return brief.composition_model == "imitative" and brief.intricacy != INTRICACY_SOLO


def _lengths(brief: dict, point: ResolvedBrief) -> tuple[int, ...]:
    if "subject_length_bars" in brief:
        return (point.subject_length_bars,)
    _, genre = resolve_genre_point(genres_dir=GENRES_DIR, brief=brief)
    shares = subject_length_shares(merged=genre.merged)
    return tuple(subject_length_order(seed=point.seed, shares=shares)) if shares else (point.subject_length_bars,)


def automatic_subject(brief: dict, point: ResolvedBrief, *,
                      resolve: Callable[[dict], ResolvedBrief]) -> SubjectOption | None:
    if not draws_library_subject(point) or point.subject_stem is not None:
        return None
    keys = (point.home_key,)
    if brief.get("home_key") in (None, "auto"):
        affect = resolve_affect(affects_dir=AFFECTS_DIR, affect_name=point.affect)
        keys = tuple(home_key_order(seed=point.seed, key_set=affect.key_set))
    for key in keys:
        spec = {**brief, "home_key": key}
        for bars in _lengths(spec, point):
            try:  # lawcheck: L001 a rejected complete candidate gives way to the next key or length
                candidate = resolve({**spec, "subject_length_bars": bars})
                frame = subject_frame(candidate)
                item = flat_manifest(frame)
                if item is None:
                    if frame in library_frames():
                        # Keep the production planner free to walk its certified per-frame subject pool.
                        if candidate.subject_prizes_only:
                            prize_frames(brief=spec, resolved=candidate)
                        else:
                            DEFAULT_SUBJECT_SOURCE.generate(brief=candidate)
                        return None
                    continue
                row = _select_row(manifest=item, brief=candidate, frame_dir=frame,
                                  manifest_path=LIBRARY_ROOT.with_suffix(".yaml"), pinned=[])
            except AssertionError:
                continue
            return SubjectOption(candidate.home_key, bars, row["stem"])
    raise AssertionError("No library subject fits this Brief and Intricacy. Change the frame or choose a subject.")
