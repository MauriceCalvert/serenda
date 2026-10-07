# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's own LAWS on the line so far plus a candidate half bar (docs/Tier3_Design/fortspinnung/design_fortspinnung.md
S8.13.3, S8.13.9 R6, S8.13.11-S8.13.12): the cheap filters every candidate passes before the checker reads it.

N4 and the leap law, N2, N1 (one step-step turn a bar, none in consecutive half bars), the CIRCLE (once a bar, never in
consecutive half bars, never in a figure that laps), R6 (no half bar repeats the previous one's pitches), GS1-GS4
(``weave_walk_somewhere``), the checker's own beat-grid predicates between the walk and each run part (L017:
``find_pair_beat_octaves``, ``find_pair_metric_parallels`` -- the deep refusals of the first build), and the line
against the fixed upper parts (``weave_walk_against``). N3 (each full bar holds a leap) is ``bar_has_leap``, read when
a bar closes.
"""
from collections.abc import Sequence

from checker.piece_checker_beat_octaves import find_pair_beat_octaves, find_pair_metric_parallels
from common.domain import Note
from weave.weave_walk_against import against_uppers
from weave.weave_walk_contour import LEAP_STEPS, aba_ok, circles, spelled_ok, step_turns
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote, as_notes
from weave.weave_walk_somewhere import goes_somewhere, octaves_ok

_QUAVERS_A_HALF: int = 4
_METRIC_REACH: int = 8          # the walk notes the beat-grid predicates read back (a bar)
_AGAINST_REACH: int = 6         # the walk notes read against the uppers: the new ones (lead-in included), at least 6


def _limited(fr: Frame, line: Sequence[BassNote], halves: list[int], n_old: int, lapped: bool) -> bool:
    """N1 and the circle: at most one a bar, none in consecutive half bars; no circle in a lapped figure."""
    for name, idx in (("turn", step_turns([n.pos for n in line])), ("circle", circles([n.pitch for n in line]))):
        hs: list[int] = [halves[i] for i in idx]
        bars: list[int] = [fr.bar_index(line[i].onset) for i in idx]
        if any(bars.count(b) > 1 for b in bars) or any(h + 1 in hs for h in hs):
            return False
        if name == "circle" and lapped and any(h == halves[n_old] for h in hs):
            return False
    return True


def metric_ok(fr: Frame, line: Sequence[BassNote], n_new: int, uppers: Sequence[Note]) -> bool:
    """No beat-grid octave or metric parallel between the walk and a run part arriving on the new notes."""
    if n_new == 0 or not line:
        return True
    bass: list[Note] = as_notes(fr, line[-_METRIC_REACH:])
    t_new = line[-n_new].onset
    for v in fr.run_parts:
        upper: list[Note] = [n for n in uppers if n.voice == v and n.onset + n.duration > bass[0].onset]
        found = find_pair_beat_octaves(upper, bass, metre=fr.cx.metre) + \
            find_pair_metric_parallels(upper, bass, metre=fr.cx.metre)
        if any(f.onset >= t_new for f in found):
            return False
    return True


def laws_ok(fr: Frame, bass: Sequence[BassNote], new: Sequence[BassNote], lapped: bool, uppers: Sequence[Note]) -> bool:
    """Every walk law on *bass* plus *new* (its last note may be the provisional next seat) -- module docstring."""
    line: list[BassNote] = list(bass) + list(new)
    if any(a.pitch == b.pitch or not spelled_ok(b.pos - a.pos, abs(b.pitch - a.pitch)) for a, b in zip(line, line[1:])):
        return False
    halves: list[int] = [int((n.onset - fr.halves[0]) // fr.half) for n in line]
    if not aba_ok([n.pos for n in line]) or not _limited(fr, line, halves, len(bass), lapped):
        return False
    by_half: dict[int, list[int]] = {}
    for n, h in zip(line, halves):
        by_half.setdefault(h, []).append(n.pitch)
    hs: list[int] = sorted(by_half)
    if any(by_half[a] == by_half[b] and len(by_half[a]) == _QUAVERS_A_HALF for a, b in zip(hs, hs[1:])):
        return False
    if not goes_somewhere(fr, by_half, hs, line) or not octaves_ok(fr, line) or not metric_ok(fr, line, len(new), uppers):
        return False
    tail: list[Note] = [Note(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=fr.foundation, degree=1)
                        for n in line[-max(_AGAINST_REACH, len(new) + 1):]]
    return against_uppers(fr, tail, uppers)


def bar_has_leap(fr: Frame, line: Sequence[BassNote], u: int) -> bool:
    """N3: episode bar *u* holds a leap of a fourth or more, its arrival into the next seat included."""
    idx: list[int] = [i for i, n in enumerate(line) if fr.bar_index(n.onset) == u]
    seg: Sequence[BassNote] = line[idx[0]: idx[-1] + 2] if idx else []
    return any(abs(b.pos - a.pos) >= LEAP_STEPS for a, b in zip(seg, seg[1:]))
