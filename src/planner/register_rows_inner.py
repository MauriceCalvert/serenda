"""The INNER-ROW fields of the register hull artefact (`schema: rows`), split off `planner.register_rank_rows`
(M008), which owns the row list and the movement entry and calls this parse for the fields below.

They are the fields only a row between the first and the last gives meaning to, REQUIRED iff the artefact has at
least INNER_ROWS_FROM rows and refused below it (RQ14): a movement's `metre`, its runner-state bars and homes, and
each inner row's `phi`; a row's `bar_median_home` and `reach`. Only the 3-row `preludes_3v` artefact carries them.
The engine reads none of them (the kept S0 census tools do), and the parts core's K8 deletes them
(nvoice_parts.md S9.1 S43). A runner STATE is named by the lone runner's row, `none` or `multi`.
"""
from collections.abc import Mapping
from dataclasses import dataclass

from common.artefact_gates import ascending, count, exact_keys, number, optional

INNER_ROWS_FROM: int = 3             # the row count from which the inner-row fields exist
STATE_NONE: str = "none"             # a runner state: no row runs the figure
STATE_MULTI: str = "multi"           # a runner state: several do
REACH_COUNT: int = 2                 # a reach entry is [low, high]
PARAM_KEYS_INNER: frozenset[str] = frozenset({"bar_median_home", "reach"})
ENTRY_KEYS_INNER: frozenset[str] = frozenset({"metre", "state_bars", "state_homes", "phi"})


@dataclass(frozen=True)
class InnerEntry:
    """One movement's inner-row fields (N >= 3)."""
    metre: str
    state_bars: Mapping[str, int]                           # runner state -> bars
    state_homes: Mapping[str, Mapping[str, float | None]]   # row -> runner state -> home
    phi: Mapping[str, Mapping[str, float | None]]           # inner row -> runner state -> phi


def inner(rows: tuple[str, ...]) -> bool:
    """Whether the artefact has an inner row, and so the inner-row fields."""
    return len(rows) >= INNER_ROWS_FROM


def state_names(rows: tuple[str, ...]) -> tuple[str, ...]:
    """The runner states a home is keyed by: each lone runner row, no runner, or several runners."""
    return rows + (STATE_NONE, STATE_MULTI)


def inner_params(*, d: Mapping[str, object], rows: tuple[str, ...],
                 source: str) -> tuple[float | None, tuple[float, float] | None]:
    """A row's (`bar_median_home`, `reach`) at N >= 3 -- the median bar-median home and the bar-median p05/p95
    about it -- else (None, None)."""
    if not inner(rows):
        return None, None
    reach = ascending(raw=d["reach"], length=REACH_COUNT, source=f"{source} reach")
    return number(raw=d["bar_median_home"], source=f"{source} bar_median_home"), (reach[0], reach[1])


def _states(*, raw: object, rows: tuple[str, ...], source: str) -> dict[str, float | None]:
    d = exact_keys(raw=raw, keys=frozenset(state_names(rows)), source=source)
    return {s: optional(raw=v, source=f"{source}.{s}") for s, v in d.items()}


def inner_entry(*, d: Mapping[str, object], rows: tuple[str, ...], source: str) -> InnerEntry | None:
    """A movement's inner-row fields at N >= 3 -- its metre (n/d), runner-state bars and homes, and each inner row's
    phi -- else None."""
    if not inner(rows):
        return None
    metre = d["metre"]
    assert isinstance(metre, str) and metre.count("/") == 1, f"{source}: metre {metre!r} is not n/d"
    return InnerEntry(
        metre=metre,
        state_bars={s: count(raw=v, source=f"{source} state_bars.{s}") for s, v in exact_keys(
            raw=d["state_bars"], keys=frozenset(state_names(rows)), source=f"{source} state_bars").items()},
        state_homes={r: _states(raw=v, rows=rows, source=f"{source} state_homes.{r}") for r, v in exact_keys(
            raw=d["state_homes"], keys=frozenset(rows), source=f"{source} state_homes").items()},
        phi={r: _states(raw=v, rows=rows, source=f"{source} phi.{r}") for r, v in exact_keys(
            raw=d["phi"], keys=frozenset(rows[1:-1]), source=f"{source} phi").items()})
