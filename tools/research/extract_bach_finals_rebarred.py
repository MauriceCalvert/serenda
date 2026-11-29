"""Extract the compound-metre closes RE-BARRED into their sibling metres (operator ruling (a1), 2026-10-02).

The eighth-note compound metres serve one another: a 12/8 bar is two 6/8 bars, a 6/8 bar two 3/8 bars. So each
3/8, 6/8 and 12/8 movement's close is cut AGAIN as WINDOW_BARS bars of each SIBLING metre
(`bach_finals_window.rebarred_windows`, ending on the barline its native window closes on), and each cut passes every
gate a native passes (`extract_bach_finals.gate`). A cut must then still CLOSE as Bach closes in its target metre
(`bach_finals_rebar_gate`): its bass arrives where that metre's NATIVE closes arrive -- read from the native
vocabulary the pool serves beside it -- after a dominant bass. Each entry carries `rebarred_from`, its movement's own
window metre.

The cuts are written beside the natives, never into them: a native re-mine re-rolls every retrieved close, which the
ruling did not ask for. A draw reads the cuts only where its walk over the natives cannot vary its close
(`cadence.cadence_line_walks.widens`); `cadence_retrieval._library` is that widened vocabulary.

Usage (from a checkout with the corpus DB, e.g. the main checkout path):
    python tools/research/extract_bach_finals_rebarred.py --db <path/to/canonical.db> --out data/cadences/bach_finals_rebarred.json
"""

import argparse
import json
from pathlib import Path
from sqlite3 import Connection, connect

from analysis.io.canonical_grid import movement_grid
from common.constants import CADENCE_BACH_FINALS_PATH

from bach_finals_rebar_gate import closes_as_bach_does, native_arrivals
from bach_finals_window import rebarred_windows
from extract_bach_finals import final_gesture, gate, movement_source, report_drops, source_windows

_RULING: str = ("operator ruling (a1) 2026-10-02: the compound-metre finals pool widened by re-barring (each 3/8, "
                "6/8, 12/8 close cut as two bars of each sibling metre, admitted where it arrives as the target "
                "metre's native closes do, after a dominant bass)")


def movement_rebarred_gestures(conn: Connection, *, movement_id: int, key: str) -> list[dict]:
    """One movement's RE-BARRED cuts, each as `extract_bach_finals.movement_gesture` builds an entry, with its
    `rebarred_from` -- what a reader resolving a re-barred entry back to its live source re-runs."""
    source = movement_source(conn, movement_id=movement_id)
    if source is None or source[1] is None:
        return []
    rows, window = source
    cuts = rebarred_windows(grid=movement_grid(conn, movement_id), native=window)
    gestures = [final_gesture(rows, movement_id=movement_id, key=key, window=cut) for cut in cuts]
    return [{**g, "rebarred_from": [window.num, window.den]} for g in gestures if g is not None]


def extract_rebarred(db: Path, *, natives: Path) -> list[dict]:
    """Every compound final source's re-barred cuts that pass the native gates and close as Bach closes in their
    target metre, in movement order. Every drop is counted and named, the cut's target metre in its name."""
    arrivals = native_arrivals(json.loads(natives.read_text(encoding="ascii"))["finals"])
    conn: Connection = connect(str(db))
    library: list[dict] = []
    illegal: int = 0
    unarrived: list[str] = []
    unbarred: list[str] = []
    offbeat: list[str] = []
    for movement_id, bwv, key, actuators, rows, window in source_windows(conn, unbarred=unbarred):
        for cut in rebarred_windows(grid=movement_grid(conn, movement_id), native=window):
            label: str = f"BWV {bwv} (mvt {movement_id}, as {cut.num}/{cut.den})"
            gesture, bad = gate(rows=rows, movement_id=movement_id, bwv=bwv, key=key, actuators=actuators,
                                window=cut, unarrived=unarrived, label=label)
            illegal += int(bad)
            if gesture is not None and not closes_as_bach_does(gesture, arrivals):
                offbeat.append(label)
            elif gesture is not None:
                library.append({**gesture, "rebarred_from": [window.num, window.den]})
    conn.close()
    report_drops(illegal=illegal, unarrived=unarrived, unbarred=unbarred)
    print(f"dropped {len(offbeat)} re-barred cuts that do not close as Bach closes in their metre (arrival off the "
          f"metre's native positions, or no dominant bass before it): {', '.join(offbeat)}")
    return library


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--natives", type=Path, default=CADENCE_BACH_FINALS_PATH,
                        help="the native vocabulary whose arrival positions a cut must match")
    args = parser.parse_args()
    library: list[dict] = extract_rebarred(db=args.db, natives=args.natives)
    payload = {"source": "canonical.db", "ruling": _RULING, "count": len(library), "finals": library}
    args.out.write_text(json.dumps(payload, indent=1), encoding="ascii")
    print(f"wrote {len(library)} re-barred final gestures to {args.out}")


if __name__ == "__main__":
    main()
