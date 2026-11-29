# lawcheck: M008 measurement tool, one function per statistic
"""M0 of the violin prelude's V2 (`docs/Tier3_Design/violin_prelude.md` S13.4): the PASSAGE TABLES of Bach's
solo preludes, and the seed pools they witness.

    .venv\\Scripts\\python.exe tools\\research\\mine_prelude_passages.py --db D:\\projects\\serenda\\corpus\\canonical.db

Writes data/mined/prelude_passages.yaml (`--out` overrides) and prints each prelude's passages.

POPULATION. BWV 1006/1 and BWV 1007-1012/1, the preferred movement 1 of each, read through the cello figures
miner's own slice and merged surface (`mine_cello_prelude_figures.resolve_slice`, `load_sections`: every actuator
merged, junk excluded, multi-stops kept), cut at its metre segments. A segment whose metre is not the piece's
first (BWV 1011's 3/8 fugue) is measured and marked `family: false`; no pool reads it.

TWO TABLES per prelude.
  * FIGURE PASSAGES. A bar is RUNNING when every onset is one pitch at the section's currency and the bar is full.
    Its FIGURE is the rank of each onset's pitch among the bar's distinct pitches, lowest 0: the reading V1's
    `figures` slots name (`bass` = 0, `top` = the highest rank). A figure passage is a maximal run of at least
    `_MIN_CYCLES` consecutive running bars with ONE figure (S6.2: a descriptor repeating at a constant period for
    three cycles). Its KIND is `pin` when one pitch sounds on at least `_PIN_SHARE` of every bar's onsets
    throughout (the open-string bariolage, S11.4), else `fall` (a held figure over changing harmony, Q2).
  * PEDALS. A pedal is a maximal run of at least `_PEDAL_MIN_BARS` bars whose lowest pitch is one pitch, read by
    its pitch class against the piece's tonic: `I`, `V` or `other`.

ROLES, read off the pedals in bar order (V1's frame, S11.2): the STATEMENT is a tonic pedal starting in the first
`_STATEMENT_WITHIN` bars; the APPROACH is the last dominant pedal, less its last bar (the summit's, S11.5); the
ARRIVAL is a tonic pedal after that dominant pedal. The PIN is a figure passage of kind `pin`. The DEPARTURE has
no pedal-readable definition and is not measured: its door stays V1's.

POOLS. A pool option is a value two PIECES witness (S6.3; two passages of one movement are one witness). Role
lengths pool across the family. Figures pool by metre, because a figure is a bar's: only a 3/4 figure can be a
violin 3/4 option. Every option lists its witnesses; a value one piece shows is reported under `single`.
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.io.corpus_reader import open_ro
from common.constants import NATURAL_PC
from mine_cello_prelude_figures import Section, currency, load_sections, resolve_slice

_REPO: Path = Path(__file__).resolve().parents[2]
_OUT: Path = _REPO / "data" / "mined" / "prelude_passages.yaml"
_NUMBERS: tuple[str, ...] = ("1006", "1007", "1008", "1009", "1010", "1011", "1012")
_KEY_SQL: str = "SELECT key FROM vMovement WHERE ID = ?"

_MIN_CYCLES: int = 3          # S6.2: a passage repeats its descriptor for three cycles
_PIN_SHARE: float = 0.25      # a pin holds at least one position in every beat of four (1006/1 17-28: 3 of 12)
_BEAT_NOTES: int = 4          # a simple-metre beat at 16th currency: the unit V1's figure slots are written in
_PEDAL_MIN_BARS: int = 2      # plan.yaml's pedal floor
_STATEMENT_WITHIN: int = 4    # the statement's pedal starts in the opening bars (V1: after a 1-2 bar head)
_MIN_WITNESSES: int = 2       # S6.3
_SEMITONES: int = 12
_DOMINANT: int = 7
_ACCIDENTAL: dict[str, int] = {"#": 1, "\u266f": 1, "b": -1, "\u266d": -1}


@dataclass(frozen=True)
class Passage:
    """A figure passage: bars `first`-`last` holding one `figure`."""
    first: int
    last: int
    figure: tuple[int, ...]
    kind: str

    @property
    def bars(self) -> int:
        return self.last - self.first + 1


@dataclass(frozen=True)
class Pedal:
    """A pedal span: bars `first`-`last` over one lowest `pitch`, read as `degree`."""
    first: int
    last: int
    pitch: int
    degree: str

    @property
    def bars(self) -> int:
        return self.last - self.first + 1


def tonic_pc(key: str) -> int:
    """The tonic pitch class of a vMovement key such as `G major` or `E\u266d major`."""
    assert key and key[0] in NATURAL_PC, f"movement key {key!r} has no letter tonic"
    name = key.split()[0]
    shift = sum(_ACCIDENTAL[c] for c in name[1:])
    assert len(name) - 1 == sum(1 for c in name[1:] if c in _ACCIDENTAL), f"unreadable tonic in {key!r}"
    return (NATURAL_PC[name[0]] + shift) % _SEMITONES


def bar_events(section: Section) -> dict[int, list]:
    """The section's events grouped by bar."""
    out: dict[int, list] = defaultdict(list)
    for event in section.events:
        out[event.bar].append(event)
    return out


def figure_of(events: list, unit: Fraction, bar_len: Fraction) -> tuple[int, ...] | None:
    """The bar's rank figure, or None when it is not a full running bar of single pitches."""
    if len(events) != bar_len / unit or any(len(e.pitches) != 1 or e.ioi != unit for e in events[:-1]):
        return None
    pitches = [e.pitches[0] for e in events]
    if len(events[-1].pitches) != 1:
        return None
    ranks = {p: i for i, p in enumerate(sorted(set(pitches)))}
    return tuple(ranks[p] for p in pitches)


def pinned(events_by_bar: list[list]) -> bool:
    """True when one pitch holds the same positions in every bar of the run, on at least `_PIN_SHARE` of a
    bar's onsets, while another position changes pitch: a pin against a moving voice (1006/1 17-28, the open
    E5 on the second 16th of every beat against a walker). A run whose every position holds is a repeat."""
    lines = [[e.pitches[0] for e in events] for events in events_by_bar]
    fixed = [i for i in range(len(lines[0])) if len({line[i] for line in lines}) == 1]
    by_pitch: dict[int, int] = defaultdict(int)
    for i in fixed:
        by_pitch[lines[0][i]] += 1
    moving = len(fixed) < len(lines[0])
    return moving and any(n >= _PIN_SHARE * len(lines[0]) for n in by_pitch.values())


def passages(section: Section) -> list[Passage]:
    """The section's figure passages: runs of `_MIN_CYCLES` or more bars with one figure."""
    unit = currency(section.events)
    by_bar = bar_events(section)
    figures = {bar: figure_of(by_bar.get(bar, []), unit, section.bar_len)
               for bar in range(section.bar_lo, section.bar_hi + 1)}
    out: list[Passage] = []
    bar = section.bar_lo
    while bar <= section.bar_hi:
        end = bar
        while figures[bar] is not None and end + 1 <= section.bar_hi and figures[end + 1] == figures[bar]:
            end += 1
        if figures[bar] is not None and end - bar + 1 >= _MIN_CYCLES:
            kind = "pin" if pinned([by_bar[b] for b in range(bar, end + 1)]) else "fall"
            out.append(Passage(first=bar, last=end, figure=figures[bar], kind=kind))
        bar = end + 1
    return out


def pedals(section: Section, tonic: int) -> list[Pedal]:
    """The section's pedals: runs of `_PEDAL_MIN_BARS` or more bars over one lowest pitch."""
    by_bar = bar_events(section)
    lows = {bar: min(p for e in by_bar[bar] for p in e.pitches) for bar in by_bar}
    out: list[Pedal] = []
    bars = sorted(lows)
    i = 0
    while i < len(bars):
        j = i
        while j + 1 < len(bars) and bars[j + 1] == bars[j] + 1 and lows[bars[j + 1]] == lows[bars[i]]:
            j += 1
        if j - i + 1 >= _PEDAL_MIN_BARS:
            step = (lows[bars[i]] - tonic) % _SEMITONES
            degree = "I" if step == 0 else "V" if step == _DOMINANT else "other"
            out.append(Pedal(first=bars[i], last=bars[j], pitch=lows[bars[i]], degree=degree))
        i = j + 1
    return out


def roles(found: list[Pedal], figures: list[Passage]) -> dict[str, int]:
    """The role lengths one prelude witnesses (module docstring), those it has."""
    out: dict[str, int] = {}
    opening = [p for p in found if p.degree == "I" and p.first <= _STATEMENT_WITHIN]
    if opening:
        out["statement"] = opening[0].bars
    dominant = [p for p in found if p.degree == "V"]
    if dominant and dominant[-1].bars > 1:
        out["approach"] = dominant[-1].bars - 1
        after = [p for p in found if p.degree == "I" and p.first > dominant[-1].last]
        if after:
            out["arrival"] = after[0].bars
    pins = [p for p in figures if p.kind == "pin"]
    if pins:
        out["pin"] = max(p.bars for p in pins)
    return out


def pool(values: dict[str, list[object]]) -> dict[str, object]:
    """Options two pieces witness, and the values only one piece shows."""
    pieces: dict[object, set[str]] = defaultdict(set)
    for piece, vals in values.items():
        for value in vals:
            pieces[value].add(piece)
    options = {v: sorted(w) for v, w in pieces.items() if len(w) >= _MIN_WITNESSES}
    single = {v: sorted(w) for v, w in pieces.items() if len(w) < _MIN_WITNESSES}
    return {"options": [{"value": v, "witnesses": [f"BWV {w}/1" for w in options[v]]} for v in sorted(options)],
            "single": [{"value": v, "witness": f"BWV {single[v][0]}/1"} for v in sorted(single)]}


def _figure_text(figure: tuple[int, ...]) -> str:
    return "".join(str(r) for r in figure)


def beat_figures(figure: tuple[int, ...]) -> list[str]:
    """The bar figure cut into beats of `_BEAT_NOTES`, each written `k:abcd` with `k` the bar's distinct pitch
    count, so a beat reads in the bar's chord as V1's slots do (`bass` = 0, `top` = k - 1). Empty unless the bar
    divides into whole beats."""
    if len(figure) % _BEAT_NOTES:
        return []
    k = max(figure) + 1
    return [f"{k}:{_figure_text(figure[i:i + _BEAT_NOTES])}" for i in range(0, len(figure), _BEAT_NOTES)]


def simple_sixteenths(section: Section) -> bool:
    """A simple metre in quarter beats running at 16ths: the beat figure's frame."""
    return section.den == _BEAT_NOTES and currency(section.events) == Fraction(1, 16)


def measure(conn) -> dict[str, object]:
    """Every prelude's tables, and the pools they witness."""
    tables: dict[str, object] = {}
    role_values: dict[str, dict[str, list[object]]] = defaultdict(dict)
    figure_values: dict[str, dict[str, list[object]]] = defaultdict(lambda: defaultdict(list))
    for number, movement in resolve_slice(conn, _NUMBERS).items():
        tonic = tonic_pc(conn.execute(_KEY_SQL, (movement,)).fetchone()[0])
        _grid, sections = load_sections(conn, movement)
        first = (sections[0].num, sections[0].den)
        rows = []
        for section in sections:
            family = (section.num, section.den) == first
            found_figures = passages(section)
            found_pedals = pedals(section, tonic)
            rows.append({
                "bars": [section.bar_lo, section.bar_hi], "metre": f"{section.num}/{section.den}",
                "family": family,
                "figures": [f"{p.first}-{p.last} {p.kind} {_figure_text(p.figure)}" for p in found_figures],
                "pedals": [f"{p.first}-{p.last} {p.degree} {p.pitch}" for p in found_pedals]})
            if not family:
                continue
            for role, length in roles(found_pedals, found_figures).items():
                role_values[role][number] = [length]
            for p in found_figures:
                figure_values[f"{section.num}/{section.den} {p.kind}"][number].append(_figure_text(p.figure))
                beats = beat_figures(p.figure) if simple_sixteenths(section) else []
                figure_values[f"beat {p.kind}"][number].extend(beats)
                if beats and len(set(beats)) == 1:
                    figure_values[f"held beat {p.kind}"][number].append(beats[0])
        tables[f"BWV {number}/1"] = {"movement": movement, "sections": rows}
    return {"tables": tables,
            "pools": {"lengths": {role: pool(v) for role, v in sorted(role_values.items())},
                      "figures": {k: pool(dict(v)) for k, v in sorted(figure_values.items())}}}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Mine the solo preludes' passage tables (violin V2 M0).")
    parser.add_argument("--db", required=True, help="path to canonical.db (opened read-only)")
    parser.add_argument("--out", default=str(_OUT), help="output YAML path")
    args = parser.parse_args(argv)
    conn = open_ro(args.db)
    found = measure(conn)
    doc = {"meta": {"measure": "violin_prelude.md S13.4 M0: passage tables and the pools they witness",
                    "tool": "tools/research/mine_prelude_passages.py", "numbers": list(_NUMBERS),
                    "corpus": to_json(stamp_of(conn, args.db)),
                    "parameters": {"min_cycles": _MIN_CYCLES, "pin_share": _PIN_SHARE,
                                   "pedal_min_bars": _PEDAL_MIN_BARS, "statement_within": _STATEMENT_WITHIN,
                                   "min_witnesses": _MIN_WITNESSES}},
           **found}
    Path(args.out).write_text(
        "# Violin prelude V2 M0 (docs/Tier3_Design/violin_prelude.md S13.4). Generated by\n"
        "# tools/research/mine_prelude_passages.py; do not hand-edit. A figure is a bar's ranks, lowest 0.\n"
        + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    for name, table in found["tables"].items():
        for row in table["sections"]:
            print(name, row["metre"], "figures:", row["figures"])
            print(name, row["metre"], "pedals:", row["pedals"])
    print(yaml.safe_dump(found["pools"], sort_keys=False, width=120))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
