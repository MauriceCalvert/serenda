"""Data-driven feature extraction over the Telemann keyboard-fantaisie openings.

The input is the corpus DB **gestures/corpus/telemann.db**, read DIRECTLY (operator
ruling 2026-07-10: the input for this analysis IS telemann.db, the source the task
named; the `.note` samples are only a serialisation of it, so reading the DB is the
honest ground truth). NOTE: telemann.db now holds the FULL pieces (161-293 bars each;
it was a 128-note opening extract until the corpus was rebuilt 2026-07-10). This tool
windows to the OPENING by default (`--limit 128`) because the grammar in
telemann_fantaisie_grammar.md is an opening/head-grammar analysis and this reproduces
its feature table; pass `--limit 0` to read the whole piece (form/development).

It dedups the 51 TWV 33 rows to the 25 distinct fantaisies (Nos 1-13, 25-36 -- the two
naming schemes "36 Fantaisies ... No.X" and "twvXXXX" are two MIDI encodings of the
same works; several "No.X" encodings are single-track, so we prefer the encoding with
the most voices), and emits one feature row per fantaisie plus a JSON dump. Features
are the falsifiable, reproducible basis for telemann_fantaisie_grammar.md -- every
claim there must trace to a number here.

    python extract_features.py --db <path>/gestures/corpus/telemann.db [--json out.json]

Schema used: tPiece(ID, file), tTrack(ID, piece), tNote(track, midiNote, Offset,
Duration, bar, beat), tMeta(piece, type, value: timenum/timeden/tempo/inferpitch/...).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from typing import Optional

_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def _pitch_name(midi: int) -> str:
    return f"{_NAMES[midi % 12]}{midi // 12 - 1}"


@dataclass  # L022-exempt: analysis row (built once, list-sorted, never field-mutated)
class Row:
    offset: float
    midi: int
    duration: float
    track: str
    bar: int
    beat: float
    pitch: str


# --- DB reading (telemann.db, the sanctioned input for this analysis) --------

def _meta(conn: sqlite3.Connection, pid: int) -> dict[str, str]:
    return {t: v for t, v in conn.execute(
        "SELECT type, value FROM tMeta WHERE piece=?", (pid,))}


def _tracks(conn: sqlite3.Connection, pid: int) -> int:
    return conn.execute(
        "SELECT COUNT(*) FROM tTrack WHERE piece=?", (pid,)).fetchone()[0]


def load_piece(
    conn: sqlite3.Connection, pid: int, limit: int = 128,
) -> tuple[dict[str, str], list[Row]]:
    """The piece's header (from tMeta + track count) and its note rows (from tNote
    joined through tTrack), offsets shifted so the opening starts at 0 (matching
    build_samples' .note serialisation). `limit` caps to the opening window (128 =
    the grammar's head-analysis depth); limit <= 0 reads the whole piece."""
    raw = conn.execute(
        "SELECT midiNote, Offset, Duration, track, bar, beat FROM tNote "
        "WHERE track IN (SELECT ID FROM tTrack WHERE piece=?) "
        "ORDER BY Offset, midiNote DESC", (pid,)).fetchall()
    if limit > 0:
        raw = raw[:limit]
    shift = min((r[1] for r in raw), default=0.0)
    rows = [Row(offset=r[1] - shift, midi=r[0], duration=r[2], track=str(r[3]),
                bar=r[4], beat=r[5], pitch=_pitch_name(r[0])) for r in raw]
    m = _meta(conn, pid)
    header = {
        "timenum": m.get("timenum", "?"), "timeden": m.get("timeden", "?"),
        "tempo": m.get("tempo", "0"), "inferpitch": m.get("inferpitch", "?"),
        "infermode": m.get("infermode", "?"), "polyphony": m.get("polyphony", "0"),
        "tracks": str(_tracks(conn, pid)),
    }
    return header, rows


# --- canonical working set: one encoding per fantaisie number ----------------

def fantaisie_number(file: str) -> Optional[int]:
    """The TWV 33 index from a tPiece.file, or None if not a TWV 33 keyboard
    fantaisie."""
    m = re.search(r"No\.(\d+) in", file)
    if m:
        return int(m.group(1))
    m = re.search(r"twv33(\d\d)", file)
    if m:
        return int(m.group(1))
    return None


def canonical_set(conn: sqlite3.Connection) -> dict[int, int]:
    """{fantaisie_number: chosen tPiece.ID}. Prefer the encoding with the most
    tracks (recovers hand separation); tie -> the "No.X" named encoding."""
    by_num: dict[int, list[tuple[int, int, int]]] = {}
    for pid, file in conn.execute("SELECT ID, file FROM tPiece"):
        num = fantaisie_number(file)
        if num is None:
            continue
        named = 1 if "Fantaisies" in file else 0
        by_num.setdefault(num, []).append((_tracks(conn, pid), named, pid))
    return {num: max(cands)[2] for num, cands in by_num.items()}


# --- per-voice / per-piece feature computation -------------------------------

_DUR_NAMES = {
    1.0: "whole", 0.5: "half", 0.25: "quarter", 0.125: "8th",
    0.0625: "16th", 0.03125: "32nd", 0.375: "d-quarter", 0.1875: "d-8th",
    0.75: "d-half", 0.09375: "dd-8th",
}


def _dur_name(d: float) -> str:
    best = min(_DUR_NAMES, key=lambda k: abs(k - d))
    return _DUR_NAMES[best] if abs(best - d) < 1e-4 else f"{d:.4f}"


def _voice_of(rows: list[Row]) -> dict[str, list[Row]]:
    voices: dict[str, list[Row]] = {}
    for r in rows:
        voices.setdefault(r.track, []).append(r)
    for v in voices.values():
        v.sort(key=lambda r: (r.offset, -r.midi))
    return voices


def _max_pedal_run(voice: list[Row]) -> int:
    """Longest run of the SAME pitch at successive onsets in one voice -- the
    Telemann pedal/axis hallmark (samples/README gotcha 3)."""
    best = run = 1
    for a, b in zip(voice, voice[1:]):
        run = run + 1 if b.midi == a.midi else 1
        best = max(best, run)
    return best


def _axis_recurrence(voice: list[Row]) -> tuple[str, float]:
    """The most-recurring pitch in a voice and its share of the voice's onsets --
    catches a repeated inner axis-tone even when interleaved (bariolage)."""
    if not voice:
        return ("", 0.0)
    c = Counter(r.pitch for r in voice)
    pitch, n = c.most_common(1)[0]
    return (pitch, n / len(voice))


def _imitation_lag(voices: dict[str, list[Row]]) -> Optional[float]:
    """If a later voice restates the first voice's opening interval string at a
    fixed onset lag, return the lag in whole notes (imitative entry); else None."""
    if len(voices) < 2:
        return None
    ranked = sorted(voices.values(), key=len, reverse=True)[:2]
    lead, follow = sorted(ranked, key=lambda v: v[0].offset)

    def ivals(v: list[Row], k: int) -> list[int]:
        ms = [r.midi for r in v[:k + 1]]
        return [b - a for a, b in zip(ms, ms[1:])]

    lead_iv = ivals(lead, 5)
    if len(lead_iv) < 4:
        return None
    fm = [r.midi for r in follow]
    fiv = [b - a for a, b in zip(fm, fm[1:])]
    for start in range(0, max(1, len(fiv) - len(lead_iv) + 1)):
        if fiv[start:start + len(lead_iv)] == lead_iv:
            lag = follow[start].offset - lead[0].offset
            if lag > 0:
                return round(lag, 4)
    return None


def _homorhythm(voices: dict[str, list[Row]]) -> float:
    """Fraction of the busier voice's onsets that coincide (within a 16th) with an
    onset in another voice -- high => chordal/homophonic, low => independent."""
    if len(voices) < 2:
        return 0.0
    ranked = sorted(voices.values(), key=len, reverse=True)
    busy = ranked[0]
    others = {round(r.offset, 4) for v in ranked[1:] for r in v}
    hits = sum(1 for r in busy if round(r.offset, 4) in others)
    return round(hits / len(busy), 3) if busy else 0.0


def _bass_step_profile(voice: list[Row]) -> dict[str, float]:
    """Bass motion: share of steps (<=2 semitones), leaps, and static repeats."""
    if len(voice) < 2:
        return {"step": 0.0, "leap": 0.0, "static": 0.0}
    moves = [abs(b.midi - a.midi) for a, b in zip(voice, voice[1:])]
    n = len(moves)
    return {
        "step": round(sum(1 for m in moves if 1 <= m <= 2) / n, 3),
        "leap": round(sum(1 for m in moves if m >= 3) / n, 3),
        "static": round(sum(1 for m in moves if m == 0) / n, 3),
    }


@dataclass  # L022-exempt: analysis feature record (built once, emitted, not mutated)
class Feat:
    num: int
    piece_id: int
    key: str
    mode: str
    metre: str
    tempo: int
    polyphony: int
    tracks: int
    total_notes: int
    bars_covered: int
    voices: int
    rh_onsets: int
    lh_onsets: int
    dur_profile: dict[str, float] = field(default_factory=dict)
    fastest_currency: str = ""
    running_share: float = 0.0
    homorhythm: float = 0.0
    imitation_lag: Optional[float] = None
    rh_axis_pitch: str = ""
    rh_axis_share: float = 0.0
    rh_max_pedal_run: int = 0
    lh_max_pedal_run: int = 0
    lh_step: float = 0.0
    lh_leap: float = 0.0
    lh_static: float = 0.0
    rh_range: int = 0
    lh_range: int = 0
    head_pitches: str = ""
    head_intervals: str = ""


def features(conn: sqlite3.Connection, num: int, pid: int, limit: int = 128) -> Feat:
    header, rows = load_piece(conn, pid, limit=limit)
    voices = _voice_of(rows)
    ranked = sorted(voices.values(), key=len, reverse=True)
    if len(ranked) >= 2:
        a, b = ranked[0], ranked[1]
        mean = lambda v: sum(r.midi for r in v) / len(v)
        rh, lh = (a, b) if mean(a) >= mean(b) else (b, a)
    else:
        rh, lh = ranked[0], []
    durs = Counter(_dur_name(r.duration) for r in rows)
    total = len(rows)
    dur_profile = {k: round(v / total, 3) for k, v in durs.most_common()}
    fastest = min((r.duration for r in rows), default=0.0625)
    running_share = round(sum(1 for r in rows if abs(r.duration - fastest) < 1e-4) / total, 3)
    rh_axis, rh_axis_share = _axis_recurrence(rh)
    head = rh[:6]
    hp = [r.pitch for r in head]
    hi = [head[i + 1].midi - head[i].midi for i in range(len(head) - 1)]
    return Feat(
        num=num, piece_id=pid,
        key=header.get("inferpitch", "?"), mode=header.get("infermode", "?"),
        metre=f'{header.get("timenum","?")}/{header.get("timeden","?")}',
        tempo=int(header.get("tempo", "0") or 0),
        polyphony=int(header.get("polyphony", "0") or 0),
        tracks=int(header.get("tracks", "0") or 0),
        total_notes=total, bars_covered=max((r.bar for r in rows), default=0),
        voices=len(voices), rh_onsets=len(rh), lh_onsets=len(lh),
        dur_profile=dur_profile, fastest_currency=_dur_name(fastest),
        running_share=running_share, homorhythm=_homorhythm(voices),
        imitation_lag=_imitation_lag(voices),
        rh_axis_pitch=rh_axis, rh_axis_share=round(rh_axis_share, 3),
        rh_max_pedal_run=_max_pedal_run(rh), lh_max_pedal_run=_max_pedal_run(lh),
        **{f"lh_{k}": v for k, v in _bass_step_profile(lh).items()},
        rh_range=(max(r.midi for r in rh) - min(r.midi for r in rh)) if rh else 0,
        lh_range=(max(r.midi for r in lh) - min(r.midi for r in lh)) if lh else 0,
        head_pitches=" ".join(hp), head_intervals=" ".join(map(str, hi)),
    )


def _default_db() -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.normpath(os.path.join(here, "..", "..", ".."))
    return os.path.join(root, "gestures", "corpus", "telemann.db")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=_default_db(),
                    help="path to gestures/corpus/telemann.db (the analysis input)")
    ap.add_argument("--limit", type=int, default=128,
                    help="opening window in notes (128 = the grammar depth); "
                         "0 or less reads the whole piece (form/development)")
    ap.add_argument("--json", default=None)
    args = ap.parse_args()
    assert os.path.isfile(args.db), (
        f"telemann.db not found at {args.db!r}; pass --db <path to "
        f"gestures/corpus/telemann.db> (it is gitignored -- main checkout only)"
    )
    conn = sqlite3.connect(args.db)
    chosen = canonical_set(conn)
    feats = [features(conn, num, pid, limit=args.limit) for num, pid in sorted(chosen.items())]
    window = f"opening {args.limit} notes" if args.limit > 0 else "whole piece"
    lines: list[str] = [
        f"source: {args.db}  ({window})",
        f"canonical fantaisies: {len(feats)}  (numbers: {sorted(chosen)})\n",
        "No  key   metre tempo trk poly  RHo  LHo  fast   run%  homo  imit  "
        "axis%  ped  LHstep LHleap",
    ]
    for f in feats:
        lines.append(
            f"{f.num:<3} {f.key+' '+f.mode[:3]:<7}{f.metre:<6}{f.tempo:<5} "
            f"{f.tracks:<3} {f.polyphony:<4} {f.rh_onsets:<4} {f.lh_onsets:<4} "
            f"{f.fastest_currency:<6} {f.running_share:<5} {f.homorhythm:<5} "
            f"{str(f.imitation_lag):<5} {f.rh_axis_share:<5} "
            f"{f.rh_max_pedal_run:<3} {f.lh_step:<5} {f.lh_leap:<5}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as h:
            json.dump([asdict(f) for f in feats], h, indent=2)
        lines.append(f"\nwrote {args.json}")
    print("\n".join(lines), file=sys.stdout)   # deliberate CLI stdout (L016-exempt)


if __name__ == "__main__":
    main()
