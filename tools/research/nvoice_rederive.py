"""Re-deriving a pinned population from its own recipe, against the live corpus.

`members:` is the list the design measured; `derive:` is how it is reproduced. A member that no longer
passes its family's selection is a HARD STOP, not a silent drop.

The recipe verbs are `data/selection/populations.yaml`'s; this module is their interpreter. It used to
be a hand-written script naming each population and its filter as a lambda, which is why adding one
meant editing code.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Mapping, Sequence

import nvoice_selection_load as sl
from nvoice_movement_key import MovementKey
from nvoice_piece import NVoicePiece
from nvoice_population import BAR_MEASURE_CENSUS_FULL, FROM_MEMBERS, Population
from nvoice_select_actuators import select_actuators
from nvoice_select_lines import base_keys, select_lines
from nvoice_select_streams import select_streams
from nvoice_verdict import Verdict, passes
from nvoice_settings import (CRITERIA, FAMILY_ACTUATORS, FAMILY_STREAMS, POPULATION_DATA, movement_set,
                             numbers_of, overlap_max_of)


_PoolKey = tuple[str, int, float]


def judge(conn: sqlite3.Connection, key: MovementKey, pop: Population) -> tuple[Verdict, NVoicePiece | None]:
    """One movement judged as THIS population is judged: its family, its voice count(s), its gate overrides.
    The ACTUATORS family assembles no piece (figure memory reads it through `figure_memory_corpus`)."""
    if pop.family == FAMILY_ACTUATORS:
        return select_actuators(conn, key, pop.voice_counts)
    if pop.family == FAMILY_STREAMS:
        return select_streams(conn, key, pop.voices, overlap_max=overlap_max_of(pop))
    return select_lines(conn, key, pop.voices)

def load_population(conn: sqlite3.Connection, pop: Population) -> tuple[NVoicePiece, ...]:
    """Every member of a pinned population, selected by its family. A member that no longer passes throws."""
    assert pop.family != FAMILY_ACTUATORS, (
        f"population {pop.name} is an {FAMILY_ACTUATORS} population: no rank-ordered piece is assembled for it. "
        f"Read it through tools/research/figure_memory_corpus.py")
    out = []
    for key in pop.members:
        verdict, piece = judge(conn, key, pop)
        assert piece is not None, (
            f"population {pop.name}: {key.label} no longer passes {pop.family} selection {list(verdict.reasons)}. "
            f"The pinned population does not reproduce on this corpus: a hard stop, re-derive and report")
        out.append(piece)
    return tuple(out)

@dataclass(frozen=True)
class BasePool:
    """A base read once at one voice count: every verdict, and the candidates the family offers from them."""
    judged: tuple[Verdict, ...]
    candidates: tuple[Verdict, ...]

@dataclass(frozen=True)
class Derivation:
    population: Population
    derived: tuple[MovementKey, ...]
    derived_bars: int
    not_selected: tuple[Verdict, ...]   # the candidates this population was chosen from and did not take
    pool: tuple[Verdict, ...]           # every candidate, so a child population draws from the same reading

    @property
    def reproduces(self) -> bool:
        same = set(self.derived) == set(self.population.members)
        return same and (self.population.design_bars is None or self.derived_bars == self.population.design_bars)

@dataclass(frozen=True)
class Rederivation:
    derivations: tuple[Derivation, ...]
    notes: Mapping[str, object]         # negative results and base accounting, staged beside the populations

def _bars(verdicts: Sequence[Verdict], measure: str) -> int:
    return sum(v.census_full_bars if measure == BAR_MEASURE_CENSUS_FULL else v.n_bars for v in verdicts)

def _summary(v: Verdict) -> dict[str, object]:
    return {"movement": v.key.as_triple(), "metre": v.metre, "live_voices": v.live_voices,
            "reasons": list(v.reasons), **v.stats()}

def _candidacy(verdicts: Sequence[Verdict], family: sl.Family, voices: int) -> tuple[Verdict, ...]:
    """Which of a base's verdicts a family offers as candidates -- its declared `candidacy` rule.

    The two families differ here, and the difference shows in every reject list, so it is declared rather
    than implied: STREAMS reads a movement AT a voice count, so one with another live count is no
    candidate at this N (it is one at its own); LINES censuses the whole scope at once and records the
    line count as a refusal, so every scope member stays a candidate and says why it was refused.
    """
    if family.candidacy == sl.CANDIDACY_WHOLE_SCOPE:
        return tuple(verdicts)
    return tuple(v for v in verdicts if v.live_voices == voices)


def _base_pool(conn: sqlite3.Connection, pop: Population, cache: dict[_PoolKey, BasePool]) -> BasePool:
    """This population's base, read at its voice count and gates. Cached, because several populations
    read one base and re-reading it would be the same corpus pass three times."""
    base = POPULATION_DATA.bases[pop.derive.base]
    at: _PoolKey = (base.name, pop.voices, overlap_max_of(pop))
    if at not in cache:
        judged = tuple(judge(conn, k, pop)[0] for k in base_keys(conn, base))
        cache[at] = BasePool(judged, _candidacy(judged, CRITERIA.families[pop.family], pop.voices))
    return cache[at]

def _pool(conn: sqlite3.Connection, pop: Population, done: Mapping[str, Derivation],
          cache: dict[_PoolKey, BasePool]) -> tuple[Verdict, ...]:
    """The candidates a population is chosen from: its own members, its parent's kept reading, the union of
    several parents' kept readings plus any named extras, or its base read at its own voice count."""
    d = pop.derive
    if d.parent == FROM_MEMBERS:
        return tuple(judge(conn, k, pop)[0] for k in pop.members)
    if d.union:
        kept = tuple(v for name in d.union for v in done[name].pool if v.key in done[name].derived)
        return kept + tuple(judge(conn, k, pop)[0] for k in (movement_set(d.plus) if d.plus else ()))
    if d.parent:
        parent = done[d.parent]
        return tuple(v for v in parent.pool if v.key in parent.derived)
    return _base_pool(conn, pop, cache).candidates

def _chosen(v: Verdict, pop: Population) -> bool:
    """The last narrowing: the named selection, then the number sets, then the movement set it drops."""
    d = pop.derive
    if not passes(v, d.keep):
        return False
    if d.numbers_in and v.key.number not in numbers_of(d.numbers_in):
        return False
    if d.numbers_not_in and v.key.number in numbers_of(d.numbers_not_in):
        return False
    return not d.without or v.key not in POPULATION_DATA.movement_sets[d.without].members

def _derive(conn: sqlite3.Connection, pop: Population, done: Mapping[str, Derivation],
            cache: dict[_PoolKey, BasePool]) -> Derivation:
    """One population re-derived. `candidates:` narrows BEFORE the reject list is taken, which is what keeps
    a reject list about its own question -- `lute`'s rejects are the figural non-lute movements, not every
    two-voice prelude in the slice."""
    pool = _pool(conn, pop, done, cache)
    narrowed = tuple(v for v in pool if passes(v, pop.derive.candidates)) if pop.derive.candidates else pool
    picked = [v for v in narrowed if _chosen(v, pop)]
    return Derivation(pop, tuple(v.key for v in picked), _bars(picked, pop.bar_measure),
                      tuple(v for v in narrowed if not _chosen(v, pop)), narrowed)
