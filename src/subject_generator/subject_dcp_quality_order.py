"""The LIBRARY ORDER of a DCP sweep frame: SUBJECT QUALITY FIRST (subject_quality_first.md P8 and 'The ranking in
full'; operator rulings R5 and Q2, 2026-09-29).

The ranked order IS the library a piece can reach: a compose draws from the manifest's listed top span unioned with
the always-full prize span. The rows reaching `quality_order` are ONE per subject -- subject_dcp_result_rank has
already chosen each subject's countersubject, the only thing capability decides. They are then ORDERED, never
screened: every row is listed, a frame never empties (#0497, #0498), and the rung stays a stamp and a genre query.

1. QUALITY, outermost, one boolean: the rows whose subject line carries no listener-named fault (subject_faults
   gives ()) precede every faulted row. No count of flags and no priority among them -- no exchange rate exists
   between two listeners' faults (the canon_select precedent).
2. HEAD CLASS inside each stratum, alternated at the given prior (the library's: Bach's class shares, R3): the next
   row comes from the class furthest behind its quota, ties in HEAD_CLASSES order. No class goes first (#0157) and
   none is removed (#0350); a class that runs out yields its turns.
3. NOTE COUNT inside a (stratum, class) group, alternated at that group's OWN shares (the 2026-09-15
   density-neutral ruling), so the listed top keeps the density the composer made.
4. SWEEP ORDER inside one note count: seed, mode, opening degree, then the unit's own collection order -- a uniform
   sample across the sweep, never an order of merit (Q2). Capability, stretto and CS life never order subjects: any
   capability tie-break would refill the listed span from the stretto-certified ~14% of survivors, the static,
   friction-free material the operator heard as faulty (#0496, #0503).
"""
from collections import Counter
from collections.abc import Callable, Hashable, Mapping

from counterpoint.gesture_source import HEAD_CLASSES, classify
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_faults import subject_faults

# The header stamp naming this order (subject_dcp_report): in a manifest stamped with it no faulted row precedes a
# fault-free one in either span.
QUALITY_ORDER: str = "quality_first"


def head_class_of(result: DcpSubjectResult) -> str:
    """The subject's head class: the corpus classifier over its kopfmotiv pitch levels. Product-free -- a composed
    head classifies as the class it was drawn from, and so does the pinned head of a row in a frame the retired
    joint solve built."""
    pair = result.pair
    return classify(tuple(pair.subject_pitch_levels[:pair.zones.kopfmotiv_end]))


def result_faults(result: DcpSubjectResult) -> tuple[str, ...]:
    """The listener-fault ledger's ids for the survivor's SUBJECT line (never its countersubjects), in ledger
    order; () for a fault-free subject."""
    pair = result.pair
    return subject_faults(pitch_levels=pair.subject_pitch_levels, alteration=pair.subject_alteration)


def sweep_order(result: DcpSubjectResult) -> tuple:
    """Seed, then mode, then opening degree, then the unit's own collection order -- a uniform sample across the
    sweep with both modes and both openings interleaved, and independent of the order a process pool completes
    its units in (A005)."""
    mode, opening_degree, seed = result.unit
    return (seed, mode, opening_degree, result.ordinal)


def _interleave(rows: list[DcpSubjectResult], *, key: Callable[[DcpSubjectResult], Hashable],
                weights: Mapping[Hashable, float]) -> list[DcpSubjectResult]:
    """*rows* alternated over *key* at *weights*: each next row comes from the group furthest behind its
    quota (share x rows placed so far; ties go to the order of *weights*), in that group's own order.
    While every group still has rows, each group's count in any prefix stays within one row of its quota;
    a group that runs out yields its turns to the rest."""
    queues: dict[Hashable, list[DcpSubjectResult]] = {group: [] for group in weights}
    for row in rows:
        queues[key(row)].append(row)
    placed: dict[Hashable, int] = dict.fromkeys(weights, 0)
    out: list[DcpSubjectResult] = []
    for position in range(1, len(rows) + 1):
        open_groups: list[Hashable] = [g for g in weights if placed[g] < len(queues[g])]
        chosen: Hashable = max(open_groups, key=lambda g: weights[g] * position - placed[g])
        out.append(queues[chosen][placed[chosen]])
        placed[chosen] += 1
    return out


def _note_count(result: DcpSubjectResult) -> int:
    """How many notes the subject states -- the density the listed order must not skew."""
    return len(result.pair.subject_degrees)


def _density_neutral(rows: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """*rows* (one class of one stratum, in sweep order) alternated over note count at their OWN shares: every
    prefix keeps the note-count mix of the whole group, and within one count sweep order stands."""
    counts: Counter[int] = Counter(_note_count(row) for row in rows)
    return _interleave(rows, key=_note_count, weights={n: counts[n] / len(rows) for n in sorted(counts)})


def _class_alternated(rows: list[DcpSubjectResult], weights: Mapping[str, float]) -> list[DcpSubjectResult]:
    """One stratum's rows alternated over head class at *weights*, each class's own queue first made
    density-neutral."""
    by_class: list[DcpSubjectResult] = [
        row for cls in weights for row in _density_neutral([r for r in rows if head_class_of(r) == cls])]
    return _interleave(by_class, key=head_class_of, weights=weights)


def quality_order(rows: list[DcpSubjectResult], *, prior: Mapping[str, float]) -> list[DcpSubjectResult]:
    """*rows* (one per subject) in the library order: the fault-free stratum, then the faulted one, each alternated
    over head class at *prior* and inside a class over note count, in sweep order within one count. Every row is
    returned exactly once."""
    assert set(prior) == set(HEAD_CLASSES), (
        f"the class prior names {sorted(prior)}, not every head class {list(HEAD_CLASSES)}: no class may be "
        f"dropped from the order (#0350) -- pass counterpoint.subject_heads_library.library_prior()")
    weights: dict[str, float] = {cls: prior[cls] for cls in HEAD_CLASSES}
    strata: dict[bool, list[DcpSubjectResult]] = {True: [], False: []}
    for row in sorted(rows, key=sweep_order):
        strata[not result_faults(row)].append(row)
    return _class_alternated(strata[True], weights) + _class_alternated(strata[False], weights)
