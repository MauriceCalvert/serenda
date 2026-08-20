# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Pure diatonic-position geometry for line diminution (design S16).

A diminution fills a segment with a STEPWISE path in pitch-level space, because
`theory.harmony_realise` drives pitch off the pitch-level contour: one diatonic step is
`delta_pl = +/-1`. An all-stepwise fill is #0313-safe by construction -- `piece_checker_exposed_sustain`
spares a second that steps to its successor, so every figured second resolves. IO-free and
deterministic (A008).
"""
from __future__ import annotations


def stepwise_walk(pl_from: int, target: int, n: int) -> list[int]:
    """*n* pitch levels starting at *pl_from*, each a diatonic step (+/-1) toward *target*;
    on arrival it oscillates onto the lower neighbour (`target - 1`) and back, so the path is
    always stepwise and never re-articulates. `n == 1` yields just the anchor (`[pl_from]`)."""
    assert n >= 1, f"a segment carries at least its anchor onset, got n={n}"
    out: list[int] = [pl_from]
    cur: int = pl_from
    for _ in range(n - 1):
        if cur < target:
            cur += 1
        elif cur > target:
            cur -= 1
        else:
            cur = target - 1     # at the target: dip to the lower neighbour; next step returns
        out.append(cur)
    return out


def running_walk(pl_from: int, n: int, half_width: int, direction: int) -> list[int]:
    """*n* pitch levels: a diatonic scale from *pl_from* moving *direction* (+/-1), REFLECTING
    when it reaches +/-*half_width* from *pl_from* -- a running perpetual-motion figure that is
    stepwise, stays inside the excursion band (born-in-compass, never a cap), and does not loop a
    short neighbour cell (so it fills a long span without a literal_repeat). The terminal segment
    has no next anchor, so it runs rather than oscillating on one pitch."""
    assert n >= 1 and half_width >= 1 and direction in (-1, 1), (n, half_width, direction)
    lo: int = pl_from - half_width
    hi: int = pl_from + half_width
    out: list[int] = [pl_from]
    cur: int = pl_from
    d: int = direction
    for _ in range(n - 1):
        if cur + d > hi:
            d = -1
        elif cur + d < lo:
            d = 1
        cur += d
        out.append(cur)
    return out


def derived_degrees(deg0: int, pl0: int, pls: list[int]) -> list[int]:
    """The 1-based diatonic degree at each pitch level, given that *pl0* sits on degree *deg0*
    (each +1 pitch level == +1 degree). Realise reads only `degrees[0]` for pitch, but the
    per-note degree is carried true so the checker's degree-aware reads see the real line."""
    # +1 pitch-level == +1 diatonic degree, so the pl-delta (pl - pl0) advances the 0-based
    # degree (deg0 - 1); mod-7 wraps the octave, +1 restores the 1-based degree.
    return [((deg0 - 1 + (pl - pl0)) % 7) + 1 for pl in pls]  # lawcheck: L028 pl-delta advances the degree (+1 pl == +1 degree)
