"""The ritornello program fit: seed-drawn segment lengths (bwv1054_genre.md S2).

`fit_program` is a pure function of (seed, requested_total): the model calls it
from BOTH resolve_total_bars and build_sections and gets the same fit (stateless
strategy, A005 -- all RNG here, none in the renderers). total = 2*A + B (the da
capo replays A's plan). An explicit --total-bars is honoured by walking the
stretchables toward it; outside the legal band it throws naming the band (L021).
The stretchable table (draw order = walk order) and the odd-delta field set are
data (data/ritornello/program.yaml); totals DERIVE from the composed skeletons'
span sums -- there is no hand-written length arithmetic. The fit is key-free
(program_validate pins rung-length key-independence), so lengths are computed
against a fixed internal key.
"""

import random

from ritornello.plan_types import ProgramFit, fit_value
from ritornello.program_loader import load_program
from ritornello.program_segments import expand_entries, spec_bars
from ritornello.program_types import ProgramTable

_SEED_PROGRAM_SALT: int = 1054
_MAX_FIT_STEPS: int = 64
_FIT_KEY: str = "C"   # any major key: the fit is key-free (program_validate)


def total_bars_of(fit: ProgramFit) -> int:
    """2*A + B, each part summed from its composed segment skeletons."""
    a_specs, b_specs = expand_entries(fit=fit, home_key=_FIT_KEY)
    a: int = sum(spec_bars(spec=s) for s in a_specs)
    b: int = sum(spec_bars(spec=s) for s in b_specs)
    return 2 * a + b


def _bound_fit(low: bool) -> ProgramFit:
    table: ProgramTable = load_program()
    values: tuple[tuple[str, int], ...] = tuple(
        (r.field, r.lo if low else r.hi) for r in table.ranges
    )
    return ProgramFit(values=values, rung_step=table.rung_choices[0])


def legal_band() -> tuple[int, int]:
    """The reachable [min, max] total-bars band."""
    return total_bars_of(_bound_fit(low=True)), total_bars_of(_bound_fit(low=False))


def _with(*, fit: ProgramFit, name: str, value: int) -> ProgramFit:
    values: tuple[tuple[str, int], ...] = tuple(
        (f, value if f == name else v) for f, v in fit.values
    )
    return ProgramFit(values=values, rung_step=fit.rung_step)


def _move(fit: ProgramFit, grow: bool, odd_delta: bool) -> ProgramFit | None:
    """One step of the walk: the first field of the requested delta-parity
    with room in the requested direction, or None when that class is stuck."""
    table: ProgramTable = load_program()
    for rng_ in table.ranges:
        if (rng_.field in table.odd_delta) != odd_delta:
            continue
        value: int = fit_value(fit=fit, name=rng_.field)
        if grow and value < rng_.hi:
            return _with(fit=fit, name=rng_.field, value=value + 1)
        if not grow and value > rng_.lo:
            return _with(fit=fit, name=rng_.field, value=value - 1)
    return None


def _adjust(fit: ProgramFit, requested: int) -> ProgramFit:
    """Walk the stretchables to the requested total. Parity first (one
    odd-delta move), then even-delta moves only -- an odd-delta field may
    still be used in the even phase, but always as a same-direction PAIR, so
    parity never re-breaks (each loop iteration reduces |diff| by exactly 2)."""
    if (requested - total_bars_of(fit)) % 2 != 0:
        moved: ProgramFit | None = _move(
            fit=fit, grow=requested > total_bars_of(fit), odd_delta=True,
        )
        assert moved is not None, (
            f"cannot reach the odd total {requested}: both odd-delta fields "
            f"({sorted(load_program().odd_delta)}) are at their bounds; pick "
            f"an even --total-bars or one nearer the band centre"
        )
        fit = moved
    steps: int = 0
    while total_bars_of(fit) != requested:
        assert steps < _MAX_FIT_STEPS, (
            f"program fit cannot reach {requested} from {total_bars_of(fit)} "
            f"(L011 guard)"
        )
        grow: bool = total_bars_of(fit) < requested
        nxt: ProgramFit | None = _move(fit=fit, grow=grow, odd_delta=False)
        if nxt is None:
            first: ProgramFit | None = _move(fit=fit, grow=grow, odd_delta=True)
            second: ProgramFit | None = (
                None if first is None
                else _move(fit=first, grow=grow, odd_delta=True)
            )
            assert second is not None, (
                f"program fit is stuck at {total_bars_of(fit)} short of "
                f"{requested}: every stretchable is at its bound; pick a "
                f"--total-bars nearer the band centre"
            )
            nxt = second
        fit = nxt
        steps += 1
    return fit


def fit_program(seed: int, requested: int | None) -> ProgramFit:
    """Draw the fit; honour an explicit total within the legal band, else throw."""
    table: ProgramTable = load_program()
    rng = random.Random(seed + _SEED_PROGRAM_SALT)
    drawn: tuple[tuple[str, int], ...] = tuple(
        (r.field, rng.randint(r.lo, r.hi)) for r in table.ranges
    )
    fit = ProgramFit(values=drawn, rung_step=rng.choice(table.rung_choices))
    if requested is None:
        return fit
    lo, hi = legal_band()
    assert lo <= requested <= hi, (
        f"--total-bars {requested} outside the bwv1054 legal band [{lo}, {hi}] "
        f"(total = 2*A + B, bwv1054_genre.md S2); pick a value in the band or "
        f"omit --total-bars"
    )
    return _adjust(fit=fit, requested=requested)
