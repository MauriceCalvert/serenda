"""The SECONDARY's role at N>=3 (stage KB3.6a, `output/nvoice_parts/kb3/design_kb36a_kb33.md` revision b;
prelude_voices_s2_plan.md S2.8): drawn per span over the plan vocabulary {C, H} from Bach's 3-voice preludes.

The table is the `fig13` population's `plan_vocabulary` in `data/mined/nvoice/texture_3v/secondary_roles.yaml` (Q4's
ruled 13; R' and T excluded), keyed `runner_seat|principal_role|device`, written by `tools/mine_texture_grammar.py`
with a backed-off chain: a cell's distribution is the deepest level of its chain that the miner KEPT (2 binomial SE
from its parent). A key the table never saw backs off the same way here -- `runner|role|device`, `runner|role`,
`runner`, `(all)` -- to the deepest level that some cell's chain marks kept and whose distribution the file states,
so a cell with no vocabulary outcome (n 1 or 2) resolves to its parent, as the miner's rule would. A kept level with
no stated distribution is refused by name: re-mine.

The runner seat is the corpus RANK (top, mid, bass): REGISTER order, which is a formation's part order (L004: the
parts are declared top to bottom), never the kind of home a part draws -- a trio's parts draw `mined` homes and name
no artefact row. The principal role maps C->C, H->H, T->T and a
co-run principal's R to the mined R'; a PEDAL span's is its holder's modal class (walk->C, drone->H; S2.8). The device
is the block label holding the span's start bar, `none` where the Form plans no blocks (a mined level).
"""
from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.constants import MINED_DIR
from common.constants_rank import RANK_BASS, RANK_MID, RANK_TOP
from common.domain_formation import Formation

SECONDARY_ROLES_PATH: Path = MINED_DIR / "nvoice" / "texture_3v" / "secondary_roles.yaml"
# Q4's ruled population of the keyboard 3-voice prelude (operator 2026-09-17): the 13 figural 3v preludes.
SECONDARY_ROLES_POPULATION: str = "fig13"
_ALL: str = "(all)"
_SEP: str = "|"
# The mined principal-role vocabulary's names for ours: a co-run principal runs (R), which the census calls R'.
_MINED_ROLE: dict[str, str] = {"C": "C", "H": "H", "T": "T", "R": "R'"}
# A pedal principal's role is its holder's modal class (S2.8).
_HOLDER_ROLE: dict[str, str] = {"walk": "C", "drone": "H"}
DEVICE_NONE: str = "none"


@dataclass(frozen=True)
class SecondaryRoleTable:
    """level -> its role distribution (only levels some cell USED), and the levels the miner's chains KEPT."""
    vocabulary: tuple[str, ...]
    distribution: Mapping[str, Mapping[str, float]]
    kept: frozenset[str]


@lru_cache(maxsize=1)
def load_secondary_roles(path: Path = SECONDARY_ROLES_PATH,
                         population: str = SECONDARY_ROLES_POPULATION) -> SecondaryRoleTable:
    """The population's plan-vocabulary table, parsed once (module docstring)."""
    raw = unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path))
    assert isinstance(raw, dict) and population in raw, f"{path}: no population {population!r}"
    table = raw[population]["plan_vocabulary"]
    vocabulary = tuple(table["vocabulary"])
    assert vocabulary and all(isinstance(r, str) for r in vocabulary), f"{path} {population}: no plan vocabulary"
    distribution: dict[str, dict[str, float]] = {}
    kept: set[str] = set()
    for name, cell in table["cells"].items():
        d = exact_keys(raw=cell, keys=frozenset({"n", "observed", "used", "used_n", "distribution",
                                                 "levels_dropped", "chain"}), source=f"{path} {population} {name}")
        dist = {str(k): float(v) for k, v in d["distribution"].items()}
        assert set(dist) <= set(vocabulary) and abs(sum(dist.values()) - 1.0) < 1e-3, (
            f"{path} {population} {name}: distribution {dist} must sum to 1 over the vocabulary {vocabulary}")
        assert distribution.get(d["used"], dist) == dist, (
            f"{path} {population}: level {d['used']!r} states two distributions -- the file is not one table")
        distribution[str(d["used"])] = dist
        kept.update(str(link["level"]) for link in d["chain"] if link["kept"])
    assert _ALL in distribution and _ALL in kept, f"{path} {population}: the (all) level must be stated and kept"
    return SecondaryRoleTable(vocabulary=vocabulary, distribution=distribution, kept=frozenset(kept))


_THREE_RANKS: tuple[str, ...] = (RANK_TOP, RANK_MID, RANK_BASS)


def rank_of(*, formation: Formation, part: int) -> str:
    """*part*'s corpus rank by REGISTER order, its place in the formation's part order (three parts: the table's)."""
    assert len(formation.parts) == len(_THREE_RANKS) and 0 <= part < len(formation.parts), (
        f"formation {formation.name!r}: the secondary-role table is keyed by the three ranks {_THREE_RANKS}; part "
        f"{part} of {len(formation.parts)} has none (four parts are KB4's)")
    return _THREE_RANKS[part]


def mined_principal_role(*, role: str, holders: tuple[str, ...]) -> str:
    """Our principal seat's role in the mined vocabulary: a pedal's (non-empty *holders*) is its modal holder class,
    ties to the first bar's."""
    assert all(h in _HOLDER_ROLE for h in holders), (
        f"pedal holders {holders} name a class outside {sorted(_HOLDER_ROLE)}: the S2.8 key reads walk and drone only")
    if holders:
        modal = max(_HOLDER_ROLE, key=lambda h: (holders.count(h), h == holders[0]))
        return _HOLDER_ROLE[modal]
    assert role in _MINED_ROLE, f"principal role {role!r} has no mined name ({sorted(_MINED_ROLE)})"
    return _MINED_ROLE[role]


def resolve(*, table: SecondaryRoleTable, runner_rank: str, principal_role: str, device: str) -> Mapping[str, float]:
    """The secondary's role distribution for a span (module docstring)."""
    assert runner_rank in _THREE_RANKS, f"runner rank {runner_rank!r} is not one of {_THREE_RANKS}"
    levels = (_SEP.join((runner_rank, principal_role, device)), _SEP.join((runner_rank, principal_role)), runner_rank,
              _ALL)
    level = next(lv for lv in levels if lv in table.kept)
    assert level in table.distribution, (
        f"the secondary-role level {level!r} is kept by the miner's chain but the file states no distribution for "
        f"it -- re-mine with tools/mine_texture_grammar.py so every kept level a planner can reach is stated")
    return table.distribution[level]


def draw_role(*, distribution: Mapping[str, float], vocabulary: tuple[str, ...], coin: float) -> str:
    """The role a coin in [0, 1) picks, cumulatively over the vocabulary's order, the shares normalised (the file
    states them to three decimals)."""
    assert 0.0 <= coin < 1.0, f"a role coin lies in [0, 1), got {coin}"
    shares = [distribution.get(role, 0.0) for role in vocabulary]
    whole = sum(shares)
    assert whole > 0.0, f"the distribution {dict(distribution)} gives no share to the vocabulary {vocabulary}"
    total = 0.0
    for role, share in zip(vocabulary, shares):
        total += share / whole
        if coin < total:
            return role
    return vocabulary[max(i for i, s in enumerate(shares) if s > 0.0)]
