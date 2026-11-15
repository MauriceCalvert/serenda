"""Load opening windows from corpus/samples/<composer>/*.note -- the analysis-side loader.

Musical analysis reads the .note samples, never the corpus DB (see
corpus/samples/README.md). This yields the same PieceOpening/OpeningNote objects
mine_openings consumes, built from the .note header (## inferpitch/infermode =
the key, ## timenum/timeden = the metre) and the note rows (the earliest-entering
voice's opening line). No DB, no vPiece: the .note already IS the extracted,
key-labelled opening. The DB path (build_samples, tools/) only ever runs to
(re)generate the samples -- the special case, not analysis.
"""
import os
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

from vendor.barok.diatonic.core.key import Key
from vendor.barok.utility.quantise import quantise_duration

from corpus.pipeline.constants import RHYTHM_GRID
from corpus.pipeline.inferred_keys import build_key
from corpus.pipeline.opening import OpeningNote, PieceOpening, is_on_grid, snap_to_grid

_DEFAULT_TIME: Tuple[int, int] = (4, 4)


def _parse_note(path: str) -> Tuple[Dict[str, str], List[Dict[str, str]]]:
    """Parse a .note file into (header dict, list of row dicts)."""
    header: Dict[str, str] = {}
    rows: List[Dict[str, str]] = []
    columns: Optional[List[str]] = None
    for raw in open(path, encoding="utf-8").read().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("##"):
            parts = line[2:].strip().split(" ", 1)
            header[parts[0]] = parts[1] if len(parts) > 1 else ""
        elif columns is None:
            columns = line.split(",")
        else:
            rows.append(dict(zip(columns, line.split(","))))
    return header, rows


def _get(header: Dict[str, str], name: str) -> Optional[str]:
    """A header value, treating '' / 'missing' (vPiece COALESCE) as absent."""
    value = header.get(name)
    return None if value in (None, "", "missing") else value


def _key(header: Dict[str, str]) -> Optional[Key]:
    """Inferred Key from the header (## inferpitch/infermode), or None if absent."""
    return build_key(_get(header, "inferpitch"), _get(header, "infermode"))


def _time_signature(header: Dict[str, str]) -> Tuple[int, int]:
    num, den = _get(header, "timenum"), _get(header, "timeden")
    if num is None or den is None:
        return _DEFAULT_TIME
    num_i, den_i = int(num), int(den)
    if num_i <= 0 or den_i <= 0:
        return _DEFAULT_TIME
    return num_i, den_i


def _opening_notes(rows: List[Dict[str, str]], max_notes: int, num: int, den: int) -> List[OpeningNote]:
    """The earliest voice's opening line as OpeningNotes (same-offset collapsed)."""
    if not rows:
        return []
    earliest = rows[0]["track"]
    voice = [r for r in rows if r["track"] == earliest]
    shift = float(Fraction(voice[0]["offset"]))
    bar_length = num / den
    notes: List[OpeningNote] = []
    seen: set = set()
    for row in voice:
        offset = snap_to_grid(float(Fraction(row["offset"])) - shift)
        if offset in seen:
            continue
        seen.add(offset)
        duration = float(Fraction(row["duration"]))
        fine = max(1, round(duration * RHYTHM_GRID)) / RHYTHM_GRID
        notes.append(OpeningNote(
            midi=int(row["midi"]),
            bar=int(offset / bar_length) + 1,
            coarse_duration=quantise_duration(duration),
            fine_duration=fine,
            on_grid=is_on_grid(duration),
        ))
        if len(notes) >= max_notes:
            break
    return notes


def load_openings(samples_dir: str, composer: str, max_notes: int, window: int = 64) -> List[PieceOpening]:
    """Every .note opening for one composer (key + earliest-voice head line)."""
    assert max_notes >= 2, "need at least 2 notes for a pattern"
    comp_dir = os.path.join(samples_dir, composer)
    assert os.path.isdir(comp_dir), f"no samples for {composer}: {comp_dir}"
    openings: List[PieceOpening] = []
    for name in sorted(f for f in os.listdir(comp_dir) if f.endswith(".note")):
        header, rows = _parse_note(os.path.join(comp_dir, name))
        num, den = _time_signature(header)
        notes = _opening_notes(rows[:window], max_notes, num, den)
        openings.append(PieceOpening(
            piece_id=int(name.split("_", 1)[0]),
            source_file=header.get("sourceFile", name),
            key=_key(header),
            notes=notes,
        ))
    return openings
