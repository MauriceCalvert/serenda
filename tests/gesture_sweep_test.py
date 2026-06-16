"""Tests for tools/gesture_sweep.py robustness guards (#0029).

The override-consistency guard is the falsifiable core: it must REJECT a
partial/garbled/mis-tagged override before any probe runs. The fixtures
below feed it each malformed shape and assert it raises.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest

_ROOT: Path = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "tools"))

import gesture_sweep  # noqa: E402

_LIVE_KEYS: set[str] = {"gesture_pool_bias", "figure_weight", "ascending_bonus"}


def _good() -> dict:
    return {"gesture_pool_bias": 0.5, "figure_weight": 100, "ascending_bonus": 10}


class CheckOverrideConsistency:
    def check_accepts_faithful_snapshot(self) -> None:
        gesture_sweep._assert_override_consistent(
            written=_good(), live_keys=_LIVE_KEYS, bias=0.5,
            path=Path("x.yaml"),
        )

    def check_rejects_non_mapping(self) -> None:
        with pytest.raises(AssertionError, match="did not parse to a mapping"):
            gesture_sweep._assert_override_consistent(
                written=["not", "a", "map"], live_keys=_LIVE_KEYS, bias=0.5,
                path=Path("x.yaml"),
            )

    def check_rejects_missing_key(self) -> None:
        bad: dict = _good()
        del bad["figure_weight"]
        with pytest.raises(AssertionError, match="key set diverged"):
            gesture_sweep._assert_override_consistent(
                written=bad, live_keys=_LIVE_KEYS, bias=0.5, path=Path("x.yaml"),
            )

    def check_rejects_extra_key(self) -> None:
        bad: dict = _good()
        bad["sneaky"] = 1
        with pytest.raises(AssertionError, match="key set diverged"):
            gesture_sweep._assert_override_consistent(
                written=bad, live_keys=_LIVE_KEYS, bias=0.5, path=Path("x.yaml"),
            )

    def check_rejects_wrong_bias(self) -> None:
        with pytest.raises(
            AssertionError, match="did not record gesture_pool_bias",
        ):
            gesture_sweep._assert_override_consistent(
                written=_good(), live_keys=_LIVE_KEYS, bias=1.0,
                path=Path("x.yaml"),
            )


def check_write_override_roundtrips_and_hashes() -> None:
    """_write_override snapshots the live tunables, self-validates, and
    returns a digest that matches the bytes on disk."""
    path, digest = gesture_sweep._write_override(bias=0.5)
    assert path.exists(), f"override not written: {path}"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, (
        "returned digest does not match the file on disk"
    )
