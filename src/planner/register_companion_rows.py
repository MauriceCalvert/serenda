"""The ROWS of a joint secondary node (stage KB3.8a.2, `output/nvoice_parts/kb3/design_kb38a_rev.md` revision c;
`prelude_voices_s2_plan.md` S2.12, `prelude_voices.md` S4.5 "admissible"), re-keyed by PART: one chord window's
`admissible` hook over the principal's seat and the secondary's member seat m.

  apex_supremacy    the frame's apex rule at the secondary's voice;
  companion_runner  R7(b) and `a2`: the window's order pairs (`planner.register_companion_pairs`, the ONE predicate
  a2                the ledger's companion rows read too, KB3.8b): the secondary on its side of the runner's planned
                    LANE extreme by the pair's floor, and on its side of the principal's SOUNDING seat by A2 -- each
                    only where the two are a `Formation.order_pairs()` pair (not adjacent: no row; the part between
                    them carries its own);
  a4                (`planner.register_companion_alloc`) holdability, when every part is on one body;
  a3                (`planner.register_companion_alloc`) pitch-class allocation, wrapped around the rows above.

The principal's SOUNDING seat is its node seat at w=0 and, at w>=1, the seat fill 2 derives from it
(`register_later_windows.derived_principal_seat`, A007) -- computed when a row reads it, never at build time, so a
window the principal cannot clear is the w=0 node's named L030 first. Each failed row is named `<row> v{part} bar
{b} w{w}`, so the solver's empty-node refusal lists which. Pure; no RNG.
"""
from collections.abc import Callable, Mapping

from common.domain import FigurationSpec, Scoring
from common.domain_register import RegisterFrame
from common.domain_register_ledger import PAIR_CLASS_COMPANION_RUNNER
from planner.register_companion_pairs import CompanionPair, companion_pairs

Hook = Callable[[Mapping[int, int]], tuple[str, ...]]
Sounding = Callable[[int], int]      # the principal's node seat -> its sounding seat in this window
_ROW_NAME: dict[str, str] = {PAIR_CLASS_COMPANION_RUNNER: "companion_runner"}   # the companion_companion row is "a2"


def companion_rows(*, spec: FigurationSpec, part: int, bar: int, w: int, frame: RegisterFrame, scoring: Scoring,
                   sounding: Sounding) -> Hook:
    """The apex, companion_runner and a2 rows of the secondary *part* in chord window *w* of *bar* (docstring)."""
    pairs = companion_pairs(spec=spec, part=part, bar=bar, w=w, frame=frame, scoring=scoring)
    tag = f"v{part} bar {bar} w{w}"

    def failed(seats: Mapping[int, int]) -> tuple[str, ...]:
        rows = [f"apex_supremacy {tag}"] if frame.breaks_apex(voice=part, bar=bar, hi=seats[part]) else []
        return tuple(rows + [f"{_ROW_NAME.get(p.klass, 'a2')} {tag}" for p in pairs
                             if not _holds(pair=p, part=part, seats=seats, sounding=sounding)])
    return failed


def _holds(*, pair: CompanionPair, part: int, seats: Mapping[int, int], sounding: Sounding) -> bool:
    """*pair* on one node's seats: the secondary's member against the runner's anchor or the principal's sounding."""
    other = pair.anchor if pair.anchor is not None else sounding(seats[pair.other])
    values = {part: seats[part], pair.other: other}
    return pair.holds(upper_value=values[pair.upper], lower_value=values[pair.lower])
