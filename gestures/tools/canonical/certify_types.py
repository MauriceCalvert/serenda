"""Shared value objects for the certify gate (spec S10).

A Violation is a failure: certify exits non-zero on any. A report line is a LEGAL
state that must nevertheless be visible -- unassigned notes, unidentified sources,
excluded files. The distinction is the spec's: a total-coverage gate would force
windows to be invented over interstitial noise (S10.2), so those states are reported,
and the report itself is gated by an accept fixture (S11).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Violation:
    invariant: int
    subject: str
    message: str


@dataclass(frozen=True)
class CertifyResult:
    violations: tuple[Violation, ...]
    reports: tuple[str, ...]

    @property
    def green(self) -> bool:
        return not self.violations
