# lawcheck: M008 analysis tool -- one function per statistic, read-then-report
"""Mine Bach's KEY-AREA TRANSITIONS for the woven genres' journey draw (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S30).

    .venv\\Scripts\\python.exe tools\\mine_journey_transitions.py --db <main>\\corpus\\canonical.db

The development route (`imitative.imitative_journey.draw_route`) draws its key areas from the inventions' mined
alphabet and ordered them by dwell rank, so it could follow an area with one Bach never moves to (iii -> v, V -> IV:
Bob's "the key change at bars 19-20 with no pivot"). This counts the transitions Bach takes between consecutive key
areas -- `tKeyArea`, run-collapsed, each area named home-relative by the route's own alphabet
(`planner.key_journey_resolver.ROMAN_OFFSETS`; an area the alphabet cannot name is kept as `?`, so no transition is
counted through it) -- over the woven genres' kin: preferred movements of three or four actuators that are
sinfonias, fugues or trios. Written to `data/mined/woven/journey_transitions.yaml`, read by
`imitative.imitative_journey.woven_transitions`. Deterministic (A005); throws on an empty population (L021).
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from planner.key_journey_resolver import ROMAN_OFFSETS  # noqa: E402

OUT: Path = ROOT / "data" / "mined" / "woven" / "journey_transitions.yaml"
_PCS: int = 12
_PC: dict[str, int] = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "Fb": 4, "E#": 5, "F": 5, "F#": 6,
                       "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11, "Cb": 11}
_POPULATION_SQL: str = """
    SELECT m.ID, m.key FROM tMovement m
    WHERE m.preferred = 1 AND (m.genre IN ('sinfonia', 'fugue') OR lower(m.title) LIKE '%trio%')
      AND (SELECT COUNT(*) FROM tActuator a WHERE a.movement = m.ID) BETWEEN 3 AND 4
    ORDER BY m.ID"""
# The route alphabet inverted: (offset from home, mode) -> its label (the pairs are unique in ROMAN_OFFSETS).
_LABEL: dict[tuple[int, str], str] = {(off, mode): label for label, (off, mode) in ROMAN_OFFSETS.items()}
assert len(_LABEL) == len(ROMAN_OFFSETS), "ROMAN_OFFSETS names one (offset, mode) twice"


def _label(*, offset: int, mode: str) -> str:
    """The route alphabet's label for an area *offset* semitones above home in *mode*; '?' where it has none."""
    return _LABEL.get((offset, mode), "?")


def itinerary(conn: sqlite3.Connection, movement: int, home: int) -> list[str]:
    """The movement's key areas in bar order as route labels, consecutive repeats collapsed."""
    out: list[str] = []
    for key, mode in conn.execute("SELECT key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo", (movement,)):
        pc = _PC.get(key.split()[0])
        token = "?" if pc is None else _label(offset=(pc - home) % _PCS, mode=mode)
        if not out or out[-1] != token:
            out.append(token)
    return out


def mine(conn: sqlite3.Connection) -> tuple[dict[str, dict[str, dict[str, int]]], int]:
    """Per home mode, from-label -> to-label -> count; and the movements read."""
    counts: dict[str, Counter] = {"major": Counter(), "minor": Counter()}
    read: int = 0
    for movement, key in conn.execute(_POPULATION_SQL).fetchall():
        if key is None:   # a movement whose key the corpus does not state has no home to read areas against
            continue
        tonic, _, mode = key.partition(" ")
        home = _PC.get(tonic)
        if home is None or mode not in counts:
            continue
        read += 1
        path = itinerary(conn, movement, home)
        counts[mode].update((a, b) for a, b in zip(path, path[1:]) if "?" not in (a, b))
    out: dict[str, dict[str, dict[str, int]]] = {}
    for mode, pairs in counts.items():
        table: dict[str, dict[str, int]] = {}
        for (a, b), n in sorted(pairs.items()):
            table.setdefault(a, {})[b] = n
        out[mode] = table
    return out, read


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True, help="path to canonical.db (read-only)")
    args = parser.parse_args(argv)
    path = Path(args.db)
    assert path.is_file(), f"--db {args.db!r} is not a file: canonical.db lives in the MAIN checkout's corpus/"
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    table, read = mine(conn)
    assert read, "no movement of the population was read: tMovement / tKeyArea moved"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = [
        "# data/mined/woven/journey_transitions.yaml -- Bach's key-area transitions for the woven genres' journey draw",
        "# (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S30). Regenerable: python tools/mine_journey_transitions.py --db",
        "# <main>/corpus/canonical.db. tKeyArea itineraries, run-collapsed, home-relative route labels",
        "# (planner.key_journey_resolver.ROMAN_OFFSETS); preferred sinfonias, fugues and trios of 3-4 actuators.",
        "schema: journey_transitions/1",
        f"movements: {read}",
        "transitions:"]
    for mode in ("major", "minor"):
        lines.append(f"  {mode}:")
        for a in sorted(table[mode]):
            row = ", ".join(f"{b}: {n}" for b, n in sorted(table[mode][a].items()))
            lines.append(f"    {a}: {{{row}}}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{read} movements -> {OUT}")
    for mode in ("major", "minor"):
        print(mode, {a: dict(sorted(v.items(), key=lambda kv: -kv[1])[:6]) for a, v in table[mode].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
