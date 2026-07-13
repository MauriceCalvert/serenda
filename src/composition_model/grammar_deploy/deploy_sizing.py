"""Phase sizing -- apportion body bars over the flattened phases (doc SS6 stage 6).

Two phase classes: FIXED-budget phases carry a ``bars_fixed`` param (STATE=4,
GATHER-dominant=3, GATHER-tonic=2, CLOSE=0); the rest (SPIN/SWAP) absorb the
REMAINDER, split evenly with the last taking the odd bar -- byte-identical to the
shipped prelude_arch spin_a/spin_b split, which is what preserves the carrier-swap
point. The total spin room is floored at MIN_SPIN_BARS. A cursor walks from bar 1
and must cover exactly to body_end (the same guard _phase_spans uses).
"""
from dataclasses import dataclass

from common.constants_prelude import MIN_SPIN_BARS

from baroque_grammar.phase import Phase

_BARS_FIXED = "bars_fixed"


@dataclass(frozen=True)
class SizedPhase:
    phase: Phase
    start_bar: int
    bars: int


def _even_split(*, total: int, parts: int) -> list[int]:
    base = total // parts
    return [base] * (parts - 1) + [total - base * (parts - 1)]


def _bars_by_id(*, phases: tuple[Phase, ...], absorbers: list[Phase], shares: list[int]) -> dict:
    share_of = dict(zip((p.id for p in absorbers), shares))
    return {
        p.id: share_of[p.id] if p.id in share_of else int(p.get(key=_BARS_FIXED))
        for p in phases
    }


def size_phases(
    *, node: str, phases: tuple[Phase, ...], body_end: int,
) -> tuple[SizedPhase, ...]:
    """Assign each phase its bar span; the SPIN/SWAP absorbers share the remainder."""
    absorbers = [p for p in phases if p.get(key=_BARS_FIXED) is None]
    fixed_total = sum(
        int(p.get(key=_BARS_FIXED)) for p in phases if p.get(key=_BARS_FIXED) is not None)
    remainder = body_end - fixed_total
    assert (not absorbers) or remainder >= MIN_SPIN_BARS, (
        f"{node}: {body_end} body bars leave {remainder} for the spin (need >= "
        f"{MIN_SPIN_BARS}); ask for more total bars (a prelude wants room to travel)")
    shares = _even_split(total=remainder, parts=len(absorbers)) if absorbers else []
    bars_by_id = _bars_by_id(phases=phases, absorbers=absorbers, shares=shares)
    out: list[SizedPhase] = []
    cursor = 1
    for p in phases:
        out.append(SizedPhase(phase=p, start_bar=cursor, bars=bars_by_id[p.id]))
        cursor += bars_by_id[p.id]
    assert cursor == body_end + 1, (
        f"{node}: phases covered to bar {cursor - 1}, expected body_end {body_end}")
    return tuple(out)
