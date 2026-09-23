"""Repairs to a played solo-string source, each refused unless the source holds what it names.

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5.1: faults repaired through a
committed table, the #0461/#0474 pattern). A repair is keyed on the PLAYED source -- stream and file
tick -- and states the note(s) it expects to find; a repair whose original notes are not there is
refused (an assert naming what was looked for), so a table written against another sequencing, or
against a source that has since changed, cannot edit the wrong note. Each applied repair returns a
record of the notes before and after, for the manifest.
"""
from __future__ import annotations

import dataclasses
from typing import Callable

from solo_strings_audit_midi import SourceNote
from solo_strings_audit_names import pitch_name
from solo_strings_commit_ops import stream_of

Notes = list[SourceNote]


def note_text(n: SourceNote) -> str:
    return f"{pitch_name(n.pitch)} {n.onset}-{n.release} v{n.velocity} s{list(n.stream)}"


def _one(notes: Notes, op: dict, onset: int, pitch: int) -> int:
    hits = [i for i, n in enumerate(notes)
            if (n.stream, n.onset, n.pitch) == (stream_of(op), onset, pitch)]
    assert len(hits) == 1, (
        f"repair {op['id']} ({op['op']}): expected ONE note {pitch_name(pitch)} at tick {onset} in stream "
        f"{op['stream']}, found {len(hits)} -- the table does not describe this source")
    return hits[0]


def _sounding(notes: Notes, tick: int, pitch: int) -> bool:
    return any(n.pitch == pitch and n.onset <= tick < n.release for n in notes)


def _delete_note(notes: Notes, op: dict) -> tuple[Notes, list, list]:
    gone = notes[_one(notes, op, op["tick"], op["pitch"])]
    return [n for n in notes if n is not gone], [gone], []


def _delete_span(notes: Notes, op: dict) -> tuple[Notes, list, list]:
    lo, hi = op["span"]
    gone = [n for n in notes if n.stream == stream_of(op) and lo <= n.onset < hi]
    assert len(gone) == op["count"], (
        f"repair {op['id']}: stream {op['stream']} holds {len(gone)} notes in [{lo}, {hi}), the table "
        f"says {op['count']} -- the table does not describe this source")
    dropped = {id(n) for n in gone}
    return [n for n in notes if id(n) not in dropped], gone, []


def _replace_pitch(notes: Notes, op: dict) -> tuple[Notes, list, list]:
    index = _one(notes, op, op["tick"], op["from"])
    assert not any(n.onset == op["tick"] and n.pitch == op["to"] for n in notes), (
        f"repair {op['id']}: {pitch_name(op['to'])} is already struck at tick {op['tick']}")
    new = dataclasses.replace(notes[index], pitch=op["to"])
    return notes[:index] + [new] + notes[index + 1:], [notes[index]], [new]


def _add_note(notes: Notes, op: dict) -> tuple[Notes, list, list]:
    struck = {n.pitch for n in notes if n.onset == op["tick"]}
    assert set(op["sounding_with"]) <= struck and not _sounding(notes, op["tick"], op["pitch"]), (
        f"repair {op['id']}: at tick {op['tick']} the source strikes {sorted(struck)}; the table expects "
        f"{op['sounding_with']} and no {pitch_name(op['pitch'])} sounding")
    new = SourceNote(onset=op["tick"], release=op["release"], pitch=op["pitch"],
                     velocity=op["velocity"], stream=stream_of(op))
    return notes + [new], [], [new]


def _retime(notes: Notes, op: dict) -> tuple[Notes, list, list]:
    index = _one(notes, op, op["from"][0], op["pitch"])
    old = notes[index]
    assert old.release == op["from"][1], f"repair {op['id']}: the note releases at {old.release}, not {op['from'][1]}"
    new = dataclasses.replace(old, onset=op["to"][0], release=op["to"][1])
    return notes[:index] + [new] + notes[index + 1:], [old], [new]


def _restrike(notes: Notes, op: dict) -> tuple[Notes, list, list]:
    index = _one(notes, op, op["tick"], op["pitch"])
    old = notes[index]
    assert old.onset < op["at"] < old.release, f"repair {op['id']}: {note_text(old)} does not sound over {op['at']}"
    new = [dataclasses.replace(old, release=op["at"]), dataclasses.replace(old, onset=op["at"])]
    return notes[:index] + new + notes[index + 1:], [old], new


_APPLY: dict[str, Callable[[Notes, dict], tuple[Notes, list, list]]] = {
    "delete_note": _delete_note, "delete_span": _delete_span, "replace_pitch": _replace_pitch,
    "add_note": _add_note, "retime": _retime, "restrike": _restrike}


def apply_repairs(notes: Notes, ops: tuple[dict, ...]) -> tuple[Notes, list[dict]]:
    records = []
    for op in ops:
        assert op["op"] in _APPLY, f"repair {op['id']}: {op['op']} is not a repair"
        notes, before, after = _APPLY[op["op"]](notes, op)
        shown = before if len(before) <= 8 else before[:4] + before[-4:]
        records.append({"id": op["id"], "removed": len(before), "added": len(after),
                        "before": [note_text(n) for n in shown], "after": [note_text(n) for n in after]})
    return notes, records


def _touched(ops: tuple[dict, ...]) -> list[tuple[int, int]]:
    """The [lo, hi) tick spans the repairs and reductions may touch: spans, and each named tick."""
    spans = [tuple(op["span"]) for op in ops if "span" in op]
    ticks = [op[k] for op in ops for k in ("tick", "at") if k in op]
    ticks += [op[k][0] for op in ops for k in ("from", "to") if isinstance(op.get(k), list)]
    return spans + [(t, t + 1) for t in ticks]


def undeclared_changes(original: tuple, repaired: tuple, ops: tuple[dict, ...]) -> list[str]:
    """Every note the repaired line changes against the original at a tick no operation names."""
    spans = _touched(ops)
    changed = set(original) ^ set(repaired)
    return sorted({f"{n.onset}:{n.pitch}" for n in changed if not any(lo <= n.onset < hi for lo, hi in spans)})
