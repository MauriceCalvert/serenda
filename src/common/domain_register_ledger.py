"""The SeamLedger's row type -- the register plan's proof object (register_authority.md S4.2,
register_authority_specs.md S4.1).

One SeamRow per span boundary (and per frame invariant it discharges): the seam's type, the
voice or shared-body pair it binds, how the proof is discharged (geometry vs solver), the
exit-proof mode, and the reach/clearance bound it must not breach. Built by
register_ledger_build; checked report-only by plan_invariants_register (S4.5). The `kind` set is
OPEN data, not a closed enum of three (design S4.2) -- S1 ships the five below.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain_register import REGISTER_EVENT_KINDS

# The row kinds S1 ships (open set -- more join per stage as coverage goes live).
SEAM_ROW_KINDS: tuple[str, ...] = (
    "reach", "order", "compass", "clearance", "apex_supremacy")
SEAM_PROOFS: tuple[str, ...] = ("geometry", "solver")
SEAM_EXIT_MODES: tuple[str, ...] = ("pinned", "hull")
# Row kinds that bind a shared-body PAIR (voice is None, pair is set); the rest bind one voice.
_PAIR_KINDS: frozenset[str] = frozenset({"order", "clearance"})


@dataclass(frozen=True)
class SeamRow:
    kind: str                      # SEAM_ROW_KINDS (open set)
    boundary: Fraction             # anchored at the EVENT onset, not the barline
    seam_type: str                 # REGISTER_EVENT_KINDS
    voice: int | None              # reach/compass/apex_supremacy: the voice; order/clearance: None
    pair: tuple[int, int] | None   # order/clearance rows only; shared-body pairs only
    proof: str                     # SEAM_PROOFS
    exit_mode: str                 # SEAM_EXIT_MODES
    bound: int                     # reach: per-type bound (entry = continuation reach; continuation
                                   # etc = mined M4 p99 from the artefact); others: semitones

    def __post_init__(self) -> None:
        assert self.kind in SEAM_ROW_KINDS, f"row kind {self.kind!r} not in {SEAM_ROW_KINDS}"
        assert self.seam_type in REGISTER_EVENT_KINDS, (
            f"seam_type {self.seam_type!r} not in {REGISTER_EVENT_KINDS}")
        assert self.proof in SEAM_PROOFS, f"proof {self.proof!r} not in {SEAM_PROOFS}"
        assert self.exit_mode in SEAM_EXIT_MODES, (
            f"exit_mode {self.exit_mode!r} not in {SEAM_EXIT_MODES}")
        if self.kind in _PAIR_KINDS:
            assert self.pair is not None and self.voice is None, (
                f"{self.kind} row binds a pair, not a voice: pair={self.pair}, voice={self.voice}")
        else:
            assert self.voice is not None and self.pair is None, (
                f"{self.kind} row binds one voice, not a pair: voice={self.voice}, pair={self.pair}")
