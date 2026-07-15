"""Falsifiable tests for the output contract (analysis_harness.md move D):
lossless round-trip of both committed Telemann results + per-variant reject fixtures."""
from __future__ import annotations

import json
import os
from dataclasses import asdict

import pytest

from analysis.contract.schema import load

_JSON = os.path.normpath(os.path.join(
    os.path.dirname(__file__), "..", "..", "docs", "Tier3_Design",
    "telemann_fantaisie_analysis"))


def _load_json(name: str) -> dict:
    with open(os.path.join(_JSON, name), encoding="utf-8") as handle:
        return json.load(handle)


def check_round_trip_opening() -> None:
    original = _load_json("workflow_result.json")
    assert asdict(load("opening", original)) == original       # lossless


def check_round_trip_form() -> None:
    original = _load_json("form_result.json")
    assert asdict(load("form", original)) == original           # lossless


def check_opening_profile_missing_head_gesture_rejected() -> None:
    broken = _load_json("workflow_result.json")
    del broken["profiles"][0]["head_gesture"]
    with pytest.raises(AssertionError):
        load("opening", broken)


def check_form_profile_missing_form_scheme_rejected() -> None:
    broken = _load_json("form_result.json")
    del broken["profiles"][0]["form_scheme"]
    with pytest.raises(AssertionError):
        load("form", broken)


def check_unknown_kind_throws() -> None:
    with pytest.raises(AssertionError):
        load("bogus", {})
