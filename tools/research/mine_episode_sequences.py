"""mine_episode_sequences -- the VARIETY of J. S. Bach's sequences, episode to episode (nvoice_remaining step 3, 2026-10-03).

Blind Bob on the woven genres: "every episode is the same downhill ladder" (organ trio C 5), "the see-saw episode figure"
(fugue4), "goes round in circles" (trio G 1). The T1d.2k record (m3 output design_t1d2k.md S13): Bach varies the
sequence TYPE per episode -- its root step, unit, length and direction. This measures it.

RULE: per movement, the root of the tHarmony window sounding at each UNIT's start (a bar, or a half bar); the root step
between consecutive units folded to a diatonic step in [-3, 3] (up: +1 a second, +2 a third, +3 a fourth -- a falling
fifth); a SEQUENCE RUN is a maximal run of >= 3 units whose step is constant and non-zero. Per slice and unit: the
runs' steps and lengths, and how often consecutive runs of one movement share the step / the direction.

SLICES (canonical.db, preferred movements): the organ trio sonatas BWV 525-530 (three to five actuators), the trio
sonatas BWV 1039 and the Musical Offering's trio (BWV 1079 movements 995-998), the four-voice WTC fugues (BWV 846-893
on four actuators, titled fugue).

  .venv\\Scripts\\python.exe tools\\research\\mine_episode_sequences.py --db D:\\projects\\serenda\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json

REPO: Path = Path(__file__).resolve().parents[2]
OUT_DIR: Path = REPO / "data" / "mined" / "nvoice" / "episode_sequences"
OUT_FILE: str = "episode_sequences.yaml"
MIN_RUN: int = 3            # a run is stated and repeated (sequence_spans.yaml's floor 3)
# A root interval up, in semitones mod 12, folded to the diatonic step it spells (a tritone reads as a fourth).
SEMITONES_TO_STEP: dict[int, int] = {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: -3, 8: -2, 9: -2, 10: -1, 11: -1}
UNITS: dict[str, int] = {"bar": 1, "half_bar": 2}
SLICES: dict[str, str] = {
    "organ_trios": "w.catalog_number in ('525','526','527','528','529','530') and "
                   "(select count(*) from tActuator a where a.movement = m.ID) between 3 and 5",
    "trio_sonatas": "m.ID in (995, 996, 997, 998, 1035, 1036, 1037, 1038)",
    "wtc4": "cast(w.catalog_number as integer) between 846 and 893 and "
            "(select count(*) from tActuator a where a.movement = m.ID) = 4 and m.title like '%ug%'",
}
RULE: str = ("tHarmony root at each unit's start; consecutive-unit root step folded to a diatonic step in [-3, 3] (+3 = up "
             "a fourth = a falling fifth); a run = >= 3 units of one constant non-zero step")


def unit_roots(conn: sqlite3.Connection, movement: int, unit: float) -> list[int | None]:
    """The root sounding at each unit's start (None where no window has begun)."""
    harmony = conn.execute("select onset, root_pc from tHarmony where movement = ? order by onset", (movement,)).fetchall()
    out: list[int | None] = []
    k, t = 0, 0.0
    while harmony and t <= harmony[-1][0]:
        while k + 1 < len(harmony) and harmony[k + 1][0] <= t + 1e-9:
            k += 1
        out.append(harmony[k][1] if harmony[k][0] <= t + 1e-9 else None)
        t += unit
    return out


def runs(roots: list[int | None]) -> list[tuple[int, int]]:
    """(length in units, step) of every maximal constant non-zero-step run of >= MIN_RUN units, in order."""
    steps = [None if a is None or b is None else SEMITONES_TO_STEP[(b - a) % 12] for a, b in zip(roots, roots[1:])]
    out: list[tuple[int, int]] = []
    i = 0
    while i < len(steps):
        j = i
        while j < len(steps) and steps[j] == steps[i] and steps[i] not in (None, 0):
            j += 1
        if j - i + 1 >= MIN_RUN:
            out.append((j - i + 1, steps[i]))
            i = j
        else:
            i += 1
    return out


def mine(conn: sqlite3.Connection) -> tuple[dict, list[int]]:
    """The tables and the movements read."""
    tables: dict = {}
    read: list[int] = []
    for name, where in SLICES.items():
        movements = conn.execute(f"""select m.ID, m.time_num, m.time_den from tMovement m join tFile f on m.file = f.ID
            join tWork w on w.ID = f.work where m.preferred = 1 and {where} order by m.ID""").fetchall()
        read += [mv for mv, _n, _d in movements]
        tables[name] = {"movements": len(movements)}
        for unit_name, per_bar in UNITS.items():
            steps, lengths, same_step, same_dir, pairs = Counter(), Counter(), 0, 0, 0
            for mv, num, den in movements:
                found = runs(unit_roots(conn, mv, num / den / per_bar))
                steps.update(step for _n, step in found)
                lengths.update(n for n, _step in found)
                for (_a, s), (_b, t) in zip(found, found[1:]):
                    pairs, same_step, same_dir = pairs + 1, same_step + (s == t), same_dir + ((s > 0) == (t > 0))
            tables[name][unit_name] = {
                "runs": sum(steps.values()), "steps": dict(sorted(steps.items())),
                "lengths": dict(sorted(lengths.items())),
                "consecutive": {"pairs": pairs, "same_step": same_step, "same_direction": same_dir}}
    return tables, read


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True)
    args = parser.parse_args(argv)
    conn = sqlite3.connect(args.db)
    tables, read = mine(conn)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = {"rule": RULE, "slices": tables}
    (OUT_DIR / OUT_FILE).write_text(yaml.safe_dump(doc, sort_keys=False, width=120), encoding="utf-8")
    (OUT_DIR / "provenance.json").write_text(json.dumps(
        {"tool": "tools/research/mine_episode_sequences.py", "corpus": to_json(stamp_of(conn, args.db)), "movements": read},
        indent=1), encoding="utf-8")
    sys.stdout.write(f"wrote {OUT_DIR / OUT_FILE}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
