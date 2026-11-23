"""The automatic length walk retries planning refusals and preserves exact frame pins."""

import random
from dataclasses import replace
from types import SimpleNamespace

import pytest

from brief import brief_prize_frames
from brief.brief_prize_frames import prize_frames
from brief.brief_resolver_subject_length import subject_length_order
from common.constants import SEED_SUBJECT_LENGTH_SALT
from common.testing.dto_builders import a_brief
from driver_prize_frames import SubjectFrameRefused, first_plannable_frame

_FRAMES = ((1, "first"), (2, "second"))


def check_automatic_lengths_keep_the_old_seeded_preference() -> None:
    shares = {1: 5, 2: 2, 4: 1}
    for seed in range(1000, 1010):
        order = tuple(subject_length_order(seed=seed, shares=shares))
        lengths = sorted(shares)
        prior = random.Random(seed + SEED_SUBJECT_LENGTH_SALT).choices(lengths, weights=[shares[n] for n in lengths])[0]
        assert order[0] == prior
        assert sorted(order) == sorted(shares)


def check_only_a_planning_refusal_advances_the_automatic_frame() -> None:
    attempted: list[dict] = []

    def compose(brief: dict) -> int:
        attempted.append(brief)
        bars = brief["subject_length_bars"]
        if bars == _FRAMES[0][0]:
            raise SubjectFrameRefused("first frame cannot seat its plan")
        return bars

    brief = {"seed": 1000, "home_key": "A", "subject_prizes_only": True}
    assert first_plannable_frame(frames=_FRAMES, brief=brief, compose_frame=compose) == _FRAMES[1][0]
    assert attempted == [{**brief, "subject_length_bars": bars} for bars, _ in _FRAMES]


def check_an_executor_error_is_not_retried() -> None:
    attempted: list[int] = []

    def compose(brief: dict) -> None:
        attempted.append(brief["subject_length_bars"])
        raise AssertionError("executor error")

    with pytest.raises(AssertionError, match="executor error"):
        first_plannable_frame(frames=_FRAMES, brief={}, compose_frame=compose)
    assert attempted == [_FRAMES[0][0]]


def check_explicit_length_never_enters_automatic_admission() -> None:
    assert prize_frames(brief={"subject_length_bars": 1}, resolved=a_brief(), automatic_only=True) == ()


def check_auto_uses_only_lengths_with_eligible_prizes(monkeypatch: pytest.MonkeyPatch) -> None:
    resolved = a_brief(seed=1000)
    shares = {1: 4, 2: 2, 4: 1}
    eligible = {1: "prize_first", 4: "prize_other"}

    def first_prize(candidate):
        bars = candidate.subject_length_bars
        assert bars in eligible, "No eligible prize"
        return eligible[bars]

    monkeypatch.setattr(brief_prize_frames, "resolve_genre_point", lambda **kw: ({}, SimpleNamespace(merged={})))
    monkeypatch.setattr(brief_prize_frames, "subject_length_shares", lambda **kw: shares)
    monkeypatch.setattr(brief_prize_frames, "resolve",
                        lambda genres_dir, affects_dir, brief: replace(resolved, subject_length_bars=brief["subject_length_bars"]))
    monkeypatch.setattr(brief_prize_frames, "_first_prize", first_prize)
    assert prize_frames(brief={}, resolved=resolved, automatic_only=True) == tuple(eligible.items())
