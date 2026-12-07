# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The rest pass's clip judged on its WINDOW (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.20 C3, C3b):
the hard faults a breath's clip can change, read without a whole-piece ``check_piece``. Three reads, the same for the
standing surface and the trial:

- ``parallel_perfect`` on the WHOLE STREAMS of every pair holding the clipped voice, by the checker's own at-source
  predicate (``find_pair_parallels``, L017: identical to what ``check_piece`` reports for the pair). D013 pairs a
  voice pair's CONSECUTIVE simultaneities however far apart, so a clip that opens a rest can re-link the pair's last
  common moment bars back with the next one -- no window bounds that.
- ``literal_repeat`` on the clipped voice's whole LINE, by the checker's own producer (``_check_literal_repeats``, the
  one source of the kind): it reads three copies of a cell in one voice, each voice's line on its own (C3b; until then
  the clipped voice rode whole inside the windowed ``check_piece``, a third of the piece read per clip).
- the four other hard kinds by ``check_piece`` over the WINDOW (``clip_window``): every part's note sounding within
  ``_REACH_BARS`` bars either side of the clipped NOTE'S SPAN (its onset to its unclipped end), and each such note's
  contiguous predecessor and successor in its own stream, whatever their distance (the neighbour-reading kinds); its
  own ``parallel_perfect`` and ``literal_repeat`` discarded for the reads above.

Every windowed kind's reach lies inside the window (S8.13.20 C3 states each), and a truncation artefact at the window's
edge is the same in the standing read and the trial and cancels, so ``clip_faults(trial) - clip_faults(standing)`` is
the whole-surface difference. A pair of two other voices is untouched by the clip and is never read.
"""
from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from checker.piece_checker_repetition import _check_literal_repeats
from common.domain import Note
from common.ticks import time_ticks
from theory.voice_line import voice_lines
from weave.weave_gate import WEAVE_HARD_KINDS, Band, gate_faults

_REACH_BARS: int = 2
# The window reads every hard kind except the two read on whole streams and lines (module docstring).
_WINDOW_KINDS: frozenset[str] = WEAVE_HARD_KINDS - {"parallel_perfect", "literal_repeat"}


def clip_window(notes: list[Note], span: tuple[Fraction, Fraction], bar: Fraction) -> list[Note]:
    """*notes* (in their order) the clipped note's window (module docstring); *span* its onset and unclipped end."""
    lo = time_ticks(span[0] - _REACH_BARS * bar)
    hi = time_ticks(span[1] + _REACH_BARS * bar)
    streams: dict[int, list[int]] = {}
    for i, n in enumerate(notes):
        streams.setdefault(n.voice, []).append(i)
    keep: set[int] = set()
    for stream in streams.values():
        ordered: list[int] = sorted(stream, key=lambda i: notes[i].onset.ticks)
        for j, i in enumerate(ordered):
            note = notes[i]
            if note.onset.ticks < hi and note.onset.ticks + note.duration.ticks > lo:
                keep.update(ordered[max(0, j - 1):j + 2])
    strikes = {(notes[i].voice, notes[i].onset) for i in keep}
    return [note for note in notes if (note.voice, note.onset) in strikes]


def clip_faults(*, notes: list[Note], voice: int, span: tuple[Fraction, Fraction], metre: tuple[int, int],
                compass: dict[int, Band]) -> frozenset[tuple]:
    """The hard faults a clip of *voice*'s note over *span* can change, keyed as ``weave_gate.fault_keys`` keys them
    (module docstring)."""
    own: list[Note] = [n for n in notes if n.voice == voice]
    assert own, f"the rest pass clips a note of voice {voice}, which sounds nothing"
    window: list[Note] = clip_window(notes, span, Fraction(metre[0], metre[1]))
    out = {(f.kind, f.onset, tuple(f.voices)) for f in gate_faults(
        notes=window, metre=metre, compass=compass, kinds=_WINDOW_KINDS)}
    for other in sorted({n.voice for n in notes} - {voice}):
        va, vb = min(voice, other), max(voice, other)
        found = find_pair_parallels([n for n in notes if n.voice == va], [n for n in notes if n.voice == vb], va, vb)
        out |= {(f.kind, f.onset, tuple(f.voices)) for f in found}
    repeats = _check_literal_repeats(by_voice=voice_lines(notes=own), metre=metre, open_strings=None)
    return frozenset(out | {(f.kind, f.onset, tuple(f.voices)) for f in repeats})
