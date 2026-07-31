"""Single-piece structural digest -- form-agnostic evidence for one piece.

    python tools/analysis/piece_digest_cli.py --db canonical.db --id 1111
    python tools/analysis/piece_digest_cli.py --db telemann.db --id 42 --out d.txt

Driven from `tools/`, never `python -m` on this module: `src/` is library code and
carries no `__main__` guard (A010), and the import root comes from the checkout's
editable install rather than a PYTHONPATH (pytest.ini sets none, deliberately). From a
worktree add --corpus (or SERENDA_CORPUS): the DBs are main-checkout only.

`--id` takes a MOVEMENT id, which the build assigns and a rebuild does not preserve
(#0226). The ids above are examples, not names: to address particular music, resolve it
by CATALOGUE first -- `analysis.io.selection.Slice`, or
`tools\\analyse.cmd --catalog BWV --numbers 855 --ordinals 2`.

The corpus schema is detected from the DB, not asserted by a flag: `canonical.db`
speaks the movement schema (read through `canonical_reader`), every other corpus DB
the legacy piece schema (`corpus_reader`). Bars are derived from offset + the INITIAL
metre, as in the form digest -- `tNote.bar` is unreliable (#0155).

Reports what is countable. It offers NO harmonic reading and no form label: those are
judgements, and a template reduction was measured against a chromatic subject and
found to produce garbage (see the package docstring).
"""
from __future__ import annotations

import os
import sqlite3

from analysis.form.form_windows import bar_length, rebar
from analysis.io.corpus_reader import Piece, open_ro, pitch_name
from analysis.io.reader import load_any
from analysis.piece.piece_profile import compass, durations, hygiene, landmarks, surface
from analysis.piece.piece_recurrence import Recall, recalls
from analysis.piece.piece_texture import crossings, dovetail, doubling

_SHOWN = 12          # recurrence pairs printed per relation before the tail is counted
_KINDS = ("literal", "transposed", "exchanged", "loose")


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
