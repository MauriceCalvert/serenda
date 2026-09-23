"""How a solo-string source spreads ONE instrument over its (track, channel) streams, and how to merge.

Part of `tools/corpus/solo_strings_audit.py` (violin_prelude.md S5.1 "Merge"). One violin is one
actuator; a source may nevertheless split its line over several streams. Each stream is measured
against all the others:

- `coincident`    share of its notes struck at the same tick as another stream's note;
- `held_under`    share of its notes still sounding when another stream strikes (held beneath);
- `sounded_under` share of its notes struck while another stream's note sounds;
- `off_layer`     share of its notes off the movement's modal velocity (an echo layer);
- `velocities`    its velocity histogram, recorded and never mined.

and gets one class, first match wins: `echo` (its own velocity layer, not chord support), then
`chord_members` (it mostly supplies the other notes of multi-stops), then `voices` (it sounds against
the others), else a LINE stream -- `strands` when two or more line streams share the line (bariolage,
string crossings), `single` when one line stream carries it. The bands are labels for the auditor
reading the report, never mined facts. The merge is always the union onto one actuator; what the
class adds is WHAT the union means, and the hazards (a unison twin, a same-pitch overlap across
streams) are the places where a union is not yet one sounding line.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from itertools import accumulate
from typing import Callable

from solo_strings_audit_midi import BarGrid, SourceNote
from solo_strings_audit_names import pitch_name, where_of

_CHORD_SHARE: float = 0.5     # most of its onsets are another stream's onsets: multi-stop members
_VOICE_SHARE: float = 0.25    # a quarter of its notes sound against another stream's note
_ECHO_SHARE: float = 0.9      # nearly all of it sits off the modal velocity: a dynamic layer
_LINE_CLASSES: tuple[str, ...] = ("strands", "single")

_MERGE_TEXT: dict[str, str] = {
    "single": "the line stream is the actuator as it stands",
    "strands": "the strands interleave by onset into one line (they never sound together)",
    "chord_members": "chord members join the note struck at their onset as one multi-stop",
    "voices": "voice streams stay on the one actuator as held multi-stop notes",
    "echo": "echo streams join the line and keep their velocity as a recorded dynamic, never mined",
}


@dataclass(frozen=True)
class StreamStats:
    stream: tuple[int, int]
    notes: int
    coincident: float
    held_under: float
    sounded_under: float
    off_layer: float
    velocities: tuple[tuple[int, int], ...]
    unison_twins: int
    lowest: int
    highest: int


def _share(count: int, total: int) -> float:
    return round(count / total, 3) if total else 0.0


def _stream_stats(mine: list[SourceNote], others: list[SourceNote], modal: int) -> StreamStats:
    onsets = sorted(n.onset for n in others)
    by_onset = sorted(others, key=lambda n: n.onset)
    reach = list(accumulate((n.release for n in by_onset), max))
    struck = set(onsets)
    twins = {(n.onset, n.pitch) for n in others}

    def held(note: SourceNote) -> bool:
        i = bisect_right(onsets, note.onset)
        return i < len(onsets) and onsets[i] < note.release

    def under(note: SourceNote) -> bool:
        j = bisect_left(onsets, note.onset)
        return j > 0 and reach[j - 1] > note.onset

    total = len(mine)
    return StreamStats(
        stream=mine[0].stream, notes=total,
        coincident=_share(sum(n.onset in struck for n in mine), total),
        held_under=_share(sum(held(n) for n in mine), total),
        sounded_under=_share(sum(under(n) for n in mine), total),
        off_layer=_share(sum(n.velocity != modal for n in mine), total),
        velocities=tuple(sorted(Counter(n.velocity for n in mine).items())),
        unison_twins=sum((n.onset, n.pitch) in twins for n in mine),
        lowest=min(n.pitch for n in mine), highest=max(n.pitch for n in mine))


_RULES: tuple[tuple[str, Callable[[StreamStats], bool]], ...] = (
    ("echo", lambda s: s.off_layer >= _ECHO_SHARE and s.coincident < _CHORD_SHARE),
    ("chord_members", lambda s: s.coincident >= _CHORD_SHARE),
    ("voices", lambda s: max(s.held_under, s.sounded_under) >= _VOICE_SHARE),
)


def classify(stats: list[StreamStats]) -> list[str]:
    """One class per stream, in stream order."""
    if len(stats) == 1:
        return ["single"]
    first = [next((name for name, rule in _RULES if rule(s)), "line") for s in stats]
    lines = first.count("line")
    return [("strands" if lines >= 2 else "single") if c == "line" else c for c in first]


def _hazards(notes: tuple[SourceNote, ...], grid: BarGrid) -> dict:
    """Where the union is not yet one sounding line: unison twins and same-pitch overlaps."""
    by_pitch: dict[int, list[SourceNote]] = defaultdict(list)
    for note in notes:
        by_pitch[note.pitch].append(note)
    twins, overlaps = [], []
    for pitch, row in by_pitch.items():
        for prev, nxt in zip(row, row[1:]):
            where = (nxt.onset, where_of(grid, nxt.onset) | {
                "pitch": pitch_name(pitch), "streams": [list(prev.stream), list(nxt.stream)]})
            if nxt.onset == prev.onset:
                twins.append(where)
            if prev.onset < nxt.onset < prev.release and nxt.stream != prev.stream:
                overlaps.append((where[0], where[1] | {"overlap_ticks": prev.release - nxt.onset}))
    return {"unison_twins": [w for _, w in sorted(twins, key=lambda t: t[0])],
            "same_pitch_overlaps": [w for _, w in sorted(overlaps, key=lambda t: t[0])]}


def encoding_report(notes: tuple[SourceNote, ...], grid: BarGrid) -> dict:
    streams = sorted({n.stream for n in notes})
    modal = Counter(n.velocity for n in notes).most_common(1)[0][0]
    stats = [_stream_stats([n for n in notes if n.stream == s], [n for n in notes if n.stream != s], modal)
             for s in streams]
    classes = classify(stats)
    hazards = _hazards(notes, grid)
    present = [c for c in _MERGE_TEXT if c in classes]
    rule = "; ".join(_MERGE_TEXT[c] for c in present)
    if len(streams) > 1:
        rule = f"union of {len(streams)} streams onto ONE actuator, by onset: " + rule
    rule += (f"; {len(hazards['unison_twins'])} unison twins collapse to one sounding note (the "
             f"doubling is recorded, not struck twice); {len(hazards['same_pitch_overlaps'])} "
             "same-pitch overlaps across streams are cut at the later onset")
    return {
        "modal_velocity": modal,
        "streams": [asdict(s) | {"stream": list(s.stream), "class": c,
                                  "velocities": dict(s.velocities)} for s, c in zip(stats, classes)],
        "classes": sorted(set(classes)),
        "line_streams": sum(c in _LINE_CLASSES for c in classes),
        "merge_rule": rule,
        "hazards": hazards,
    }
