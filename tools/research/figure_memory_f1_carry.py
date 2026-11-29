"""figure_memory_f1_carry -- F1, carry per carry regime (docs/Tier3_Design/figure_memory.md sec 2.1 F1).

Harvested from output/nvoice_parts/m1/understand/corpus_carry_probe.py: statistics 1-9 of understand/corpus.md
sec 2.3, read per bar (the probe's unit) AND per tHarmony chord window (an added table; the bar unit is the one
that reproduces the pilot), the running actuator pinned per movement; and statistic 12 (strand motion by root
motion) on the pattern carry regime. Siblings: `figure_memory_f1_units` (units, runner, tally), `_pairs` and
`_texture` (statistics 1-9), `_row` (the probe's printed form and the comparison), `_roots` (statistic 12).

The populations, by the registration's roles: `reproduce` (m1_pilot) must reproduce the probe's 11 printed rows
exactly -- one STOP check per movement, so a mismatch or an unread member stops the run; `read` (m1_carry, CARRY)
is a reading with no prior, reported separately. Each population stages its members' rows (both units), its
regime classes, its tallies pooled per regime, and statistic 12 over its pattern members.

The CARRY REGIME, fixed before reading (`regime_rule`): a movement is pattern iff its shape is carried (literal or
shape_same, statistic 5, bar unit) in at least `pattern_at_least` of its bar pairs; a share within
`unclassified_margin` of that threshold is unclassified; compared in exact decimals. `movement_regime` is the
entry F6 imports, with `registered_rule` (F6's own registration block does not hold F1's rule).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping, Sequence

import figure_memory_registration as fr
from figure_memory_corpus import FmMovement, PopulationRead
from figure_memory_f1_roots import root_table, root_tally
from figure_memory_f1_row import mismatches, row_of
from figure_memory_f1_texture import tally
from figure_memory_f1_units import UNIT_BAR, UNIT_WINDOW, Tally, bar_units, merged, runner_of, window_units
from figure_memory_item import Corpus, ItemCheck, ItemResult
from nvoice_movement_key import key_from_triple

ITEM = "f1_carry"
PATTERN, RUNNING, UNCLASSIFIED = "pattern", "running", "unclassified"
REGIMES = (PATTERN, RUNNING, UNCLASSIFIED)
UNITS = (UNIT_BAR, UNIT_WINDOW)
_WINDOW_NAMES = {"bars": "windows", "off_bar_notes_dropped": "notes_outside_windows"}
_PROBE = "output/nvoice_parts/m1/understand/corpus_carry_probe.py"
_DESIGN = "docs/Tier3_Design/figure_memory.md"
DEFINITIONS: dict[str, str] = {
    "units: the bar; the tHarmony window; a unit's one covering chord":
        f"{_DESIGN}:184; tools/research/figure_memory_f1_units.py",
    "running actuator, pinned (most distinct onsets; a tie to the first to sound)": f"{_PROBE}:86-89; {_DESIGN}:194",
    "runner line": f"{_PROBE}:92-98",
    "chord change": f"{_PROBE}:154",
    "rank strands, bass strand, upper strands voice-led": f"{_PROBE}:123-138",
    "nearest strands": f"{_PROBE}:125-126",
    "common pcs kept at pitch": f"{_PROBE}:140-143",
    "pattern and shape carried (literal, shape_same, transposed, different)": f"{_PROBE}:106-117, 166-176",
    "running line: barline, opening, travel, opening move <= 2": f"{_PROBE}:177-182, 261",
    "opening over the bass": f"{_PROBE}:183-191",
    "centre move": f"{_PROBE}:211-217",
    "literal repeats, per actuator, runner and merged": f"{_PROBE}:192-210",
    "control (u, u+4)": f"{_PROBE}:145-150",
    "carry regime: pattern, running, unclassified": f"{_DESIGN}:197-198",
    "statistic 12: strand motion by root motion": f"{_DESIGN}:194-195; output/nvoice_parts/m1/understand/corpus.md:275",
}
_READING = (
    "Statistics 1-9 (understand/corpus.md sec 2.3) per bar, the probe's unit and the pilot's reproduction, and per "
    "tHarmony chord window, an added table: in a window row `windows` counts the sounding windows, "
    "`notes_outside_windows` the notes tHarmony labels no window for, and a statistic's 'bar' reads 'window'. "
    "Statistic 12 over the pattern members' adjacent pairs, a bar rooted only where one window covers it whole.")


@dataclass(frozen=True)
class Reading:
    movement: FmMovement
    runner: int
    tallies: Mapping[str, Tally]    # unit -> statistics 1-9
    roots: Mapping[str, Tally]      # unit -> statistic 12
    regime: str                     # the movement's carry regime, read on the bar unit


def carried(t: Tally) -> dict[str, object]:
    kept, pairs = t.counts["pattern:literal"] + t.counts["pattern:shape_same"], t.counts["pairs"]
    return {"carried": kept, "pairs": pairs, "share": round(kept / pairs, 3) if pairs else None}


def regime_of(t: Tally, rule: Mapping[str, object], label: str) -> str:
    """A movement's carry regime from its BAR tally under the registered rule (module docstring)."""
    got = carried(t)
    assert got["pairs"], (f"{label}: no two adjacent sounding bars, so no carry regime; a one-bar movement does not "
                          f"belong in a figuration population -- take it out of data/selection/populations.yaml")
    share = Fraction(got["carried"], got["pairs"])
    at, margin = Fraction(str(rule["pattern_at_least"])), Fraction(str(rule["unclassified_margin"]))
    if abs(share - at) <= margin:
        return UNCLASSIFIED
    return PATTERN if share >= at else RUNNING


def movement_regime(m: FmMovement, rule: Mapping[str, object]) -> str:
    """F6's entry: the movement's carry regime under F1's rule, read on the bar unit (statistic 5 decides)."""
    return regime_of(tally(bar_units(m, (), runner_of(m))), rule, m.key.label)


def registered_rule() -> Mapping[str, object]:
    """F1's regime rule as the committed registration states it (read whole and checked, figure_memory_registration)."""
    return fr.read().items[ITEM]["regime_rule"]


def read(corpus: Corpus, m: FmMovement, rule: Mapping[str, object]) -> Reading:
    windows, runner = corpus.harmony(m), runner_of(m)
    assert windows, (f"{m.key.label}: tHarmony labels no window, so F1's window unit cannot read it; rebuild the "
                     f"interpret layer (tools\\corpus\\build_canonical.cmd)")
    units = (bar_units(m, windows, runner), window_units(m, windows, runner))
    tallies = {u.unit: tally(u) for u in units}
    return Reading(m, runner, tallies, {u.unit: root_tally(u, windows) for u in units},
                   regime_of(tallies[UNIT_BAR], rule, m.key.label))


def row(population: str, r: Reading, unit: str) -> dict[str, object]:
    """One movement in one unit: the probe's row (`figure_memory_f1_row.row_of`) plus the carry reading."""
    m, t = r.movement, r.tallies[unit]
    body = {"population": population, "unit": unit, "movement": m.key.as_triple(),
            "metre": f"{m.metre[0]}/{m.metre[1]}",
            "actuators": len(m.actuators), "runner": r.runner, "off_bar_notes_dropped": t.counts["outside"],
            **row_of(t), "shape_carried": carried(t), "regime": r.regime}
    return body if unit == UNIT_BAR else {_WINDOW_NAMES.get(k, k): v for k, v in body.items()}


def reproduced(prior: Mapping[str, object], readings: Sequence[Reading]) -> tuple[ItemCheck, ...]:
    """One STOP check per prior row: the bar row equals every statistic the probe printed, or the run stops."""
    by_key, population, checks = {r.movement.key: r for r in readings}, str(prior["population"]), []
    for want in prior["rows"]:
        key = key_from_triple(want["movement"], source=f"{ITEM}.prior.rows")
        got = by_key.get(key)
        wrong = (mismatches(row(population, got, UNIT_BAR), want) if got is not None
                 else [f"not read: {population} refused or lacks it (the summary's counts name why)"])
        checks.append(ItemCheck(f"F1 reproduces the pilot probe on {population}: {key.label}", not wrong,
                                "; ".join(wrong) or f"every printed statistic equal ({prior['source']})", True))
    return tuple(checks)


def _pool(rs: Sequence[Reading], unit: str) -> dict[str, object]:
    t = merged(r.tallies[unit] for r in rs)
    return {"movements": [r.movement.key.as_triple() for r in rs], **row_of(t), "shape_carried": carried(t)}


def _population(role: str, pop: PopulationRead, rs: Sequence[Reading]) -> dict[str, object]:
    classed = {g: [r for r in rs if r.regime == g] for g in REGIMES}
    pattern = classed[PATTERN]
    return {"role": role, **pop.counts(),
            "regimes": {g: [r.movement.key.as_triple() for r in c] for g, c in classed.items()},
            "pooled_by_regime": {u: {g: _pool(c, u) for g, c in classed.items() if c} for u in UNITS},
            "root_motion_on_pattern": {u: {"movements": len(pattern), **root_table(merged(r.roots[u] for r in pattern))}
                                       for u in UNITS}}


def measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult:
    rule, roles = registration["regime_rule"], registration["populations"]
    readings = {role: [read(corpus, m, rule) for m in corpus.population(name).movements]
                for role, name in roles.items()}
    summary = {"reading": _READING, "regime_rule": {k: rule[k] for k in ("pattern_at_least", "unclassified_margin")},
               "populations": {roles[role]: _population(role, corpus.population(roles[role]), rs)
                               for role, rs in readings.items()}}
    rows = [row(roles[role], r, unit) for role, rs in readings.items() for r in rs for unit in UNITS]
    return ItemResult(ITEM, {"summary": summary, "rows": rows},
                      reproduced(registration["prior"], readings["reproduce"]))
