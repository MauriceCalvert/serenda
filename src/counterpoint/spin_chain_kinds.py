"""WHICH KIND each slot of a library spin chain draws (subject_quality_first.md P6, amended by addendum A6/A9,
2026-09-29; the chain itself is counterpoint.spin_chain). Drawn by POSITION ROLE from Bach's spin census at the
head's length -- there is no transition table: the parser merges adjacent same kinds, so the census never
records one, and the previous-operation exclusion below is that structural consequence, not a probability.

- `draw_k`: the number of DISTINCT operations, drawn from spin.k[band] by Bach's count over k >= 1. k = 0 is measured
  and never offered (a head with no spin is "a head and a full stop", Bob); a band offering no k of 1 or more is
  refused, naming the regenerate command.
- `candidates`, while fewer than k distinct kinds are laid: a NEW kind by roles[kind][role], the role `only`
  (k = 1), `first` (the first slot), `last` (the k-th distinct) or `mid`, among the kinds SpinTable.drawable at h
  (A9: role mass and a non-unison entry; FRAG is undrawable at h = 3 by the table itself), a restatement only
  when the head's MOTION cell has two intervals or more (spin_restate). BROKEN CHORDS: at most ONE
  broken-chord figure per chain -- ARP, and after an arpeggio or octave_frame head any restatement of the head
  (`broken_chords`; Bob: "chains of broken chords", "a harmony exercise, not a tune"), so once one is laid no
  other is offered.
- `candidates`, once k distinct kinds are laid: a NON-ADJACENT REUSE of a laid RUN, NEIGH, LEAP_FILL or OSC kind
  (REUSED) by its `last` counts -- Bob's must-fix, fill by reuse, never by fresh figures. So a restatement operation
  or an ARP is stated at most once, no two adjacent slots share a kind, and the distinct count never exceeds the
  drawn k: the distinct-operation stop stays at Bach's band.
A kind whose role weight is zero is not offered; a kind the chain STRUCK in this slot (it could not be laid) is
left out until the slot is laid.
"""
import random
from collections.abc import Sequence

from common.constants import SPIN_RESTATEMENT_OPERATIONS, SPIN_OPERATIONS
from counterpoint.gesture_source import ARPEGGIO, OCTAVE_FRAME
from counterpoint.gesture_spin import weighted_key
from counterpoint.spin_seam import SpinContext
from counterpoint.spin_restate import motion_cell
from theory.cell_sequence import CELL_SIZES

# The spin operations the chain names itself (common.constants.SPIN_OPERATIONS; the restatements are spin_restate's).
RUN, NEIGH, ARP, LEAP_FILL, OSC, SEQ_NEW = "run", "neigh", "arp", "leap_fill", "osc", "seq_new"
REUSED: frozenset[str] = frozenset({RUN, NEIGH, LEAP_FILL, OSC})   # A6: the only kinds the fill reuses
ABSORBING: frozenset[str] = frozenset({RUN, NEIGH})                # A6: the kinds the leftover is laid into
_BROKEN_HEADS: frozenset[str] = frozenset({ARPEGGIO, OCTAVE_FRAME})  # A6: heads whose restatements break a chord
_ONLY, _FIRST, _MID, _LAST = "only", "first", "mid", "last"
assert REUSED | {ARP, SEQ_NEW} | set(SPIN_RESTATEMENT_OPERATIONS) == set(SPIN_OPERATIONS), (
    f"the chain names {sorted(REUSED | {ARP, SEQ_NEW})} beside the restatements, the census {list(SPIN_OPERATIONS)}")


def broken_chords(head_class: str) -> frozenset[str]:
    """The kinds that state a BROKEN CHORD after a head of *head_class* (A6): ARP, and after an arpeggio or
    octave_frame head any restatement of the head. The one definition the chain draws under and the library
    composer's whole-line falsifier counts by (counterpoint.subject_library_compose.draft_faults)."""
    return frozenset({ARP, *(SPIN_RESTATEMENT_OPERATIONS if head_class in _BROKEN_HEADS else ())})


def draw_k(*, band: str, ctx: SpinContext, rng: random.Random) -> int:
    """The number of distinct operations, by spin.k[band]'s counts over k >= 1."""
    ks: dict[int, int] = {k: n for k, n in ctx.table.k[band].items() if k > 0 and n > 0}
    assert ks, (
        f"the spin table's k at h = {ctx.h}, band {band} is {dict(ctx.table.k[band])}: it offers no chain of one "
        f"operation or more, and k = 0 is never offered (a head with no spin is 'a head and a full stop') -- "
        f"regenerate data/mined/_corpus/subject_spin.yaml with tools/research/mine_subject_openings.py")
    return weighted_key(ks, sorted(ks), rng)


def _offered(operation: str, ctx: SpinContext) -> bool:
    """Whether *operation* may be a new kind for this head: drawable at h, a restatement only of a restatable cell."""
    restatable: bool = len(motion_cell(ctx.head_levels)) >= min(CELL_SIZES)
    return ctx.table.drawable(operation) and (restatable or operation not in SPIN_RESTATEMENT_OPERATIONS)


def candidates(*, used: Sequence[str], k: int, struck: set[str], ctx: SpinContext) -> dict[str, int]:
    """The kinds the next slot may draw after the laid kinds *used*, with their role weights."""
    distinct: set[str] = set(used)
    if len(distinct) >= k:
        pool, role = (distinct & REUSED) - {used[-1]}, _LAST
    else:
        broken: frozenset[str] = broken_chords(ctx.head_class)
        pool = {operation for operation in SPIN_OPERATIONS if operation not in distinct and _offered(operation, ctx)
                and not (operation in broken and distinct & broken)}
        role = _ONLY if k == 1 else _FIRST if not used else _LAST if len(distinct) == k - 1 else _MID
    return {operation: ctx.table.roles[operation][role] for operation in sorted(pool - struck) if ctx.table.roles[operation][role] > 0}
