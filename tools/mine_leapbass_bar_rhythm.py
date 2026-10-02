# lawcheck: M008 analysis tool -- a corpus mine: the bar reading of scratch_c3/bass_bars_c3.py transcribed, one flat function per step, plus its YAML writer and report
"""Mine Bach's BASS BARS under a running figure: the units the praeludium's drawn bass draws (design_c3.md S6.1).

    python tools/mine_leapbass_bar_rhythm.py [--db corpus/canonical.db] [--out <path>]
                                             [--floor-exception <metre>=<ruling> ...]

The fixed-division praeludium's bass strikes BWV 850's one leap a beat. design_c3.md S6 designed its replacement,
a hull draw over every Bach keyboard prelude-type movement whose bass runs slower than a running figure; this is the
measurement it draws from. That draw is LIVE since design C (`output/nvoice_parts/bass/design_c.md`: one model per
run, its rhythm restated at the model's own rate), so a re-mine that moves the table moves every drawn praeludium's
bass. No mined artefact held a bass's sub-bar rhythm, so it reads `canonical.db`
(read-only) directly. It is the transcription of `output/nvoice_parts/m1w/scratch_c3/bass_bars_c3.py`, with one
change: a movement counts once (below).

THE POPULATION (`_GROUPS`): FD the fixed-division members of the motion_preludes slice, PRAE the praeludia BWV
921-943, TOCC the toccatas BWV 910-916 (every movement; the bar rule keeps their running sections), WTC the
other WTC preludes, PF the preludes BWV 894-902, SUITE the English-suite and partita openings. BWV 850 is not in
it (it is the contract the draw replaces). A movement is read only with a metre of numerator >= 2 (a
numerator-1 signature is an anacrusis marker) and no metre change; both refusals are COUNTED. **A movement counts
ONCE** (coordinator ruling 2026-10-01): a model is keyed by its movement (BWV number + ordinal, e.g. "899.1"), and
a movement several groups name (899 in FD and PF, 927 and 937 in FD and PRAE) is kept ONCE, under the first of
those groups in sorted group-name order (so `FD:899.1`, `FD:927.1`, `FD:937.1`); its other listings are read and
REFUSED (asserted) if their units differ, since then the reading is not one movement, and counted
(`movements_listed_twice`). The scratch reading the design measured (`bass_bars_c3.py`) counted them twice; the
deduplicated population is `scratch_c3/bass_bars_c3_dedup.json`, which this mine reproduces exactly.

A RUNNING-FIGURE BAR: the movement's lowest actuator (by mean pitch) is the BASS; the FIGURE is the busiest
other actuator in the bar; the bar counts when the figure's modal gap is a 16th or an 8th and the bass strikes
fewer onsets than it. Onsets come from EVERY note: a note whose length is doubtful (`vNoteStrict.Duration`
NULL) keeps its onset, and is never called detached. A bar with a bass onset off the 16th grid is REFUSED and
COUNTED (L021), never silently dropped. Per onset: its 16th slot, `detached` (released before the next bass
onset), and its CONTOUR, the move in semitones from the previous bass onset's lowest pitch (None at the
movement's first). A bar whose length is a whole multiple of a unit metre with the same beat yields units of
that metre (12/8 halves serve 6/8, 4/4 halves serve 2/4).

`--floor-exception` stamps an operator ruling admitting a metre under HULL_MIN_POPULATION (6/8 holds 9 models:
design_c3.md S6.2 Q1 is HIS ruling, never the session's). The table is read back through the planner's own
loader (`planner.leapbass_table`), so a table the draw would refuse fails here.
"""
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.io.corpus_provenance import stamp_of, to_json
from common.figure_currency import CURR_8TH, CURR_16TH, modal_currency
from planner.leapbass_table import load_leapbass_table

_DEFAULT_DB: str = "corpus/canonical.db"
_DEFAULT_OUT: str = "data/mined/_corpus/leapbass_bar_rhythm.yaml"
_SLOT: Fraction = Fraction(1, 16)
_DENOMINATOR_CAP: int = 192          # the corpus's float offsets back to exact fractions
_RUNNING: tuple[str, ...] = (CURR_16TH, CURR_8TH)
_UNIT_METRES: tuple[tuple[int, int], ...] = ((2, 4), (3, 4), (4, 4), (6, 8), (3, 8), (9, 8), (12, 8))
_FD: tuple[str, ...] = ("821", "847", "865", "888", "927", "937", "846", "861", "872", "899")
_GROUPS: dict[str, tuple[str, ...]] = {
    "FD": _FD,
    "PRAE": tuple(str(n) for n in range(921, 944)),
    "TOCC": tuple(str(n) for n in range(910, 917)),
    "WTC": tuple(str(n) for n in range(846, 894) if str(n) not in (*_FD, "850")),
    "PF": tuple(str(n) for n in range(894, 903)),
    "SUITE": tuple(str(n) for n in (*range(806, 812), *range(825, 831))),
}
_EVERY_ORDINAL: frozenset[str] = frozenset({"TOCC"})
_MOVEMENTS: str = "SELECT ID, catalog_number, ordinal, time_num, time_den FROM vMovement WHERE catalog_number = ?"
_NOTES: str = ("SELECT actuator, Offset, Duration, midiNote FROM vNoteStrict WHERE movement = ? "
               "AND junk_reason IS NULL AND Offset IS NOT NULL")
_HEADER: tuple[str, ...] = (
    "# Bach's BASS BARS under a running figure, per model movement and unit metre (design_c3.md S6.1), drawn",
    "# from by planner.leapbass_rhythm (the praeludium's bass hull). `models` keys are <GROUP>:<BWV>.<ordinal>;",
    "# each unit is a list of onsets [16th slot, detached, move in semitones from the previous bass onset].",
    "# `floor_exceptions` holds operator rulings admitting a metre under HULL_MIN_POPULATION (none = none ruled).",
    "# Regenerable: python tools/mine_leapbass_bar_rhythm.py --db <canonical.db>",
)

Note = tuple[Fraction, Fraction | None, int]
Onset = tuple[int, bool, int | None]


@dataclass(frozen=True)
class _Bass:
    """The bass line read per onset: its lowest pitch and its length (None where every length is doubtful)."""

    onsets: list[Fraction]
    low: dict[Fraction, int]
    length: dict[Fraction, Fraction | None]


def _frac(x: float) -> Fraction:
    return Fraction(str(x)).limit_denominator(_DENOMINATOR_CAP)


def beat_of(num: int, den: int) -> Fraction:
    """BACH's notated beat: a dotted beat wherever the numerator groups in threes (6/8, 12/8, and his 6/4 and 12/4,
    two and four dotted halves), else one denominator unit. Not `theory.metre.beat_length`, which reads only /8 and
    /16 as compound (the metres the generator writes, #0476): read that way a 6/4 bar of Bach's would slice into
    2/4 thirds across its 3+3 grouping and serve the 2/4 population."""
    return Fraction(3, den) if num % 3 == 0 and num > 3 else Fraction(1, den)  # lawcheck: L028 a numerator is a count of denominator units: its divisibility, one unit


def movements(conn: sqlite3.Connection, nums: tuple[str, ...], *, every_ordinal: bool,
              refused: set[int]) -> list[tuple[int, str, int, int, int]]:
    """The movements of catalogue *nums* (the first only unless *every_ordinal*) with one readable metre; the
    ids of those refused for their metre are added to *refused*."""
    query = _MOVEMENTS + ("" if every_ordinal else " AND ordinal = 1")
    out = []
    for num in nums:
        for row in conn.execute(query, (num,)):
            changes = conn.execute("SELECT COUNT(*) FROM tMovementMetre WHERE movement = ?", (row[0],)).fetchone()[0]
            if not row[3] or row[3] < 2 or changes:
                refused.add(row[0])
                continue
            out.append(row)
    return out


def read_streams(conn: sqlite3.Connection, movement: int) -> dict[int, list[Note]]:
    """Every note's onset per actuator; its length only where vNoteStrict states one (None = doubtful)."""
    acts: dict[int, list[Note]] = defaultdict(list)
    for actuator, offset, duration, midi in conn.execute(_NOTES, (movement,)):
        acts[actuator].append((_frac(offset), None if duration is None else _frac(duration), midi))
    return {a: sorted(v, key=lambda r: (r[0], r[2])) for a, v in acts.items()}


def _bass_of(notes: list[Note]) -> _Bass:
    low: dict[Fraction, int] = {}
    length: dict[Fraction, Fraction | None] = {}
    for onset, duration, midi in notes:
        if onset not in low or midi < low[onset]:
            low[onset] = midi
        known = [x for x in (length.get(onset), duration) if x is not None]
        length[onset] = max(known) if known else None
    return _Bass(onsets=sorted(low), low=low, length=length)


def _running_bar(others: dict[int, list[Note]], onsets: list[Fraction], lo: Fraction,
                 hi: Fraction) -> list[Fraction] | None:
    """The bass's onsets in [lo, hi) when it is a RUNNING-FIGURE bar, else None."""
    figure = max(others, key=lambda a: sum(1 for o, _d, _m in others[a] if lo <= o < hi))
    fon = sorted({o for o, _d, _m in others[figure] if lo <= o < hi})
    son = [o for o in onsets if lo <= o < hi]
    if len(fon) < 2 or not son or len(son) >= len(fon):
        return None
    return son if modal_currency([y - x for x, y in zip(fon, fon[1:])]) in _RUNNING else None


def _pattern(son: list[Fraction], bass: _Bass, lo: Fraction) -> list[Onset]:
    out: list[Onset] = []
    for onset in son:
        j = bass.onsets.index(onset)
        nxt = bass.onsets[j + 1] if j + 1 < len(bass.onsets) else None
        length = bass.length[onset]
        detached = length is not None and nxt is not None and onset + length < nxt
        move = None if j == 0 else bass.low[onset] - bass.low[bass.onsets[j - 1]]
        out.append((int((onset - lo) / _SLOT), detached, move))
    return out


def _bar_units(pattern: list[Onset], num: int, den: int) -> list[tuple[str, list[Onset]]]:
    """The bar's units of every unit metre with the bar's beat whose length divides the bar's."""
    bar, beat = Fraction(num, den), beat_of(num, den)
    out: list[tuple[str, list[Onset]]] = []
    for un, ud in _UNIT_METRES:
        unit = Fraction(un, ud)
        if beat_of(un, ud) != beat or bar % unit != 0:  # lawcheck: L028 a bar length on its unit's grid, one unit
            continue
        for k in range(int(bar / unit)):
            a0 = int(k * unit / _SLOT)
            out.append((f"{un}/{ud}", [(s - a0, d, m) for s, d, m in pattern if a0 <= s < a0 + int(unit / _SLOT)]))
    return out


def units_of(acts: dict[int, list[Note]], num: int, den: int, census: Counter) -> dict[str, list[list[Onset]]]:
    """One movement's units per unit metre (empty when it has no running-figure bar), *census* counted."""
    if len(acts) < 2:
        census["movements_one_actuator"] += 1
        return {}
    bass_a = min(acts, key=lambda a: sum(m for _o, _d, m in acts[a]) / len(acts[a]))
    bass = _bass_of(acts[bass_a])
    others = {a: v for a, v in acts.items() if a != bass_a}
    bar = Fraction(num, den)
    units: dict[str, list[list[Onset]]] = {}
    for b in range(int(max(o for v in acts.values() for o, _d, _m in v) // bar) + 1):
        lo = b * bar
        son = _running_bar(others, bass.onsets, lo, lo + bar)
        if son is None:
            continue
        if any(((o - lo) / _SLOT).denominator != 1 for o in son):
            census["bars_refused_off_grid"] += 1
            continue
        census["bars_kept"] += 1
        census["onsets_doubtful_length"] += sum(1 for o in son if bass.length[o] is None)
        for key, unit in _bar_units(_pattern(son, bass, lo), num, den):
            units.setdefault(key, []).append(unit)
    return units


def admit(*, models: dict[str, dict], kept: dict[str, str], group: str, movement: str, metre: list[int],
          units: dict[str, list[list[Onset]]]) -> bool:
    """Admit *movement* ("<BWV>.<ordinal>") read under *group* ONCE: the first listing (groups in sorted name order)
    keeps it as `<group>:<movement>`; a later listing is refused unless its units equal the kept ones (else the
    reading is not one movement). True when the movement was new."""
    if movement in kept:
        first = models.get(kept[movement], {"units": {}})["units"]
        assert first == units, (
            f"movement {movement} reads differently under {kept[movement]} and {group}: one movement must read as "
            f"one model -- fix the groups or the reading")
        return False
    kept[movement] = f"{group}:{movement}"
    if units:
        models[kept[movement]] = {"group": group, "metre": metre, "units": units}
    return True


def mine(conn: sqlite3.Connection) -> tuple[dict[str, dict], Counter]:
    """Every movement's model ONCE, keyed <GROUP>:<BWV>.<ordinal> under its first group by name, and the census
    (counted once per movement)."""
    census: Counter = Counter()
    models: dict[str, dict] = {}
    kept: dict[str, str] = {}
    refused: set[int] = set()
    for group in sorted(_GROUPS):
        for mid, num, ordinal, tn, td in movements(conn, _GROUPS[group], every_ordinal=group in _EVERY_ORDINAL,
                                                   refused=refused):
            movement = f"{num}.{ordinal}"
            again = movement in kept
            units = units_of(read_streams(conn, mid), tn, td, Counter() if again else census)
            census["movements_listed_twice"] += again
            admit(models=models, kept=kept, group=group, movement=movement, metre=[tn, td], units=units)
    census["movements_refused_metre"] = len(refused)
    return models, census


def emit(*, models: dict[str, dict], census: Counter, stamp_json: str, floor_exceptions: dict[str, str]) -> str:
    """The artefact's YAML text (JSON flow for every value, which is YAML)."""
    lines = [*_HEADER, "meta:", f"  corpus: {stamp_json}", f"  groups: {json.dumps(_GROUPS)}",
             f"  census: {json.dumps(dict(sorted(census.items())))}",
             f"floor_exceptions: {json.dumps(floor_exceptions)}", "models:"]
    for name in sorted(models):
        model = models[name]
        lines += [f"  {json.dumps(name)}:", f"    group: {model['group']}",
                  f"    metre: {json.dumps(model['metre'])}", "    units:"]
        for key in sorted(model["units"]):
            lines.append(f"      {json.dumps(key)}:")
            lines += [f"        - {json.dumps(unit)}" for unit in model["units"][key]]
    return "\n".join(lines) + "\n"


def floor_exceptions_of(argv: list[str]) -> dict[str, str]:
    """Every `--floor-exception <metre>=<ruling>` of *argv*."""
    out: dict[str, str] = {}
    for i, arg in enumerate(argv):
        if arg != "--floor-exception":
            continue
        assert i + 1 < len(argv), "--floor-exception needs <metre>=<ruling>, e.g. 6/8=operator-ruling-2026-10-02-..."
        metre, _sep, ruling = argv[i + 1].partition("=")
        assert metre and ruling and metre not in out, f"--floor-exception {argv[i + 1]!r}: one <metre>=<ruling> per metre"
        out[metre] = ruling
    return out


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else _DEFAULT_OUT)
    assert db.is_file(), (
        f"corpus DB not found: {db}. The canonical corpus is gitignored and lives in the main checkout only "
        f"(CLAUDE.md); pass --db D:\\projects\\serenda\\corpus\\canonical.db")
    conn = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    models, census = mine(conn)
    stamp_json = json.dumps(to_json(stamp_of(conn, db.name)))
    conn.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(emit(models=models, census=census, stamp_json=stamp_json,
                        floor_exceptions=floor_exceptions_of(argv)), encoding="utf-8")
    table = load_leapbass_table(path=out)
    print(f"{out}: {len(models)} models; census {dict(sorted(census.items()))}")
    for metre in ("2/4", "3/4", "4/4", "6/8"):
        pop = [units[metre] for _name, units in table.models if units.get(metre)]
        print(f"  {metre}: {len(pop)} models / {sum(len(u) for u in pop)} units")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
