"""The register frame's COMPANION GEOMETRY (stage KB3.8a.1, `output/nvoice_parts/kb3/design_kb38a_rev.md` S1;
nvoice_parts.md S6.3, S10.6 item 224): the rank fields the N>=3 register DP's secondary rows read, re-promoted into
the production artefact by the miner and projected here onto the formation's PARTS.

- `parse_companion_floors`: the artefact's `companion_floors` (from three rows; the RULED `all_sounding_bars` reading,
  prelude_voices.md S9 ruling 1): R7(b), runner row -> each ADJACENT companion row (Bach's p10 from the runner's bar
  extreme to the companion's bar median), and A2, lone OUTER runner row -> the gap floor between its two companions'
  bar medians. Absolutely defensive: exact key sets, adjacency by the artefact's own row order.
- `companion_geometry`: the frame fields, by part. `pair_floors[(runner, companion)]` for every
  `Formation.order_pairs()` pair in both orientations (the floors re-derived per within-body adjacent PART pair:
  keyboard parts are identified by order, so a part pair is its rows' pair, S6.3); `companion_floor[runner]` for each
  part whose row is an outer one; `member_band[part]` the POPULATION's row band (`population_bands`, KB3.8a.3: one
  movement's p05/p95 was a hard row stricter than Bach's own edge) re-centred on the part's DRAWN home (the band is an
  offset about M1's home, so moving it onto the drawn home is a translation). All three empty for an artefact that states none (every 2-row frame): no new draw.
  The floors were measured on ONE keyboard (fig13), so a formation that seats the floored rows on several bodies has
  no ruling and is refused, never read across players.
"""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from common.artefact_gates import exact_keys, number
from common.domain_formation import Formation
from common.domain_register import HomeBand
from planner.register_rank_rows import RegisterMovement

_RUNNER_KEY: str = "companion_runner"
_PAIR_KEY: str = "companion_companion"


@dataclass(frozen=True)
class CompanionFloors:
    runner: Mapping[str, Mapping[str, float]]   # R7(b): runner row -> adjacent companion row -> floor (semitones)
    companion: Mapping[str, float]              # A2: lone outer runner row -> its companions' gap floor


@dataclass(frozen=True)
class CompanionGeometry:
    """The frame's companion fields by part (`RegisterFrame.pair_floors` / `companion_floor` / `member_band`)."""
    pair_floors: Mapping[tuple[int, int], float] = field(default_factory=dict)
    companion_floor: Mapping[int, float] = field(default_factory=dict)
    member_band: Mapping[int, tuple[float, float]] = field(default_factory=dict)


def parse_companion_floors(*, raw: object, rows: tuple[str, ...], source: str) -> CompanionFloors:
    """Validate the artefact's `companion_floors` against its *rows*: every row a runner with exactly its adjacent
    rows as companions, the A2 table keyed by the two outer rows."""
    d = exact_keys(raw=raw, keys=frozenset({_RUNNER_KEY, _PAIR_KEY}), source=source)
    runner = exact_keys(raw=d[_RUNNER_KEY], keys=frozenset(rows), source=f"{source}.{_RUNNER_KEY}")
    adjacent = {r: frozenset(rows[j] for j in (i - 1, i + 1) if 0 <= j < len(rows)) for i, r in enumerate(rows)}
    pairs = exact_keys(raw=d[_PAIR_KEY], keys=frozenset((rows[0], rows[-1])), source=f"{source}.{_PAIR_KEY}")
    return CompanionFloors(
        runner={r: {c: number(raw=v, source=f"{source}.{_RUNNER_KEY}.{r}.{c}") for c, v in exact_keys(
            raw=runner[r], keys=adjacent[r], source=f"{source}.{_RUNNER_KEY}.{r}").items()} for r in rows},
        companion={r: number(raw=v, source=f"{source}.{_PAIR_KEY}.{r}") for r, v in pairs.items()})


def population_bands(*, movements: Sequence[RegisterMovement],
                     rows: tuple[str, ...]) -> dict[str, tuple[float, float] | None]:
    """Each row's member band over the WHOLE population (KB3.8a.3, decision item 225): the lowest low and the highest
    high any movement attests -- each edge one movement's extreme, so the band trims only the extremes and is never
    stricter than Bach's own edge (KB3.5's precedent); None for a row no movement bands (every 2-row artefact)."""
    out: dict[str, tuple[float, float] | None] = {}
    for row in rows:
        stated = [b for m in movements if (b := m.params[row].member_band) is not None]
        out[row] = (min(lo for lo, _hi in stated), max(hi for _lo, hi in stated)) if stated else None
    return out


def companion_geometry(*, floors: CompanionFloors | None, formation: Formation,
                       part_rows: tuple[tuple[int, str], ...], bands: Mapping[str, tuple[float, float] | None],
                       home: Mapping[int, HomeBand]) -> CompanionGeometry:
    """The frame's companion fields by part (module docstring); empty with no *floors*. *bands* is the dominant
    movement's member band per row."""
    if floors is None:
        assert all(b is None for b in bands.values()), (
            f"companion geometry: rows {sorted(r for r, b in bands.items() if b is not None)} state a member band and "
            f"the artefact states no companion floors -- the miner writes both from three rows, or neither")
        return CompanionGeometry()
    assert len({formation.parts[part].body for part, _row in part_rows}) == 1, (
        f"companion geometry: formation {formation.name!r} seats the floored rows on bodies "
        f"{sorted({formation.parts[p].body for p, _r in part_rows})}; the floors were measured on one keyboard, so no "
        f"ruling reads them across players")
    row_of = dict(part_rows)
    pair_floors: dict[tuple[int, int], float] = {}
    for upper, lower in formation.order_pairs():
        a, b = row_of[upper], row_of[lower]
        assert b in floors.runner[a] and a in floors.runner[b], (
            f"companion geometry: formation {formation.name!r} orders parts {upper} ({a}) over {lower} ({b}), rows "
            f"the artefact does not hold adjacent ({ {r: sorted(c) for r, c in floors.runner.items()} }) -- a body's "
            f"adjacent parts read adjacent rows")
        pair_floors[(upper, lower)], pair_floors[(lower, upper)] = floors.runner[a][b], floors.runner[b][a]
    stated = {part: band for part, row in part_rows if (band := bands[row]) is not None}
    assert len(stated) == len(part_rows), (
        f"companion geometry: rows {sorted(r for r, b in bands.items() if b is None)} state no member band beside "
        f"the artefact's companion floors -- the miner writes both from three rows")
    return CompanionGeometry(
        pair_floors=pair_floors,
        companion_floor={part: floors.companion[row] for part, row in part_rows if row in floors.companion},
        member_band={part: (home[part].centre + lo, home[part].centre + hi) for part, (lo, hi) in stated.items()})
