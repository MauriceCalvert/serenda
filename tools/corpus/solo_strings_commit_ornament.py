"""Ornaments in a committed solo-string source: the WRITTEN notes are the text, the ornament a mark.

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5; operator ruling 2026-09-23: the
committed source holds the written notes, the NBA's principal notes). Two operations:

- `reduce_ornament` -- where the source PLAYS an ornament out (a trill as a run of alternating notes,
  a grace struck before its principal), the played notes of one stream in [lo, hi) are replaced by
  the written note(s) with the written rhythm. It is refused when it would change a written
  principal note: every written pitch must be one the source plays in the span, and every played
  pitch must lie within a whole tone of a written one (the audit's own ornament test,
  `solo_strings_audit_compare`), so a reduction cannot delete or invent music.
- `mark` -- the ornament the text prints, recorded in the manifest over the principal note, which
  the source must hold at that tick and pitch (a mark over a note the source lacks is refused).
"""
from __future__ import annotations

from solo_strings_audit_midi import SourceNote
from solo_strings_audit_names import pitch_name
from solo_strings_commit_ops import stream_of
from solo_strings_commit_repair import note_text

_NEIGHBOUR: int = 2          # semitones: a trill, turn or mordent stays within a whole tone


def _reduce(notes: list[SourceNote], op: dict) -> tuple[list[SourceNote], dict]:
    lo, hi = op["span"]
    played = [n for n in notes if n.stream == stream_of(op) and lo <= n.onset < hi]
    written = [SourceNote(onset=int(on), release=int(off), pitch=int(p), velocity=played[0].velocity,
                          stream=stream_of(op)) for on, off, p in op["written"]] if played else []
    assert played and written, f"ornament {op['id']}: stream {op['stream']} plays nothing in [{lo}, {hi})"
    heard = {n.pitch for n in played}
    changed = [pitch_name(w.pitch) for w in written if w.pitch not in heard or not lo <= w.onset < hi]
    assert not changed, (
        f"ornament {op['id']}: the written note(s) {changed} are not played in [{lo}, {hi}) -- a reduction "
        f"may restore the written rhythm but never change a written principal note")
    stray = [pitch_name(n.pitch) for n in played if min(abs(n.pitch - w.pitch) for w in written) > _NEIGHBOUR]
    assert not stray, f"ornament {op['id']}: {stray} are not within a whole tone of a written note -- not an ornament"
    dropped = {id(n) for n in played}
    kept = [n for n in notes if id(n) not in dropped]
    return kept + written, {"id": op["id"], "kind": op.get("kind", "ornament"),
                            "played": [note_text(n) for n in played],
                            "written": [note_text(n) for n in written]}


def reduce_ornaments(notes: list[SourceNote], ops: tuple[dict, ...]) -> tuple[list[SourceNote], list[dict]]:
    records = []
    for op in ops:
        assert op["op"] == "reduce_ornament", f"ornament {op['id']}: {op['op']} is not a reduction"
        notes, record = _reduce(notes, op)
        records.append(record)
    return notes, records


def verify_marks(notes: list[SourceNote], marks: tuple[dict, ...]) -> None:
    """Every mark sits on a principal note the source holds at that tick and pitch."""
    struck = {(n.onset, n.pitch) for n in notes}
    missing = [(m["id"], m["tick"], pitch_name(m["pitch"])) for m in marks if (m["tick"], m["pitch"]) not in struck]
    assert not missing, f"ornament marks over notes the source does not hold (id, tick, pitch): {missing}"
