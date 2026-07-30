"""Feature extraction over a work-set (analysis_harness.md move B).

The generic successor to the Telemann pass's extract_features.py: the DB layer is
now corpus_reader (quantised Offset/Duration ordered by the rawOffset tuple), the
slice selection is selection.select_movements, and the voice split is slice-declared
(S10.3). Emits one Feat per piece + an optional JSON dump.

    PYTHONPATH=src python -m analysis.features.features --workset X [--limit 0] [--json out.json]

`src` must be on the path: since the import-root collapse the harness lives under
src/ and only pytest.ini's `pythonpath` puts it there, so a bare `python -m` fails.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from collections import Counter
from dataclasses import asdict

from analysis.io.corpus_reader import Row, dur_name, open_ro, voices
from analysis.io.reader import load_any
from analysis.features.feature_calc import (axis_recurrence, bass_step_profile, homorhythm,
                                   imitation_lag, max_pedal_run)
from analysis.features.feature_types import Feat
from analysis.io.selection import (DEFAULT_DB, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)


def _num(value: str | None) -> int:
    """Parse a header value as int, defaulting to 0 (vPiece may hold '' / 'missing')."""
    text = str(value or "").strip()
    return int(text) if text.lstrip("-").isdigit() else 0


def _rh_lh(vs: dict[str, list[Row]]) -> tuple[list[Row], list[Row]]:
    """Keyboard 2-hand split: the two busiest voices, RH/LH by mean pitch."""
    ranked = sorted(vs.values(), key=len, reverse=True)
    if len(ranked) < 2:
        return ranked[0], []
    top, second = ranked[0], ranked[1]
    mean = lambda v: sum(r.midi for r in v) / len(v)
    return (top, second) if mean(top) >= mean(second) else (second, top)


# Declarative voice-role table (A001): work-set-declared, no silent fallback (S10.3).
_HAND_SPLITTERS = {"keyboard_2hand": _rh_lh}


def _split(vs: dict[str, list[Row]], roles: str) -> tuple[list[Row], list[Row]]:
    fn = _HAND_SPLITTERS.get(roles)
    assert fn, f"voice_roles {roles!r} has no splitter; built: {sorted(_HAND_SPLITTERS)}"
    return fn(vs)


def features(conn: sqlite3.Connection, num: int, pid: int, *, limit: int = 128,
            roles: str = "keyboard_2hand") -> Feat:
    piece = load_any(conn, pid, limit=limit if limit and limit > 0 else None)
    rows, header = piece.rows, piece.header
    vs = voices(rows)
    rh, lh = _split(vs, roles)
    total = len(rows)
    durs = Counter(dur_name(r.duration) for r in rows)
    fastest = min((r.duration for r in rows), default=0.0625)
    head = rh[:6]
    axis_pitch, axis_share = axis_recurrence(rh)
    return Feat(
        num=num, piece_id=pid,
        key=header.get("inferpitch", "?"), mode=header.get("infermode", "?"),
        metre=f'{header.get("timenum", "?")}/{header.get("timeden", "?")}',
        tempo=_num(header.get("tempo")), polyphony=_num(header.get("polyphony")),
        tracks=_num(header.get("tracks")), total_notes=total,
        bars_covered=max((r.bar for r in rows), default=0), voices=len(vs),
        rh_onsets=len(rh), lh_onsets=len(lh),
        dur_profile={k: round(v / total, 3) for k, v in durs.most_common()},
        fastest_currency=dur_name(fastest),
        running_share=round(sum(1 for r in rows if abs(r.duration - fastest) < 1e-4) / total, 3),
        homorhythm=homorhythm(vs), imitation_lag=imitation_lag(vs),
        rh_axis_pitch=axis_pitch, rh_axis_share=round(axis_share, 3),
        rh_max_pedal_run=max_pedal_run(rh), lh_max_pedal_run=max_pedal_run(lh),
        rh_range=(max(r.midi for r in rh) - min(r.midi for r in rh)) if rh else 0,
        lh_range=(max(r.midi for r in lh) - min(r.midi for r in lh)) if lh else 0,
        head_pitches=" ".join(r.pitch for r in head),
        head_intervals=" ".join(str(head[i + 1].midi - head[i].midi) for i in range(len(head) - 1)),
        **{f"lh_{k}": v for k, v in bass_step_profile(lh).items()},
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Feature table for a corpus slice.")
    ap.add_argument("--name", default="all", help="label for the slice")
    ap.add_argument("--db", default=DEFAULT_DB, help="corpus DB filename")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--limit", type=int, default=128, help="opening window in notes; 0 = whole piece")
    ap.add_argument("--json", default=None)
    add_slice_args(ap)
    args = ap.parse_args()
    sl = slice_from_ns(args, name=args.name)
    conn = open_ro(os.path.join(args.corpus, args.db))
    chosen = select_movements(conn, sl)
    feats = [features(conn, i, pid, limit=args.limit, roles=sl.voice_roles)
             for i, pid in sorted(chosen.items())]
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump([asdict(f) for f in feats], handle, indent=2)
    print(f"{len(feats)} pieces from slice {sl.name}"
          + (f" -> {args.json}" if args.json else ""), file=sys.stdout)


if __name__ == "__main__":
    main()
