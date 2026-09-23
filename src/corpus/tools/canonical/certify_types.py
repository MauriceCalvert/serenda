"""Shared value objects for the certify gate (SPEC section 10).

A Violation is a failure: certify exits non-zero on any. A report line is a LEGAL
state that must nevertheless be visible -- unassigned notes, unidentified sources,
excluded files. The distinction is the spec's: a total-coverage gate would force
windows to be invented over interstitial noise. That argument was the RETIRED
invariant 2 (partition over tEncoding windows); NO section states it today, because
the entity model deleted the windows it was about -- see the SPEC section 10 preamble
on what the rewrite made unaskable. The practice survives: those states are reported,
and the report itself is gated by an accept fixture (SPEC section 11).
"""
from __future__ import annotations

import sqlite3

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


# The decoration layer's certify invariant number. Here rather than in `certify_decoration`
# because that module split its withholding gates out (#0208) and both halves raise under it;
# either importing from the other would be a cycle, and `Violation` -- which takes it -- is
# already defined in this module.
DECORATION_INVARIANT: int = 13
# The Tier-2 interpretation layer's, for the same reason: `certify_interpret`
# split its harmonic gates out and both halves raise under it.
INTERPRETATION_INVARIANT: int = 14
# Ordinal identity (findings 0253/0254): does a movement's ordinal index its work? Here
# beside the other two for the same reason -- `certify_identity` raises it from four
# separate checks, and `Violation`, which takes it, is defined in this module.
IDENTITY_INVARIANT: int = 15
# The genre vocabulary. `certify_genre` raises it from three checks -- the seed against the
# YAML, the movement column, the work column -- so it is declared here for the same reason
# the three above are.
GENRE_INVARIANT: int = 16
# The build's INPUTS (#0473): the roster, the catalogue and the rule YAMLs, against what
# the build read. Declared here rather than in `canonical_inputs` because that module is
# also the BUILD's stamping side, and the gate's number belongs with the other gates'.
INPUTS_INVARIANT: int = 17
# Movement genre against the build's own catalogue join (#0390). Raised by `certify_genre`
# beside invariant 16 -- one module for "is tMovement.genre what it should be", two
# questions: 16 asks whether the VALUE is a declared genre, 18 whether it is the value the
# build would write. A genre set out of band passes 16 and fails 18.
CATALOGUE_INVARIANT: int = 18
# The committed source of truth (violin_prelude.md S5.5): every movement the committed root's
# manifest names is held once, from that root, at the manifest's bytes and facts, with no fold
# leaving a repeat -- and no work it claims comes from another root. Raised by `certify_sources`
# from four separate checks, so declared here for the reason the others are.
COMMITTED_INVARIANT: int = 19


def scalar(conn: sqlite3.Connection, sql: str) -> int:
    """The single integer a COUNT/scalar query returns.

    Shared by the certify halves rather than defined in each (A007): when
    `certify_decoration` split its report surface out (#0208) both sides needed it, and the
    obvious home -- either half importing from the other -- would have been a cycle."""
    return int(conn.execute(sql).fetchone()[0])
