"""The SeamLedger's row type -- the register plan's proof object (register_authority.md S4.2,
register_authority_specs.md S4.1).

One SeamRow per span boundary (and per frame invariant it discharges): the seam's type, the
voice or shared-body pair it binds, how the proof is discharged (geometry vs solver), the
exit-proof mode, and the reach/clearance bound it must not breach -- a pair row per (bar, chord
window) with its class (prelude_voices.md S1.0 C13). A principal_runner row (S1.3, RQ13) binds the walk to a
runner the script does not seat, so it carries the runner's voice and planned root itself. Built by register_ledger_build; checked
report-only by plan_invariants_register (S4.5). The `kind` set is OPEN data, not a closed enum
(design S4.2) -- the four below ship.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain_register import REGISTER_EVENT_KINDS

# The row kinds shipped (open set -- more join per stage as coverage goes live). The pair row is
# `order`: its upper voice stands at least `bound` above its lower (prelude_voices.md S1.0 C13 folded
# S1's unread `clearance` row into it -- a bound of 0 is a pure order, 8 the ruled clearance).
SEAM_ROW_KINDS: tuple[str, ...] = ("reach", "order", "compass", "apex_supremacy")
SEAM_PROOFS: tuple[str, ...] = ("geometry", "solver")
SEAM_EXIT_MODES: tuple[str, ...] = ("pinned", "hull")
# Row kinds that bind a shared-body PAIR (voice is None, pair is set); the rest bind one voice.
_PAIR_KINDS: frozenset[str] = frozenset({"order"})
# A pair row's class (prelude_voices.md S4.5): who the two voices are to each other. line_line between two
# scripted voices of one body (S1.0 C13, bound FIGURATION_SUPPORT_CLEARANCE); principal_runner between a spun
# walk and its runner, at every chord window (S1.3, RQ13) -- its name heads the walk's A1 `admissible` rows too
# (planner.register_principal_clearance); the companion classes join at N >= 3.
PAIR_CLASS_LINE_LINE: str = "line_line"
PAIR_CLASS_PRINCIPAL_RUNNER: str = "principal_runner"
PAIR_CLASS_COMPANION_RUNNER: str = "companion_runner"        # KB3.8b: a secondary against the runner's lane
PAIR_CLASS_COMPANION_COMPANION: str = "companion_companion"  # KB3.8b: the principal against a secondary (A2)
PAIR_CLASSES: tuple[str, ...] = (PAIR_CLASS_PRINCIPAL_RUNNER, PAIR_CLASS_COMPANION_RUNNER,
                                 PAIR_CLASS_COMPANION_COMPANION,
                                 PAIR_CLASS_LINE_LINE)
# The classes whose row carries an UNSCRIPTED runner's planned pitch as its anchor: the walk's root (principal_runner) and
# the lane extreme a secondary clears (companion_runner, KB3.8b).
_ANCHORED_CLASSES: frozenset[str] = frozenset({PAIR_CLASS_PRINCIPAL_RUNNER, PAIR_CLASS_COMPANION_RUNNER})


@dataclass(frozen=True)
class SeamRow:
    kind: str                      # SEAM_ROW_KINDS (open set)
    boundary: Fraction             # anchored at the EVENT onset, not the barline
    seam_type: str                 # REGISTER_EVENT_KINDS
    voice: int | None              # reach/compass/apex_supremacy: the voice; order: None
    pair: tuple[int, int] | None   # order rows only, (upper, lower); line_line: Formation.order_pairs() only
    proof: str                     # SEAM_PROOFS
    exit_mode: str                 # SEAM_EXIT_MODES
    bound: int                     # reach: per-type bound (entry = continuation reach; continuation
                                   # etc = mined M4 p99 from the artefact); others: semitones
    pair_class: str | None = None  # order rows only: PAIR_CLASSES
    bar: int | None = None         # order rows only: the 1-based bar the row judges
    window: int = 0                # order rows only: the chord window within the bar (0 = first)
    runner: int | None = None      # anchored rows only (principal_runner, companion_runner): the unscripted runner
    anchor: int | None = None      # anchored rows only: the runner's planned root (principal_runner) or lane extreme

    def __post_init__(self) -> None:
        assert self.kind in SEAM_ROW_KINDS, f"row kind {self.kind!r} not in {SEAM_ROW_KINDS}"
        assert self.seam_type in REGISTER_EVENT_KINDS, (
            f"seam_type {self.seam_type!r} not in {REGISTER_EVENT_KINDS}")
        assert self.proof in SEAM_PROOFS, f"proof {self.proof!r} not in {SEAM_PROOFS}"
        assert self.exit_mode in SEAM_EXIT_MODES, (
            f"exit_mode {self.exit_mode!r} not in {SEAM_EXIT_MODES}")
        if self.kind not in _PAIR_KINDS:
            assert (self.voice is not None and self.pair is None and self.pair_class is None and self.bar is None
                    and self.window == 0 and self.runner is None and self.anchor is None), (
                f"{self.kind} row binds one voice, not a pair: voice={self.voice}, pair={self.pair}, "
                f"pair_class={self.pair_class}, bar={self.bar}, window={self.window}, runner={self.runner}, "
                f"anchor={self.anchor}")
            return
        assert self.pair is not None and self.voice is None, (
            f"{self.kind} row binds a pair, not a voice: pair={self.pair}, voice={self.voice}")
        assert self.pair_class in PAIR_CLASSES, (
            f"{self.kind} row's pair_class {self.pair_class!r} is not one of {PAIR_CLASSES}")
        assert self.bar is not None and self.bar >= 1 and self.window >= 0, (
            f"{self.kind} row for pair {self.pair} names no bar (bar={self.bar}, window={self.window}): a pair "
            f"row judges one chord window of one bar")
        anchored = self.pair_class in _ANCHORED_CLASSES
        assert anchored == (self.runner is not None) == (self.anchor is not None) and (
            self.runner is None or self.runner in self.pair), (
            f"{self.pair_class} row v{self.pair} bar {self.bar} w{self.window}: runner={self.runner}, "
            f"anchor={self.anchor} -- an anchored row (principal_runner, companion_runner) names its runner (one voice "
            f"of the pair, unscripted) and the runner's planned pitch; every other class judges two scripted windows "
            f"and names neither")
