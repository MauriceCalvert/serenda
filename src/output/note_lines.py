"""The `<stem>.lines` sidecar: which row of a same-track chord in a `.note` is its LINE NOTE (G3d, design S7.1).

A `.note` row carries no `grip` column, so a chord written as rows sharing a track and an offset loses which member is
the line. The line rule (`theory.voice_line`) reads an unmarked group's LOWEST member, so a group whose line note IS
its lowest (the scarlatti left hand's bass under its grip tones; every legacy producer's group: Device D, the struck
support, the arioso octaves, the sequence stacks) needs nothing on disk. The sidecar names only the others -- the
scarlatti right hand's TOP line note over its grip tones -- one CSV row `offset,track,midi` each, the offset written by
the `.note` writer's own `common.note_event.note_decimal`, so it matches its `.note` row character for character.
**No such group, no file**: every genre without such a group writes none, so its outputs are unchanged.

`write_lines` writes it beside the `.note` (`driver_outputs._write_outputs`); `mark_lines` decodes a re-read `.note`
with it (`tools/check_piece_cli.load_note_csv`, so the CLI checks the line the compose gate checked): in each co-onset
same-track group the named row is the line, else the lowest, and every other row is marked a grip tone. A group
nothing names re-reads MARKED, a legacy unmarked group included: the line rule reads the same line note either way,
and the sonority (`voice_members`) holds the same members.
"""
from collections import defaultdict
from csv import DictReader
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.domain import Note
from common.note_event import note_decimal
from common.ticks import Ticks, of_ticks
from theory.voice_line import voice_lines, voice_members

_HEADER: str = "offset,track,midi"


def _named(notes: list[Note]) -> list[Note]:
    """The line notes (onset, then track order) whose group holds a member BELOW them: the rows the sidecar names."""
    members: dict[int, dict[int, tuple[Note, ...]]] = voice_members(notes=notes)
    named: list[Note] = [line_note for voice, line in voice_lines(notes=notes).items() for line_note in line
                         if any(m.pitch < line_note.pitch for m in members[voice].get(line_note.onset.ticks, ()))]
    return sorted(named, key=lambda n: (n.onset.ticks, n.voice))


def write_lines(notes: list[Note], path: Path) -> Path | None:
    """Write *path* (`<stem>.lines`) naming every line note that is not its group's lowest member, and return it; with
    no such group write nothing, remove a stale sidecar a previous compose of this stem left, and return None."""
    named: list[Note] = _named(notes)
    if not named:
        path.unlink(missing_ok=True)
        return None
    rows: list[str] = [_HEADER] + [f"{note_decimal(n.onset)},{n.voice},{n.pitch}" for n in named]
    path.write_text("\n".join(rows), encoding="ascii")
    return path


def _named_rows(path: Path) -> set[tuple[int, int, int]]:
    """The (onset tick, track, midi) rows *path* names; empty when the piece wrote no sidecar."""
    if not path.exists():
        return set()
    text: list[str] = path.read_text(encoding="ascii").strip().splitlines()
    assert text and text[0] == _HEADER, f"{path}: expected the columns {_HEADER} on its first line, got {text[:1]}"
    rows: list[tuple[int, int, int]] = [(Ticks(Fraction(r["offset"])).ticks, int(r["track"]), int(r["midi"]))
                                        for r in DictReader(text)]
    assert len(set(rows)) == len(rows), f"{path}: a row is listed twice -- rewrite it from its piece (write_lines)"
    return set(rows)


def mark_lines(notes: list[Note], lines_path: Path) -> list[Note]:
    """*notes* (a re-read `.note`) with every co-onset same-track group's non-line rows marked `grip=True`: the line is
    the row *lines_path* names, else the group's lowest. Refused: a named row matching no note, one whose note stands
    alone at its onset (in no group of two or more), and two named rows in one group."""
    named: set[tuple[int, int, int]] = _named_rows(lines_path)
    groups: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i, n in enumerate(notes):
        groups[(n.onset.ticks, n.voice)].append(i)
    keyed: set[tuple[int, int, int]] = {(n.onset.ticks, n.voice, n.pitch) for n in notes}
    for tick, track, midi in sorted(named):
        where: str = f"{lines_path}: the row offset {of_ticks(tick)}, track {track}, midi {midi}"
        assert (tick, track, midi) in keyed, f"{where} matches no row of its .note -- a sidecar of another piece?"
        assert len(groups[(tick, track)]) > 1, f"{where} names a note that sounds alone there, in no group"
    grips: set[int] = set()
    for idx in (g for g in groups.values() if len(g) > 1):
        chosen: list[int] = [i for i in idx if (notes[i].onset.ticks, notes[i].voice, notes[i].pitch) in named]
        assert len(chosen) <= 1, f"{lines_path}: two rows named as the line of one group: {[notes[i] for i in chosen]}"
        line: int = chosen[0] if chosen else min(idx, key=lambda i: notes[i].pitch)
        grips.update(i for i in idx if i != line)
    return [replace(n, grip=True) if i in grips else n for i, n in enumerate(notes)]
