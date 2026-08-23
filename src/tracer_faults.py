"""Diagnostic fault record for the pipeline tracer (D003).

`Fault` is the tracer's own diagnostic type (not a domain type). It is split
from the `tracer` facade so the tracer package stays under the M008 size cap;
`tracer` re-exports it, so external callers still import it from `tracer`.
"""

from dataclasses import dataclass
from fractions import Fraction

from checker.piece_checker_render import moment


@dataclass(frozen=True)
class Fault:
    """Diagnostic fault record (not a domain type)."""
    bar:      int       # 1-based bar number
    beat:     Fraction  # beat within bar, 1-based; a Fraction at source, kept exact
    category: str       # e.g. "parallel_perfect", "unprepared_dissonance"
    message:  str
    severity: str = "error"  # D012 tier (v1_3_plan item 10)

    @property
    def bar_beat(self) -> str:
        # Route through the single moment-naming authority so a fractional beat is
        # named truthfully ('bar 23 beat 4.75'), never rounded onto a beat the bar
        # does not have (finding 0301).
        return moment(bar=self.bar, beat=self.beat)


def format_fault(fault: Fault) -> str:
    """One-line human rendering of a fault, shared by the flat trace lines and the tree .trace
    FAULTS list so the two cannot drift:
    ``<bar N[ beat X]>: [<severity>] <category> -- <message>``. Callers add their own
    leading indent."""
    return f"{fault.bar_beat}: [{fault.severity}] {fault.category} -- {fault.message}"
