"""How a phrase's OPENING FIGURE relates to the earlier phrases' (scarlatti_phrase_design.md S5 risk 2, several heads).

A phrase's HEAD is its first *k* upper-staff onsets (`analysis.pattern.pattern_points`): their signed diatonic intervals
(the line pitch's level in the local key in force, so a head restated in another key keeps its intervals) and their
rhythm (the inter-onset intervals, scaled by the shortest, so a head restated in augmentation keeps its rhythm). One
head RELATES to an earlier one by the first of these that holds:

- `same`      -- the intervals and the rhythm both equal (the head restated, transposed or not);
- `intervals` -- the intervals equal, the rhythm not;
- `inverted`  -- the intervals negated, any rhythm;
- `rhythm`    -- the rhythm equal, the intervals not (a new melodic shape on the earlier figure's rhythm);
- `contour`   -- only the direction of each interval equal;
- `new`       -- none of these.

A phrase's relation to the earlier phrases is the strongest it holds to any of them.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from analysis.pattern.pattern_points import UPPER, Onset
from analysis.phrase_returns import Phrase
from register.melody_skeleton import head_reach, unison_share

RELATIONS: tuple[str, ...] = ("same", "intervals", "inverted", "rhythm", "contour", "new")


@dataclass(frozen=True)
class Head:
    """A phrase's opening figure: its signed diatonic intervals and its rhythm (IOIs over the shortest)."""
    intervals: tuple[int, ...]
    rhythm: tuple[Fraction, ...]


def head_of(*, phrase: Phrase, found: tuple[Onset, ...], k: int) -> Head | None:
    """The phrase's head of *k* upper-staff notes, or None when the phrase holds fewer than *k* + 1 of them (the last
    note's length is the IOI to the next onset, so a head of k notes needs k + 1)."""
    assert k >= 2, f"a head is a shape of two notes or more (k {k})"
    upper = [o for o in found if o.staff == UPPER and phrase.start <= o.tick <= phrase.end][:k + 1]
    if len(upper) < k + 1:
        return None
    iois = [b.tick - a.tick for a, b in zip(upper, upper[1:])]
    assert min(iois) > 0, f"upper-staff onsets share a tick in the phrase at {phrase.start} (pattern_points merges them)"
    return Head(intervals=tuple(b.level - a.level for a, b in zip(upper[:k], upper[1:k])),
                rhythm=tuple(Fraction(d, min(iois)) for d in iois))


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def relation(*, head: Head, earlier: Head) -> str:
    """How *head* relates to *earlier* (the module docstring's order)."""
    assert len(head.intervals) == len(earlier.intervals), "heads are compared at one length"
    if head.intervals == earlier.intervals:
        return "same" if head.rhythm == earlier.rhythm else "intervals"
    if head.intervals == tuple(-i for i in earlier.intervals):
        return "inverted"
    if head.rhythm == earlier.rhythm:
        return "rhythm"
    if tuple(map(_sign, head.intervals)) == tuple(map(_sign, earlier.intervals)):
        return "contour"
    return "new"


def strongest(*, head: Head, earlier: list[Head]) -> str:
    """The strongest relation *head* holds to any of *earlier* (`new` when there are none)."""
    found = {relation(head=head, earlier=e) for e in earlier}
    return next((r for r in RELATIONS if r in found), "new")


# The head's length the phrase plan's table is measured at: the Kopfmotiv's (k = 3 and 5 read alike, S11).
HEAD_NOTES: int = 4


# The share of the experts' heads whose reach and repetition the plan's heads may span (S11): an octave leap opens
# 15% of his heads, but beyond this a head neither reads as his nor seats in the right hand's compass; and one pitch
# said four times opens 1.7% of his heads but 12.6% of the subject source's (the H1 screen: a reciting pitch).
HEAD_BOUND_QUANTILE: float = 0.95


def head_table(movements: list[tuple[list[str], list[Head | None]]]) -> dict[str, object]:
    """The phrase plan's HEADS (`planner.binary_phrases_load`): over every movement's NEW phrases with a head, how
    many there are, how many open on an earlier phrase's head exactly (`same`), and how many of those on the piece's
    first phrase's head; and over EVERY phrase's head, the reach up and down and the share of repeated notes
    (`unison_share`) at `HEAD_BOUND_QUANTILE`. A movement is
    (each phrase's material -- `first` / `new` / `return` -- and its head)."""
    every = [head_reach(intervals=h.intervals) for _kinds, heads in movements for h in heads if h is not None]
    repeats = [unison_share(h.intervals) for _kinds, heads in movements for h in heads if h is not None]
    assert every, "no phrase head measured; the corpus holds no phrase marks"
    at = lambda xs: sorted(xs)[min(len(xs) - 1, int(HEAD_BOUND_QUANTILE * len(xs)))]  # noqa: E731
    new = reuse = first = 0
    for kinds, heads in movements:
        assert len(kinds) == len(heads), "one material and one head per phrase"
        for i, (kind, head) in enumerate(zip(kinds, heads)):
            if kind != "new" or head is None:
                continue
            new += 1
            if strongest(head=head, earlier=[e for e in heads[:i] if e is not None]) != "same":
                continue
            reuse += 1
            first += heads[0] is not None and relation(head=head, earlier=heads[0]) == "same"
    return {"heads": {"new": new, "reuse": reuse, "reuse_first": first,
                      "reach_up": at([u for u, _d in every]), "reach_down": at([d for _u, d in every]),
                      "unison": round(at(repeats), 3)}}
