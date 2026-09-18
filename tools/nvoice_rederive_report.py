"""What the re-derivation REPORTS beside each population: the bases, and the second readings.

Per base and per voice count: what the scope offered, how many were live and accepted, and how many
cleared each selection asked of it. Plus, for a population declaring `also_report_under`, the same
population as a DIFFERENT selection would have it -- fig3's members under R1-figural, with the reading
that says why it stays the revision-2 population.

These used to be nine hand-named keys about one base. The numbers are the same; the names are derived.
"""
from __future__ import annotations

import sqlite3
from typing import Mapping, Sequence

import nvoice_selection_load as sl
from nvoice_population import Population
from nvoice_rederive import BasePool, Derivation, Rederivation, _PoolKey, _bars, _derive, _summary
from nvoice_select_lines import base_keys
from nvoice_selection_sets import Base
from nvoice_verdict import passes
from nvoice_settings import POPULATION_DATA, POPULATIONS, _staged_keys


def _selections_asked_of(pops: Sequence[Population], voices: int) -> tuple[str, ...]:
    asked = {p.derive.keep for p in pops if p.voices == voices}
    return tuple(sorted(asked | {p.derive.candidates for p in pops if p.voices == voices and p.derive.candidates}))

def _voice_counts(base: Base, pops: Sequence[Population], cache: Mapping[_PoolKey, BasePool]) -> dict[int, object]:
    """Per voice count this base was read at: how many movements were live, accepted, and cleared each
    selection asked of it. The counts are over CANDIDATES, which is the set a population is chosen from."""
    rows: dict[int, object] = {}
    for voices in sorted({p.voices for p in pops}):
        pool = next(p for (b, n, _), p in cache.items() if b == base.name and n == voices)
        counts = {"live": sum(1 for v in pool.candidates if v.live_voices == voices),
                  "accepted": sum(1 for v in pool.candidates if v.accepted)}
        counts.update({name: sum(1 for v in pool.candidates if passes(v, name))
                       for name in _selections_asked_of(pops, voices)})
        rows[voices] = counts
    return rows

def _staged_note(base: Base, pops: Sequence[Population], cache: Mapping[_PoolKey, BasePool]) -> dict[str, object]:
    """A base whose slice is also STAGED: what the live corpus offers that the staged folder never held.
    Read against every judged verdict, not the candidates, so a movement live at neither count still shows."""
    staged = _staged_keys(base.staged_slice)
    reads = {voices: {v.key: v for (b, n, _), p in cache.items() if b == base.name and n == voices for v in p.judged}
             for voices in sorted({p.voices for p in pops})}
    absent = sorted({k for by_key in reads.values() for k in by_key if k not in staged})
    return {"staged_base_members": len(staged),
            "members_absent_from_staged_base": [
                {f"{voices}_voices": _summary(by_key[k]) for voices, by_key in reads.items() if k in by_key}
                for k in absent]}

def _base_note(conn: sqlite3.Connection, base: Base, pops: Sequence[Population],
               cache: Mapping[_PoolKey, BasePool]) -> dict[str, object]:
    note: dict[str, object] = {"scope_members": len(base_keys(conn, base)),
                               "by_voices": _voice_counts(base, pops, cache)}
    note.update(_staged_note(base, pops, cache) if base.staged_slice else {})
    return note

def _other_selection_note(pop: Population, done: Mapping[str, Derivation]) -> dict[str, object]:
    """A population counted under a DIFFERENT selection from the one that chose it (`also_report_under`):
    the population as that other reading would have it, and which of its own members fall outside."""
    d = done[pop.name]
    other = pop.also_report_under
    passing = [v for v in d.pool if passes(v, other)]
    return {"selection": other, "selected": [v.key.as_triple() for v in passing],
            "bars": _bars(passing, pop.bar_measure),
            "members_not_passing": [_summary(v) for v in d.pool if v.key in d.derived and not passes(v, other)],
            "reading": pop.also_report_reading}

def _family_notes(conn: sqlite3.Connection, family: str, done: Mapping[str, Derivation],
                  cache: Mapping[_PoolKey, BasePool]) -> dict[str, object]:
    pops = [p for p in POPULATIONS if p.family == family]
    bases = sorted({p.derive.base for p in pops if p.derive.base})
    return {"bases": {name: _base_note(conn, POPULATION_DATA.bases[name],
                                       [p for p in pops if p.derive.base == name], cache) for name in bases},
            "populations_under_another_selection": {p.name: _other_selection_note(p, done)
                                                    for p in pops if p.also_report_under}}

def rederive(conn: sqlite3.Connection) -> Rederivation:
    """Re-derive every pinned population from its own recipe, in file order, against the live corpus."""
    cache: dict[_PoolKey, BasePool] = {}
    done: dict[str, Derivation] = {}
    for name, pop in POPULATION_DATA.populations.items():
        done[name] = _derive(conn, pop, done, cache)
    return Rederivation(tuple(done.values()),
                        {family: _family_notes(conn, family, done, cache) for family in sl.FAMILIES})
