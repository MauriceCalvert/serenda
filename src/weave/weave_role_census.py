# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""What each part of a woven piece PLAYS, by material: the share of its sounding time in each source -- a diagnostic
logged by `weave_realise` (the operator, 2026-10-04: "if i play the 2nd voice solo, there's no melody, no rhythm";
Bob: the accompanying parts are lines only in their own subject statements, filler between).

Sources: `entry S` / `entry CS` (a statement's subject or countersubject line), `episode` (a march or sequence cell, a
fragment of the complex's lines), `dwell` (a held support tone chosen consonant with what sounds), `free` (the
four-voice fugue's free part), `stamp` (an interior cadence's own notes and its chord support), `other`.
"""
from collections import defaultdict
from fractions import Fraction

from common.domain_realisation import is_full_subject
from weave.weave_note import Placed

_STAMP: str = "stamp"


def source_of(note: Placed) -> str:
    """The material a woven note comes from (module docstring)."""
    if note.role == _STAMP or note.prov.startswith(f"{_STAMP}/"):
        return _STAMP
    if note.role == "dwell":
        return "free" if note.prov.endswith("/free") else "dwell"
    if note.prov.startswith(("e.", "exp")) and (is_full_subject(note.role) or note.role in ("CS1", "CS2")):
        return "entry S" if is_full_subject(note.role) else "entry CS"
    if note.prov.startswith(("seq", "march", "m.")) or ".c" in note.prov:
        return "episode"
    return "other"


def role_census(placed: list[Placed]) -> dict[int, dict[str, float]]:
    """Each part's share of its sounding time by source, rounded to two places."""
    time: dict[int, dict[str, Fraction]] = defaultdict(lambda: defaultdict(Fraction))
    for note in placed:
        time[note.voice][source_of(note)] += note.duration
    return {voice: {src: round(float(t / sum(by.values())), 2) for src, t in sorted(by.items(), key=lambda kv: -kv[1])}
            for voice, by in sorted(time.items())}
