"""Single-piece structural digest -- form-agnostic evidence for one piece.

    PYTHONPATH=src python -m analysis.piece.piece_digest --db canonical.db --id 500
    PYTHONPATH=src python -m analysis.piece.piece_digest --db telemann.db --id 42 --out d.txt

`src` must be on the path: since the import-root collapse the harness lives under
src/ and only pytest.ini's `pythonpath` puts it there, so a bare `python -m` fails.
From a worktree add --corpus (or SERENDA_CORPUS): the DBs are main-checkout only.

The corpus schema is detected from the DB, not asserted by a flag: `canonical.db`
speaks the movement schema (read through `canonical_reader`), every other corpus DB
the legacy piece schema (`corpus_reader`). Bars are derived from offset + the INITIAL
metre, as in the form digest -- `tNote.bar` is unreliable (#0155).

Reports what is countable. It offers NO harmonic reading and no form label: those are
judgements, and a template reduction was measured against a chromatic subject and
found to produce garbage (see the package docstring).
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys

from analysis.form.form_windows import bar_length, rebar
from analysis.io.canonical_reader import is_canonical_schema, load_movement
from analysis.io.corpus_reader import Piece, load_piece, open_ro, pitch_name
from analysis.io.worksets import default_corpus
from analysis.piece.piece_profile import compass, durations, hygiene, landmarks, surface
from analysis.piece.piece_recurrence import Recall, recalls
from analysis.piece.piece_texture import crossings, dovetail, doubling

_SHOWN = 12          # recurrence pairs printed per relation before the tail is counted
_KINDS = ("literal", "transposed", "exchanged", "loose")


def load_any(conn: sqlite3.Connection, piece_id: int) -> Piece:
    """The piece, read through whichever reader this DB's schema calls for."""
    reader = load_movement if is_canonical_schema(conn) else load_piece
    return reader(conn, piece_id)


def _head(piece: Piece, rows: list, bars: int) -> list[str]:
    h = piece.header
    title = " ".join(x for x in (h.get("work", ""), h.get("movementtitle", "")) if x)
    streams = len({r.track for r in rows})
    return [
        f"### {title or os.path.basename(h.get('sourcefile', '?'))}  (id {piece.piece_id})",
        f"metre {h.get('timenum', '?')}/{h.get('timeden', '?')} | {bars} bars | "
        f"{len(rows)} notes | {streams} streams | durationDoubt {h.get('durationdoubt', '-')}",
        "  (bars derived from offset + the INITIAL metre; metre changes are unrecorded)",
        "",
    ]


def _surface_lines(rows: list) -> list[str]:
    s = surface(rows)
    return ["SURFACE",
            f"  grid {s.grid:g} wn | {s.slots} slots | {s.filled} filled | "
            f"occupancy {s.occupancy} | longest gap {s.longest_gap} @ {s.gap_at:g}", ""]


def _stream_lines(rows: list) -> list[str]:
    out = ["STREAMS"]
    out += [f"  {t:<10} {pitch_name(lo)}-{pitch_name(hi):<5} {hi - lo:>2}st  {n} notes"
            for t, (lo, hi, n) in compass(rows).items()]
    out += ["", "CURRENCY", "  " + " | ".join(f"{n} x{c}" for n, c in durations(rows)), ""]
    return out


def _texture_lines(rows: list) -> list[str]:
    runs = doubling(rows)
    marks = " ; ".join(f"b{d.start_bar} x{d.slots} {d.semitones}st" for d in runs) or "none"
    return ["TEXTURE",
            f"  crossings {len(crossings(rows))} | dovetail {dovetail(rows)}",
            f"  doubling  {marks}", ""]


def _landmark_lines(rows: list) -> list[str]:
    marks = landmarks(rows)
    return ["LANDMARKS"] + [
        f"  {name:<7} {r.pitch} b{r.bar} ({r.track})" for name, r in marks.items()] + [""]


def _recall_lines(found: list[Recall]) -> list[str]:
    out = [f"RECURRENCE ({len(found)} bar pairs)"]
    for kind in _KINDS:
        hits = [r for r in found if r.kind == kind]
        if not hits:
            continue
        shown = " ".join(f"b{r.bar_a}~b{r.bar_b}"
                         f"[{','.join(f'{s:+d}' for s in r.shifts)}]" for r in hits[:_SHOWN])
        tail = "" if len(hits) <= _SHOWN else f"  (+{len(hits) - _SHOWN} more)"
        out.append(f"  {kind:<11}{shown}{tail}")
    return out + [""]


def digest(conn: sqlite3.Connection, piece_id: int) -> str:
    """The complete report for one piece."""
    piece = load_any(conn, piece_id)
    rows = rebar(piece.rows, bar_length(piece.header))
    surf = surface(rows)
    lines = _head(piece, rows, max(r.bar for r in rows))
    lines += _surface_lines(rows) + _stream_lines(rows) + _texture_lines(rows)
    lines += _landmark_lines(rows)
    lines += _recall_lines(recalls(rows, bar_len=bar_length(piece.header), grid=surf.grid))
    lines += ["HYGIENE"] + ["  " + w for w in hygiene(rows, surf) or ["clean"]]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="Form-agnostic structural digest of one piece.")
    ap.add_argument("--db", required=True, help="DB filename under --corpus, e.g. canonical.db")
    ap.add_argument("--id", required=True, type=int,
                    help="movement id (canonical schema) or piece id (legacy schema)")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--out", default="", help="write here instead of stdout")
    args = ap.parse_args()
    conn = open_ro(os.path.join(args.corpus, args.db))
    text = digest(conn, args.id)
    if not args.out:
        sys.stdout.write(text)
        return
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(text)
    print(f"wrote {args.out}", file=sys.stdout)


if __name__ == "__main__":
    main()
