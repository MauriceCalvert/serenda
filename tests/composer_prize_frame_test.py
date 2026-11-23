"""Automatic key and length ranking retries planning refusals and preserves pins."""

import random
from dataclasses import replace
from types import SimpleNamespace

import pytest

from brief import brief_prize_frames
from brief.brief_prize_frames import PrizeOption, prize_frames, prize_options
from brief.brief_resolver_journey import home_key_order
from brief.brief_resolver_subject_length import subject_length_order
from common.constants import SEED_SUBJECT_LENGTH_SALT
from common.testing.dto_builders import a_brief
from driver_prize_frames import SubjectFrameRefused, first_plannable_prize_plan
import driver_refusal

_OPTIONS = (PrizeOption("A", 1, "first"), PrizeOption("A", 2, "second"), PrizeOption("C", 1, "third"))


def check_automatic_lengths_keep_the_old_seeded_preference() -> None:
    shares = {1: 5, 2: 2, 4: 1}
    for seed in range(1000, 1010):
        order = tuple(subject_length_order(seed=seed, shares=shares))
        lengths = sorted(shares)
        prior = random.Random(seed + SEED_SUBJECT_LENGTH_SALT).choices(lengths, weights=[shares[n] for n in lengths])[0]
        assert order[0] == prior
        assert sorted(order) == sorted(shares)


def check_automatic_keys_keep_the_prior_seeded_key_first() -> None:
    keys = ["C", "G", "D", "A", "F"]
    for seed in range(1000, 1010):
        order = tuple(home_key_order(seed=seed, key_set=keys))
        assert order[0] == random.Random(seed).choice(keys)
        assert sorted(order) == sorted(keys)


def check_only_a_planning_refusal_advances_the_automatic_key_or_frame() -> None:
    attempted: list[dict] = []

    def compose(brief: dict) -> tuple[str, int]:
        attempted.append(brief)
        if brief["home_key"] == _OPTIONS[0].home_key:
            raise SubjectFrameRefused("first key cannot seat its plan")
        return brief["home_key"], brief["subject_length_bars"]

    brief = {"seed": 1000, "home_key": "auto", "subject_prizes_only": True}
    last = _OPTIONS[-1]
    assert first_plannable_prize_plan(options=_OPTIONS, brief=brief, compose_frame=compose) == (last.home_key, last.bars)
    assert attempted == [{**brief, "home_key": o.home_key, "subject_length_bars": o.bars} for o in _OPTIONS]


def check_an_executor_error_is_not_retried() -> None:
    attempted: list[int] = []

    def compose(brief: dict) -> None:
        attempted.append(brief["subject_length_bars"])
        raise AssertionError("executor error")

    with pytest.raises(AssertionError, match="executor error"):
        first_plannable_prize_plan(options=_OPTIONS, brief={}, compose_frame=compose)
    assert attempted == [_OPTIONS[0].bars]


def check_a_refused_auto_candidate_does_not_write_its_trace(monkeypatch: pytest.MonkeyPatch) -> None:
    failures: list[str] = []
    monkeypatch.setattr(driver_refusal, "_write_refused_trace", lambda **kwargs: failures.append(str(kwargs["refusal"])))

    @driver_refusal.writes_trace_on_refusal
    def compose(*, _draft_artifacts: bool) -> None:
        raise SubjectFrameRefused("candidate refusal")

    with pytest.raises(SubjectFrameRefused, match="candidate refusal"):
        compose(_draft_artifacts=False)
    assert not failures
    with pytest.raises(SubjectFrameRefused, match="candidate refusal"):
        compose(_draft_artifacts=True)
    assert failures == ["candidate refusal"]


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



def check_explicit_key_stays_fixed_while_length_is_automatic(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(brief_prize_frames, "prize_frames", lambda **kw: ((1, "first"), (2, "second")))
    options = tuple(prize_options(brief={"home_key": "G"}, resolved=a_brief(home_key="G"), automatic_only=True))
    assert options == (PrizeOption("G", 1, "first"), PrizeOption("G", 2, "second"))


def check_explicit_length_stays_fixed_in_each_automatic_key(monkeypatch: pytest.MonkeyPatch) -> None:
    keys = ["A", "C", "D"]
    seed = 1000
    first = random.Random(seed).choice(keys)
    resolved = a_brief(seed=seed, home_key=first, subject_length_bars=2)
    monkeypatch.setattr(brief_prize_frames, "resolve_affect", lambda **kw: SimpleNamespace(key_set=keys))
    monkeypatch.setattr(brief_prize_frames, "_first_prize", lambda candidate: f"prize_{candidate.home_key}")
    monkeypatch.setattr(brief_prize_frames, "resolve",
                        lambda genres_dir, affects_dir, brief: replace(resolved, home_key=brief["home_key"]))
    options = tuple(prize_options(brief={"home_key": "auto", "subject_length_bars": 2}, resolved=resolved,
                                  automatic_only=True))
    assert all(option.bars == 2 for option in options)
    assert options[0] == PrizeOption(first, 2, f"prize_{first}")
    assert sorted(option.home_key for option in options) == sorted(keys)
