"""The EDGES into a joint secondary node (stage KB3.8a.2, `output/nvoice_parts/kb3/design_kb38a_rev.md` revision c;
`prelude_voices_s2_plan.md` S2.12 `register_companion_edges`): the transition from the previous node's seats to the
node's own. Each edge allows a transition that lacks its voices, and each failure is NAMED, so the solver's
no-transition refusal says which (`DPSpan.edge_rows`).

  pin        at w>=1 the principal is CARRIED: its seat equals the previous window's (w=0's, so `_edge_cost` and the
             seam are unchanged -- the principal's later windows stay `with_later_windows`' derivation);
  approach   the secondary moves at most an octave between consecutive nodes that both seat it, on SOUNDING seats
             (S2.12);
  parallels  no parallel perfect motion between any two voices both nodes seat, on their SOUNDING seats
             (`checker.piece_checker_parallels.is_parallel_perfect_pair`, the checker's own D013 predicate, L017).

S2.12's `tie` edge is not built: the members are each window's chord tones, so a held member is always in both
chords and the row could never refuse (S2.9's holds re-key it). Pure; no RNG.
"""
from collections.abc import Callable, Mapping
from itertools import combinations

from checker.piece_checker_parallels import is_parallel_perfect_pair

EdgeRows = Callable[[Mapping[int, int], Mapping[int, int]], tuple[str, ...]]
Sound = Callable[[Mapping[int, int]], Mapping[int, int]]   # a node's seats -> each voice's sounding seat
_APPROACH_MAX: int = 12      # S2.12: |delta m| <= 12 between consecutive nodes seating the secondary


def companion_edge_rows(*, principal: int, part: int, carried: bool, sound: Sound, prev_sound: Sound | None,
                        tag: str) -> EdgeRows:
    """The edge rows one transition into the node fails (module docstring); *prev_sound* is the previous node's
    sounding map, None where that node is no joint node (it seats one voice, so no pair moves across the edge)."""

    def failed(prev: Mapping[int, int], cur: Mapping[int, int]) -> tuple[str, ...]:
        rows = [f"pin {tag}"] if carried and cur[principal] != prev.get(principal) else []
        before = dict(prev) if prev_sound is None else prev_sound(prev)
        after = sound(cur)
        rows += [f"approach {tag}"] if part in before and abs(after[part] - before[part]) > _APPROACH_MAX else []
        moved = [] if prev_sound is None else sorted(set(before) & set(after))
        parallel = any(is_parallel_perfect_pair(before[a], before[b], after[a], after[b])
                       for a, b in combinations(moved, 2))
        return tuple(rows + ([f"parallels {tag}"] if parallel else []))
    return failed


def as_admissible(rows: EdgeRows) -> Callable[[Mapping[int, int], Mapping[int, int]], bool]:
    """The `DPSpan.edge_admissible` verdict of *rows*: a transition passes when it fails none."""
    return lambda prev, cur: not rows(prev, cur)
