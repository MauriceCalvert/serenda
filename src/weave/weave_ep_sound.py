# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""What the walk's HARD laws read of a node at a walk onset (docs/Tier3_Design/fortspinnung/design_fortspinnung.md
S8.14.3 "the bitsets", folds Y1 and the landing's tones).

At walk onset t, per run part: the note the node sounds there (``weave_walk_against.sounding``'s reading), as each of
its possible SPELLINGS -- the pitch as the node alone spells it and, for one of the first two or last two notes of the
part (the notes a neighbouring node's spelling can reach, Y1), the other form where its slot can sound it natural or
raised (weave_ep_nodes.respellable) -- each marked JUDGED where the treatment law judges it as
a chord tone: a chord tone of t's slot, or, in the landing bar, an UNTREATED tone (``weave_walk_against._untreated``'s
rule; the lander's first note's previous lies in the last run, so it is read as LEAPT INTO -- pessimistic, sound).

And, in the landing bar, the RESOLUTIONS struck in the walk note's quaver from t (S8.14.11, Bob's two landing
BLOCKERs): a note that steps from a non-chord tone of its slot resolves it, and resolves it only onto a consonance --
so it is judged against the walk note struck under it, on the beat or off it (the treatment law's "treated": two
bare parts cannot let a resolution land on a new ninth or seventh).
"""
from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import replace
from common.domain import Note
from common.ticks import Ticks
from weave.weave_ep_nodes import Node
from weave.weave_ep_spelling import EDGE, spellings
from weave.weave_walk_frame import Frame

Part = tuple[tuple[tuple[int, bool], ...] | None, tuple[int, ...]]   # the sounding note's (pitch, judged) per
                                                                    # spelling (or None); the resolutions' pitches
Reading = tuple[Part, ...]                                          # per run part
_STEP_MAX: int = 2
_OCTAVE: int = 12


def untreated(fr: Frame, line: Sequence[Note], i: int, landing: bool) -> bool:
    """Line note *i* is an untreated landing tone (module docstring); never outside the landing bar."""
    if not landing:
        return False
    n: Note = line[i]
    nxt: Note | None = line[i + 1] if i + 1 < len(line) else None
    if nxt is None or not 0 < abs(nxt.pitch - n.pitch) <= _STEP_MAX:
        return True
    leapt: bool = i == 0 or abs(n.pitch - line[i - 1].pitch) > _STEP_MAX
    return leapt and nxt.pitch > n.pitch


def lines(fr: Frame, node: Node) -> list[list[Note]]:
    """The node's notes per run part, in onset order."""
    return [sorted((n for n in node.notes if n.voice == v), key=lambda n: n.onset.ticks) for v in fr.run_parts]


def resolves(fr: Frame, line: Sequence[Note], i: int) -> bool:
    """Line note *i* steps from a non-chord tone of its slot (module docstring)."""
    if i == 0:
        return False
    prev: Note = line[i - 1]
    return prev.pitch % 12 not in fr.slot(prev.onset).chord_pcs and 0 < abs(line[i].pitch - prev.pitch) <= _STEP_MAX  # lawcheck: L028 a pitch class


def _line_readings(fr: Frame, line: list[Note], onsets: Sequence[Ticks], landing: bool) -> list[Part]:
    """One part's readings at *onsets*: its sounding note's (pitch, judged) per spelling (or None), and in the
    landing bar the resolutions struck in the quaver from each onset. Bisected and compared on raw ticks."""
    starts: list[int] = [n.onset.ticks for n in line]
    quaver: int = fr.quaver.ticks
    out: list[Part] = []
    for t in onsets:
        tt: int = t.ticks
        res: tuple[int, ...] = tuple(q for i, n in enumerate(line) if landing and tt <= n.onset.ticks < tt + quaver
                                     and resolves(fr, line, i)
                                     for q in spellings(fr, n, i < EDGE or i >= len(line) - EDGE))
        i: int = bisect_right(starts, tt) - 1
        if i < 0 or tt >= line[i].onset.ticks + line[i].duration.ticks:
            out.append((None, res))
            continue
        chord: frozenset[int] = fr.slot(t).chord_pcs
        off: bool = untreated(fr, line, i, landing)
        edge: bool = i < EDGE or i >= len(line) - EDGE
        out.append((tuple((p, off or p % 12 in chord) for p in spellings(fr, line[i], edge)), res))  # lawcheck: L028 a pitch class
    return out


def readings(fr: Frame, node: Node, onsets: Sequence[Ticks], cache: dict | None = None) -> dict[Ticks, Reading]:
    """Per walk onset, per run part, the node's sounding note as each spelling, judged or not (module docstring).
    A part's readings move with its octave (pitch classes and step sizes alone are read), so *cache* keeps them per
    part line an octave apart once."""
    landing: bool = node.bar == fr.ep.bars - 1
    per_part: list[list] = []
    for line in lines(fr, node):
        base: int = (min(n.pitch for n in line) // _OCTAVE) * _OCTAVE if line else 0
        key: tuple = (landing, tuple((n.pitch - base, n.onset.ticks, n.duration.ticks) for n in line))
        if cache is None or key not in cache:
            shifted = [replace(n, pitch=n.pitch - base) for n in line]
            got = _line_readings(fr, shifted, onsets, landing)
            if cache is None:
                per_part.append(_moved(got, base))
                continue
            cache[key] = got
        per_part.append(_moved(cache[key], base))
    return {t: tuple(part[i] for part in per_part) for i, t in enumerate(onsets)}


def _moved(read: list[Part], by: int) -> list[Part]:
    return [(None if sound is None else tuple((p + by, j) for p, j in sound), tuple(q + by for q in res))
            for sound, res in read]
